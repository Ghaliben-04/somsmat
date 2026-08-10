from typing import Any

import boto3
from botocore.exceptions import ClientError

from config import PRODUCTS_TABLE


class ProductRepository:
    def __init__(self) -> None:
        self.dynamodb = boto3.resource("dynamodb")
        self.products_table = self.dynamodb.Table(
            PRODUCTS_TABLE
        )

    def get_product(
        self,
        product_id: str,
    ) -> dict[str, Any] | None:
        """
        Retrieve one product from DynamoDB.

        Returns the product when it exists.
        Returns None when the product does not exist.
        """
        if (
            not isinstance(product_id, str)
            or not product_id.strip()
        ):
            raise ValueError(
                "product_id must be a non-empty string."
            )

        clean_product_id = product_id.strip()

        try:
            response = self.products_table.get_item(
                Key={
                    "productId": clean_product_id
                },
                ConsistentRead=True,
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
                f"Unable to retrieve product "
                f"'{clean_product_id}': "
                f"{error_message}"
            ) from error

        product = response.get("Item")

        if product is None:
            return None

        return product