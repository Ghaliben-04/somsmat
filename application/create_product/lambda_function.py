import json
import os
import uuid
from decimal import Decimal

import boto3


dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["PRODUCTS_TABLE_NAME"])


def lambda_handler(event, context):
    try:
        body = event.get("body", event)

        if isinstance(body, str):
            body = json.loads(body)

        name = body.get("name")
        price = body.get("price")
        stock = body.get("stock", 0)

        if not name or price is None:
            return {
                "statusCode": 400,
                "body": json.dumps(
                    {
                        "message": "The fields 'name' and 'price' are required."
                    }
                ),
            }

        product = {
            "productId": str(uuid.uuid4()),
            "name": name,
            "price": Decimal(str(price)),
            "stock": int(stock),
        }

        table.put_item(Item=product)

        return {
            "statusCode": 201,
            "body": json.dumps(
                {
                    "message": "Product created successfully.",
                    "product": product,
                },
                default=str,
            ),
        }

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        return {
            "statusCode": 400,
            "body": json.dumps(
                {
                    "message": "Invalid request.",
                    "error": str(error),
                }
            ),
        }

    except Exception as error:
        print(f"Unexpected error: {error}")

        return {
            "statusCode": 500,
            "body": json.dumps(
                {
                    "message": "Internal server error."
                }
            ),
        }