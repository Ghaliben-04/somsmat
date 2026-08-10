import json
import logging
from decimal import Decimal
from typing import Any

from service import (
    ImageConfirmationError,
    ImageConfirmationService,
)


logger = logging.getLogger()
logger.setLevel(logging.INFO)

service = ImageConfirmationService()


def json_serializer(value: Any) -> int | float:
    """
    Convert DynamoDB Decimal values into JSON-compatible numbers.
    """
    if isinstance(value, Decimal):
        if value % 1 == 0:
            return int(value)

        return float(value)

    raise TypeError(
        f"Object of type {type(value).__name__} "
        "is not JSON serializable."
    )


def build_response(
    status_code: int,
    body: dict[str, Any],
) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps(
            body,
            default=json_serializer,
        ),
    }


def lambda_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, Any]:
    """
    Confirm that a product image exists in S3,
    then save its imageKey in DynamoDB.
    """
    logger.info(
        "Received image confirmation request."
    )

    try:
        path_parameters = (
            event.get("pathParameters") or {}
        )

        product_id = path_parameters.get(
            "productId"
        )

        if (
            not isinstance(product_id, str)
            or not product_id.strip()
        ):
            return build_response(
                400,
                {
                    "message": (
                        "Missing or invalid "
                        "productId path parameter."
                    )
                },
            )

        request_body = json.loads(
            event.get("body") or "{}"
        )

        image_key = request_body.get(
            "imageKey"
        )

        if (
            not isinstance(image_key, str)
            or not image_key.strip()
        ):
            return build_response(
                400,
                {
                    "message": (
                        "imageKey must be a "
                        "non-empty string."
                    )
                },
            )

        updated_product = service.confirm_image(
            product_id=product_id.strip(),
            image_key=image_key.strip(),
        )

        return build_response(
            200,
            {
                "message": (
                    "Product image confirmed "
                    "successfully."
                ),
                "product": updated_product,
            },
        )

    except json.JSONDecodeError:
        return build_response(
            400,
            {
                "message": (
                    "Request body must contain "
                    "valid JSON."
                )
            },
        )

    except ImageConfirmationError as error:
        error_message = str(error)

        if error_message in {
            "Product not found.",
            "Image not found.",
        }:
            status_code = 404
        else:
            status_code = 400

        return build_response(
            status_code,
            {
                "message": error_message,
            },
        )

    except Exception as error:
        logger.exception(
            "Unexpected image confirmation error: %s",
            error,
        )

        return build_response(
            500,
            {
                "message": (
                    "An internal server error occurred."
                )
            },
        )