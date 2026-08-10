from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import boto3
from boto3.dynamodb.conditions import Key
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError

from config import ORDERS_TABLE, PRODUCTS_TABLE


class OrderRepository:
    def __init__(self) -> None:
        self.dynamodb = boto3.resource("dynamodb")
        self.client = boto3.client("dynamodb")
        self.serializer = TypeSerializer()

        self.orders_table = self.dynamodb.Table(ORDERS_TABLE)
        self.products_table = self.dynamodb.Table(PRODUCTS_TABLE)

    def get_order(
        self,
        order_id: str,
    ) -> dict[str, Any] | None:
        """
        Retrieve a complete order from DynamoDB.

        Returns:
            {
                "metadata": {...},
                "items": [...]
            }

        Returns None when the order does not exist.
        """
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError(
                "order_id must be a non-empty string."
            )

        clean_order_id = order_id.strip()
        partition_key = f"ORDER#{clean_order_id}"

        try:
            items: list[dict[str, Any]] = []

            response = self.orders_table.query(
                KeyConditionExpression=Key("PK").eq(
                    partition_key
                ),
                ConsistentRead=True,
            )

            items.extend(
                response.get("Items", [])
            )

            while "LastEvaluatedKey" in response:
                response = self.orders_table.query(
                    KeyConditionExpression=Key("PK").eq(
                        partition_key
                    ),
                    ConsistentRead=True,
                    ExclusiveStartKey=response[
                        "LastEvaluatedKey"
                    ],
                )

                items.extend(
                    response.get("Items", [])
                )

        except ClientError as error:
            error_message = error.response.get(
                "Error",
                {},
            ).get(
                "Message",
                "Unknown DynamoDB error",
            )

            raise RuntimeError(
                f"Unable to retrieve order "
                f"'{clean_order_id}': {error_message}"
            ) from error

        if not items:
            return None

        metadata: dict[str, Any] | None = None
        order_items: list[dict[str, Any]] = []

        for item in items:
            sort_key = item.get("SK")

            if sort_key == "METADATA":
                metadata = self._remove_database_keys(
                    item
                )

            elif (
                isinstance(sort_key, str)
                and sort_key.startswith("ITEM#")
            ):
                clean_item = (
                    self._remove_database_keys(item)
                )

                if "productId" not in clean_item:
                    clean_item["productId"] = (
                        sort_key.removeprefix(
                            "ITEM#PRODUCT#"
                        )
                    )

                order_items.append(clean_item)

        if metadata is None:
            raise RuntimeError(
                f"Order '{clean_order_id}' exists, "
                "but its METADATA item is missing."
            )

        order_items.sort(
            key=lambda item: str(
                item.get("productId", "")
            )
        )

        return {
            "metadata": metadata,
            "items": order_items,
        }

    def update_status(
        self,
        order_id: str,
        current_status: str,
        new_status: str,
        additional_fields: (
            dict[str, Any] | None
        ) = None,
    ) -> dict[str, Any]:
        """
        Update an order status only when its existing status
        matches current_status.

        This conditional update prevents two Workers from
        acquiring the same order simultaneously.
        """
        if (
            not isinstance(order_id, str)
            or not order_id.strip()
        ):
            raise ValueError(
                "order_id must be a non-empty string."
            )

        if (
            not isinstance(current_status, str)
            or not current_status
        ):
            raise ValueError(
                "current_status is required."
            )

        if (
            not isinstance(new_status, str)
            or not new_status
        ):
            raise ValueError(
                "new_status is required."
            )

        clean_order_id = order_id.strip()
        partition_key = f"ORDER#{clean_order_id}"

        updated_at = datetime.now(
            timezone.utc
        ).isoformat()

        update_parts = [
            "#status = :new_status",
            "updatedAt = :updated_at",
        ]

        expression_attribute_names = {
            "#status": "status",
        }

        expression_attribute_values: dict[
            str,
            Any,
        ] = {
            ":current_status": current_status,
            ":new_status": new_status,
            ":updated_at": updated_at,
        }

        if additional_fields:
            for index, (
                field_name,
                field_value,
            ) in enumerate(
                additional_fields.items()
            ):
                name_placeholder = (
                    f"#field_{index}"
                )
                value_placeholder = (
                    f":field_{index}"
                )

                expression_attribute_names[
                    name_placeholder
                ] = field_name

                expression_attribute_values[
                    value_placeholder
                ] = field_value

                update_parts.append(
                    f"{name_placeholder} = "
                    f"{value_placeholder}"
                )

        try:
            response = self.orders_table.update_item(
                Key={
                    "PK": partition_key,
                    "SK": "METADATA",
                },
                UpdateExpression=(
                    "SET " + ", ".join(update_parts)
                ),
                ConditionExpression=(
                    "#status = :current_status"
                ),
                ExpressionAttributeNames=(
                    expression_attribute_names
                ),
                ExpressionAttributeValues=(
                    expression_attribute_values
                ),
                ReturnValues="ALL_NEW",
            )

        except ClientError as error:
            error_code = error.response.get(
                "Error",
                {},
            ).get("Code")

            if (
                error_code
                == "ConditionalCheckFailedException"
            ):
                raise RuntimeError(
                    f"Order '{clean_order_id}' is not "
                    f"in status '{current_status}'."
                ) from error

            error_message = error.response.get(
                "Error",
                {},
            ).get(
                "Message",
                "Unknown DynamoDB error",
            )

            raise RuntimeError(
                f"Unable to update order "
                f"'{clean_order_id}': {error_message}"
            ) from error

        attributes = response.get("Attributes")

        if not isinstance(attributes, dict):
            raise RuntimeError(
                f"DynamoDB did not return the updated "
                f"attributes for order '{clean_order_id}'."
            )

        return self._remove_database_keys(
            attributes
        )

    def process_order_transaction(
        self,
        order: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Reserve all product stocks and confirm the order
        atomically.

        If any stock update or condition fails, DynamoDB
        cancels the entire transaction.
        """
        metadata = order.get("metadata")
        order_items = order.get("items")

        if not isinstance(metadata, dict):
            raise ValueError(
                "Order metadata is missing or invalid."
            )

        if (
            not isinstance(order_items, list)
            or not order_items
        ):
            raise ValueError(
                "The order must contain at least one item."
            )

        order_id = metadata.get("orderId")

        if (
            not isinstance(order_id, str)
            or not order_id.strip()
        ):
            raise ValueError(
                "The orderId is missing or invalid."
            )

        # 1 product update per line + 1 order update.
        # DynamoDB supports at most 100 actions.
        if len(order_items) > 99:
            raise ValueError(
                "An order cannot contain more than "
                "99 distinct products."
            )

        clean_order_id = order_id.strip()
        order_pk = f"ORDER#{clean_order_id}"

        processed_at = datetime.now(
            timezone.utc
        ).isoformat()

        transact_items: list[
            dict[str, Any]
        ] = []

        for order_item in order_items:
            if not isinstance(order_item, dict):
                raise ValueError(
                    "Each order item must be an object."
                )

            product_id = order_item.get(
                "productId"
            )
            quantity = order_item.get(
                "quantity"
            )

            if (
                not isinstance(product_id, str)
                or not product_id.strip()
            ):
                raise ValueError(
                    "Each order item must contain "
                    "a valid productId."
                )

            try:
                quantity_decimal = Decimal(
                    str(quantity)
                )

            except (
                InvalidOperation,
                TypeError,
                ValueError,
            ) as error:
                raise ValueError(
                    f"Invalid quantity for product "
                    f"'{product_id}'."
                ) from error

            if quantity_decimal <= 0:
                raise ValueError(
                    f"Quantity for product "
                    f"'{product_id}' must be positive."
                )

            clean_product_id = (
                product_id.strip()
            )

            transact_items.append(
                {
                    "Update": {
                        "TableName": PRODUCTS_TABLE,
                        "Key": {
                            "productId": (
                                self.serializer.serialize(
                                    clean_product_id
                                )
                            )
                        },
                        "UpdateExpression": (
                            "SET #stock = "
                            "#stock - :quantity, "
                            "updatedAt = :updated_at"
                        ),
                        "ConditionExpression": (
                            "attribute_exists(productId) "
                            "AND #stock >= :quantity"
                        ),
                        "ExpressionAttributeNames": {
                            "#stock": "stock",
                        },
                        "ExpressionAttributeValues": {
                            ":quantity": (
                                self.serializer.serialize(
                                    quantity_decimal
                                )
                            ),
                            ":updated_at": (
                                self.serializer.serialize(
                                    processed_at
                                )
                            ),
                        },
                    }
                }
            )

        transact_items.append(
            {
                "Update": {
                    "TableName": ORDERS_TABLE,
                    "Key": {
                        "PK": self.serializer.serialize(
                            order_pk
                        ),
                        "SK": self.serializer.serialize(
                            "METADATA"
                        ),
                    },
                    "UpdateExpression": (
                        "SET #status = :confirmed, "
                        "updatedAt = :updated_at, "
                        "processedAt = :processed_at, "
                        "#version = "
                        "if_not_exists("
                        "#version, :zero"
                        ") + :one "
                        "REMOVE failureCode, "
                        "failureMessage"
                    ),
                    "ConditionExpression": (
                        "#status = :processing"
                    ),
                    "ExpressionAttributeNames": {
                        "#status": "status",
                        "#version": "version",
                    },
                    "ExpressionAttributeValues": {
                        ":processing": (
                            self.serializer.serialize(
                                "PROCESSING"
                            )
                        ),
                        ":confirmed": (
                            self.serializer.serialize(
                                "CONFIRMED"
                            )
                        ),
                        ":updated_at": (
                            self.serializer.serialize(
                                processed_at
                            )
                        ),
                        ":processed_at": (
                            self.serializer.serialize(
                                processed_at
                            )
                        ),
                        ":zero": (
                            self.serializer.serialize(
                                Decimal("0")
                            )
                        ),
                        ":one": (
                            self.serializer.serialize(
                                Decimal("1")
                            )
                        ),
                    },
                }
            }
        )

        try:
            self.client.transact_write_items(
                TransactItems=transact_items
            )

        except ClientError as error:
            error_code = error.response.get(
                "Error",
                {},
            ).get("Code")

            if (
                error_code
                == "TransactionCanceledException"
            ):
                raise RuntimeError(
                    "The order transaction was "
                    "cancelled. A product may not "
                    "exist, stock may be insufficient, "
                    "or the order may no longer be "
                    "PROCESSING."
                ) from error

            error_message = error.response.get(
                "Error",
                {},
            ).get(
                "Message",
                "Unknown DynamoDB error",
            )

            raise RuntimeError(
                f"Unable to process order "
                f"'{clean_order_id}': {error_message}"
            ) from error

        return {
            "orderId": clean_order_id,
            "status": "CONFIRMED",
            "processedAt": processed_at,
        }

    @staticmethod
    def _remove_database_keys(
        item: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Remove the DynamoDB-specific PK and SK fields.
        """
        return {
            key: value
            for key, value in item.items()
            if key not in {"PK", "SK"}
        }
