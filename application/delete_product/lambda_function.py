
import json
import os
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError


dynamodb = boto3.resource("dynamodb")

table = dynamodb.Table(
    os.environ["PRODUCTS_TABLE_NAME"]
)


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


def lambda_handler(event, context):
    try:
        product_id = event.get(
            "pathParameters",
            {}
        ).get("productId")

        if not product_id:
            return build_response(
                400,
                {
                    "message": "productId is required."
                }
            )

        response = table.delete_item(
            Key={
                "productId": product_id
            },
            ConditionExpression=(
                "attribute_exists(productId)"
            ),
            ReturnValues="ALL_OLD"
        )

        deleted_product = response["Attributes"]

        return build_response(
            200,
            {
                "message": (
                    "Product deleted successfully."
                ),
                "product": deleted_product
            }
        )

    except ClientError as error:
        error_code = error.response[
            "Error"
        ]["Code"]

        if (
            error_code
            == "ConditionalCheckFailedException"
        ):
            return build_response(
                404,
                {
                    "message": "Product not found.",
                    "productId": product_id
                }
            )

        print(
            f"DynamoDB error: {error}"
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
