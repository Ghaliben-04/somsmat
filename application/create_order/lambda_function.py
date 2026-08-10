import json
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import boto3
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError


dynamodb_resource = boto3.resource("dynamodb")
dynamodb_client = boto3.client("dynamodb")
sqs_client = boto3.client("sqs")

products_table = dynamodb_resource.Table(
    os.environ["PRODUCTS_TABLE_NAME"]
)

orders_table_name = os.environ["ORDERS_TABLE_NAME"]
ordrer_processing_queue_url = os.environ["ORDER_PROCESSING_QUEUE_URL"]

serializer = TypeSerializer()


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)

        return super().default(obj)


def build_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(
            body,
            cls=DecimalEncoder
        )
    }


def serialize_item(item):
    return {
        key: serializer.serialize(value)
        for key, value in item.items()
    }


def normalize_items(raw_items):
    normalized_items = {}

    for raw_item in raw_items:
        if not isinstance(raw_item, dict):
            raise ValueError(
                "Each item must be a JSON object."
            )

        product_id = raw_item.get("productId")
        quantity = raw_item.get("quantity")

        if not product_id:
            raise ValueError(
                "Each item must contain productId."
            )

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            raise ValueError(
                "Each quantity must be a positive integer."
            )

        if product_id in normalized_items:
            normalized_items[product_id] += quantity
        else:
            normalized_items[product_id] = quantity

    return normalized_items


def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")

        customer_id = body.get("customerId")
        raw_items = body.get("items")

        if not customer_id:
            return build_response(
                400,
                {
                    "message": "customerId is required."
                }
            )

        if not isinstance(raw_items, list) or not raw_items:
            return build_response(
                400,
                {
                    "message": (
                        "items must be a non-empty array."
                    )
                }
            )

        normalized_items = normalize_items(raw_items)

        order_id = str(uuid.uuid4())
        order_pk = f"ORDER#{order_id}"

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        order_items = []
        total_amount = Decimal("0")

        for product_id, quantity in normalized_items.items():
            product_response = products_table.get_item(
                Key={
                    "productId": product_id
                },
                ConsistentRead=True
            )

            product = product_response.get("Item")

            if not product:
                return build_response(
                    404,
                    {
                        "message": "Product not found.",
                        "productId": product_id
                    }
                )

            stock = product.get(
                "stock",
                Decimal("0")
            )

            if stock < quantity:
                return build_response(
                    409,
                    {
                        "message": "Insufficient stock.",
                        "productId": product_id,
                        "availableStock": stock,
                        "requestedQuantity": quantity
                    }
                )

            try:
                unit_price = Decimal(
                    str(product["price"])
                )
            except (
                KeyError,
                InvalidOperation,
                TypeError
            ):
                return build_response(
                    500,
                    {
                        "message": (
                            "Product price is missing or invalid."
                        ),
                        "productId": product_id
                    }
                )

            subtotal = unit_price * Decimal(
                str(quantity)
            )

            total_amount += subtotal

            order_item = {
                "PK": order_pk,
                "SK": f"ITEM#PRODUCT#{product_id}",
                "entityType": "ORDER_ITEM",
                "orderId": order_id,
                "productId": product_id,
                "productName": product.get(
                    "name",
                    "Unknown product"
                ),
                "quantity": quantity,
                "unitPrice": unit_price,
                "subtotal": subtotal,
                "createdAt": created_at
            }

            order_items.append(order_item)

        order_metadata = {
            "PK": order_pk,
            "SK": "METADATA",
            "entityType": "ORDER",
            "orderId": order_id,
            "customerId": customer_id,
            "status": "PENDING",
            "totalAmount": total_amount,
            "itemCount": len(order_items),
            "createdAt": created_at,
            "updatedAt": created_at
        }

        transact_items = [
            {
                "Put": {
                    "TableName": orders_table_name,
                    "Item": serialize_item(
                        order_metadata
                    ),
                    "ConditionExpression": (
                        "attribute_not_exists(PK) "
                        "AND attribute_not_exists(SK)"
                    )
                }
            }
        ]

        for order_item in order_items:
            transact_items.append(
                {
                    "Put": {
                        "TableName": orders_table_name,
                        "Item": serialize_item(
                            order_item
                        ),
                        "ConditionExpression": (
                            "attribute_not_exists(PK) "
                            "AND attribute_not_exists(SK)"
                        )
                    }
                }
            )

        dynamodb_client.transact_write_items(
            TransactItems=transact_items
        )

        sqs_response = sqs_client.send_message(
           QueueUrl=ordrer_processing_queue_url,
           MessageBody=json.dumps({
        "orderId": order_id
         })
        )

        print(
            f"Order {order_id} sent to SQS. "
            f"MessageId: {sqs_response['MessageId']}"
        )

        return build_response(
            201,
            {
                "message": (
                    "Order created and queued "
                    "for processing."
                ),
                "order": {
                    **order_metadata,
                    "items": order_items
                },
                "queueMessageId": sqs_response["MessageId"]
            }
        )

    except json.JSONDecodeError:
        return build_response(
            400,
            {
                "message": (
                    "Request body must be valid JSON."
                )
            }
        )

    except ValueError as error:
        return build_response(
            400,
            {
                "message": str(error)
            }
        )

    except ClientError as error:
        error_code = error.response[
            "Error"
        ].get("Code")

        print(
            f"AWS error code: {error_code}"
        )
        print(
            f"AWS error: {error}"
        )

        if error_code == "TransactionCanceledException":
            return build_response(
                409,
                {
                    "message": (
                        "The order could not be created "
                        "because the transaction was cancelled."
                    )
                }
            )

        return build_response(
            500,
            {
                "message": (
                    "An internal server error occurred."
                )
            }
        )

    except Exception as error:
        print(
            f"Unexpected error: {error}"
        )

        return build_response(
            500,
            {
                "message": (
                    "An internal server error occurred."
                )
            }
        )