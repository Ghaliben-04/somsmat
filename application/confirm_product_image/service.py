import logging
from typing import Any

import boto3
from botocore.exceptions import ClientError

from config import PRODUCT_IMAGES_BUCKET
from repository import ProductRepository


logger = logging.getLogger(__name__)


class ImageConfirmationError(Exception):
    """Raised when the product image cannot be confirmed."""


class ImageConfirmationService:
    def __init__(
        self,
        repository: ProductRepository | None = None,
    ) -> None:

        self.repository = (
            repository
            or ProductRepository()
        )

        self.s3_client = boto3.client("s3")

    def confirm_image(
        self,
        product_id: str,
        image_key: str,
    ) -> dict[str, Any]:
        """
        Confirm that an uploaded image exists
        and attach it to the product.
        """

        product = self.repository.get_product(
            product_id
        )

        if product is None:
            raise ImageConfirmationError(
                "Product not found."
            )

        expected_prefix = (
            f"products/{product_id}/"
        )

        if not image_key.startswith(
            expected_prefix
        ):
            raise ImageConfirmationError(
                "Invalid image key."
            )

        try:

            self.s3_client.head_object(
                Bucket=PRODUCT_IMAGES_BUCKET,
                Key=image_key,
            )

        except ClientError as error:

            error_code = (
                error.response["Error"]["Code"]
            )

            if error_code in (
                "404",
                "NoSuchKey",
            ):
                raise ImageConfirmationError(
                    "Image not found."
                ) from error

            raise

        updated_product = (
            self.repository.update_image_key(
                product_id=product_id,
                image_key=image_key,
            )
        )

        logger.info(
            "Image confirmed for product %s.",
            product_id,
        )

        return updated_product