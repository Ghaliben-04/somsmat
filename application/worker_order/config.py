import os

ORDERS_TABLE = os.environ["ORDERS_TABLE_NAME"]
PRODUCTS_TABLE = os.environ["PRODUCTS_TABLE_NAME"]

AWS_REGION = os.environ.get("AWS_REGION", "eu-west-3")
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")