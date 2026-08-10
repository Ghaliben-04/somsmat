import json
import logging

from service import (
    ProductNotFoundError,
    UploadUrlError,
    UploadUrlService,
)


logger = logging.getLogger()
logger.setLevel(logging.INFO)

service = UploadUrlService()


def lambda_handler(event, context):
    """
    Generate a presigned upload URL for a product image.
    """

    logger.info("Received event: %s", json.dumps(event))

    try:
        path_parameters = (
            event.get("pathParameters") or {}
        )

        product_id = path_parameters.get(
            "productId"
        )

        if product_id is None:
            raise ValueError(
                "Missing productId path parameter."
            )

        body = json.loads(
            event.get("body") or "{}"
        )

        file_name = body.get("fileName")

        content_type = body.get("contentType")

        response = service.generate_upload_url(
            product_id=product_id,
            file_name=file_name,
            content_type=content_type,
        )

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(response),
        }

    except ValueError as error:
        return {
            "statusCode": 400,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(
                {
                    "message": str(error)
                }
            ),
        }

    except ProductNotFoundError as error:
        return {
            "statusCode": 404,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(
                {
                    "message": str(error)
                }
            ),
        }

    except UploadUrlError as error:
        logger.exception(error)

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(
                {
                    "message": str(error)
                }
            ),
        }

    except Exception:
        logger.exception(
            "Unexpected error."
        )

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(
                {
                    "message": "Internal server error."
                }
            ),
        }