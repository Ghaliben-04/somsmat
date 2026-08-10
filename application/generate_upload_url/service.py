import logging
from pathlib import Path
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from botocore.config import Config

from config import (
    PRODUCT_IMAGES_BUCKET,
    UPLOAD_URL_EXPIRATION_SECONDS,
    AWS_REGION
)
from repository import ProductRepository


logger = logging.getLogger(__name__)


class UploadUrlError(Exception):
    """Raised when an upload URL cannot be generated."""


class ProductNotFoundError(Exception):
    """Raised when the requested product does not exist."""


class UploadUrlService:
    ALLOWED_CONTENT_TYPES = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
    }

    MAX_FILE_NAME_LENGTH = 255

    def __init__(
        self,
        repository: ProductRepository | None = None,
    ) -> None:
        self.s3_client = boto3.client(
        "s3",
        region_name=AWS_REGION,
        endpoint_url=f"https://s3.{AWS_REGION}.amazonaws.com",
        config=Config(
        signature_version="s3v4",
        s3={
            "addressing_style": "virtual",
          },
       ),
    )
        self.repository = repository or ProductRepository()

    def generate_upload_url(
        self,
        product_id: str,
        file_name: str,
        content_type: str,
    ) -> dict[str, Any]:
        """
        Generate a presigned S3 URL for one product image.

        The product must already exist in DynamoDB.
        The returned URL allows one controlled upload to S3.
        """
        clean_product_id = self._validate_product_id(
            product_id
        )

        product = self.repository.get_product(
            clean_product_id
        )

        if product is None:
            raise ProductNotFoundError(
                f"Product '{clean_product_id}' does not exist."
            )

        extension = self._validate_file(
            file_name=file_name,
            content_type=content_type,
        )

        image_key = self._build_image_key(
            product_id=clean_product_id,
            extension=extension,
        )

        try:
            upload_url = self.s3_client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": PRODUCT_IMAGES_BUCKET,
                    "Key": image_key,
                    "ContentType": content_type,
                },
                ExpiresIn=UPLOAD_URL_EXPIRATION_SECONDS,
                HttpMethod="PUT",
            )

        except (ClientError, BotoCoreError) as error:
            logger.exception(
                "Unable to generate upload URL for product %s.",
                clean_product_id,
            )

            raise UploadUrlError(
                "Unable to generate the product image upload URL."
            ) from error

        logger.info(
            "Generated upload URL for product %s and key %s.",
            clean_product_id,
            image_key,
        )

        return {
            "uploadUrl": upload_url,
            "imageKey": image_key,
            "contentType": content_type,
            "expiresIn": UPLOAD_URL_EXPIRATION_SECONDS,
        }

    def _validate_product_id(
        self,
        product_id: str,
    ) -> str:
        """
        Validate the format of the product identifier.
        """
        if (
            not isinstance(product_id, str)
            or not product_id.strip()
        ):
            raise ValueError(
                "productId must be a non-empty string."
            )

        clean_product_id = product_id.strip()

        allowed_characters = set(
            "abcdefghijklmnopqrstuvwxyz"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789-_"
        )

        if not all(
            character in allowed_characters
            for character in clean_product_id
        ):
            raise ValueError(
                "productId contains invalid characters."
            )

        return clean_product_id

    def _validate_file(
        self,
        file_name: str,
        content_type: str,
    ) -> str:
        """
        Validate the file name, extension and MIME type.

        Returns the normalized extension to use in the S3 key.
        """
        if (
            not isinstance(file_name, str)
            or not file_name.strip()
        ):
            raise ValueError(
                "fileName must be a non-empty string."
            )

        clean_file_name = file_name.strip()

        if len(clean_file_name) > self.MAX_FILE_NAME_LENGTH:
            raise ValueError(
                "fileName is too long."
            )

        if (
            not isinstance(content_type, str)
            or content_type not in self.ALLOWED_CONTENT_TYPES
        ):
            allowed_types = ", ".join(
                sorted(self.ALLOWED_CONTENT_TYPES)
            )

            raise ValueError(
                "Unsupported contentType. "
                f"Allowed values: {allowed_types}."
            )

        supplied_extension = Path(
            clean_file_name
        ).suffix.lower()

        expected_extension = self.ALLOWED_CONTENT_TYPES[
            content_type
        ]

        accepted_extensions = {
            expected_extension
        }

        if content_type == "image/jpeg":
            accepted_extensions.add(".jpeg")

        if supplied_extension not in accepted_extensions:
            raise ValueError(
                "The file extension does not match "
                "the supplied contentType."
            )

        return expected_extension

    @staticmethod
    def _build_image_key(
        product_id: str,
        extension: str,
    ) -> str:
        """
        Build the controlled S3 object key.
        """
        return (
            f"products/{product_id}/"
            f"image{extension}"
        )