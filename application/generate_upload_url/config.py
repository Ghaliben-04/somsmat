import os

PRODUCT_IMAGES_BUCKET = os.environ["PRODUCT_IMAGES_BUCKET"]

UPLOAD_URL_EXPIRATION_SECONDS = int(
    os.environ.get(
        "UPLOAD_URL_EXPIRATION_SECONDS",
        "300",
    )
)

PRODUCTS_TABLE = os.environ["PRODUCTS_TABLE_NAME"]

AWS_REGION = os.environ.get("AWS_REGION", "eu-west-3")