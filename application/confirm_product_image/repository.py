from datetime import datetime, timezone
from typing import Any

import boto3
from botocore.exceptions import ClientError

from config import PRODUCTS_TABLE


class ProductRepository:
    def __init__(self) -> None:
        self.dynamodb = boto3.resource("dynamodb")
        self.products_table = self.dynamodb.Table(PRODUCTS_TABLE)

    def get_product(
        self,
        product_id: str,
    ) -> dict[str, Any] | None:
        """
        Retrieve one product.

        Returns None when the product does not exist.
        """

        response = self.products_table.get_item(
            Key={
                "productId": product_id,
            },
            ConsistentRead=True,
        )

        return response.get("Item")

    def update_image_key(
        self,
        product_id: str,
        image_key: str,
    ) -> dict[str, Any]:
        """
        Save the S3 image key inside the product.
        """

        updated_at = datetime.now(
            timezone.utc
        ).isoformat()

        try:
            response = self.products_table.update_item(
                Key={
                    "productId": product_id,
                },
                UpdateExpression=(
                    "SET imageKey = :imageKey, "
                    "updatedAt = :updatedAt"
                ),
                ConditionExpression=(
                    "attribute_exists(productId)"
                ),
                ExpressionAttributeValues={
                    ":imageKey": image_key,
                    ":updatedAt": updated_at,
                },
                ReturnValues="ALL_NEW",
            )

        except ClientError as error:

            error_code = error.response[
                "Error"
            ]["Code"]

            if (
                error_code
                == "ConditionalCheckFailedException"
            ):
                raise RuntimeError(
                    "Product does not exist."
                ) from error

            raise

        return response["Attributes"]