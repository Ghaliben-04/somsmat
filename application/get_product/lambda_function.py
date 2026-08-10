import json
import os
from decimal import Decimal

import boto3


dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["PRODUCTS_TABLE_NAME"])


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            if obj % 1 == 0:
                return int(obj)

            return float(obj)

        return super().default(obj)


def build_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body, cls=DecimalEncoder),
    }


def lambda_handler(event, context):
    try:
        path_parameters = event.get("pathParameters") or {}
        product_id = path_parameters.get("productId")

        if not product_id:
            return build_response(
                400,
                {
                    "message": "The productId path parameter is required."
                },
            )

        response = table.get_item(
            Key={
                "productId": product_id
            }
        )

        product = response.get("Item")

        if product is None:
            return build_response(
                404,
                {
                    "message": "Product not found.",
                    "productId": product_id,
                },
            )

        return build_response(
            200,
            {
                "product": product
            },
        )

    except Exception as error:
        print(f"Unexpected error: {error}")

        return build_response(
            500,
            {
                "message": "Internal server error."
            },
        )