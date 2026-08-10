resource "aws_dynamodb_table" "products" {
  name         = "oms-dev-products"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "productId"

  attribute {
    name = "productId"
    type = "S"
  }
}

## table order
resource "aws_dynamodb_table" "orders" {

  name = "oms-dev-orders"

  billing_mode = "PAY_PER_REQUEST"

  hash_key  = "PK"
  range_key = "SK"

  attribute {
    name = "PK"
    type = "S"
  }

  attribute {
    name = "SK"
    type = "S"
  }

  tags = {
    Name = "oms-dev-orders"
  }
}