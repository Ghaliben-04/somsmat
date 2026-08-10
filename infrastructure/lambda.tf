data "archive_file" "create_product" {
  type        = "zip"
  source_file = "${path.module}/../application/create_product/lambda_function.py"
  output_path = "${path.module}/create_product.zip"
}
resource "aws_lambda_function" "create_product" {
  function_name = "oms-dev-create-product"

  filename         = data.archive_file.create_product.output_path
  source_code_hash = data.archive_file.create_product.output_base64sha256

  role    = aws_iam_role.create_product_lambda.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME = aws_dynamodb_table.products.name
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.create_product_logs,
    aws_iam_role_policy_attachment.create_product_dynamodb
  ]
}

#Lambda2

data "archive_file" "get_products" {
  type        = "zip"
  source_file = "${path.module}/../application/get_products/lambda_function.py"
  output_path = "${path.module}/get_products.zip"
}

resource "aws_lambda_function" "get_products" {
  function_name = "oms-dev-get-products"

  filename         = data.archive_file.get_products.output_path
  source_code_hash = data.archive_file.get_products.output_base64sha256

  role    = aws_iam_role.get_products_lambda.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME = aws_dynamodb_table.products.name
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.get_products_logs,
    aws_iam_role_policy_attachment.get_products_dynamodb
  ]
}
data "archive_file" "get_product" {
  type        = "zip"
  source_file = "${path.module}/../application/get_product/lambda_function.py"
  output_path = "${path.module}/get_product.zip"
}
resource "aws_lambda_function" "get_product" {
  function_name = "oms-dev-get-product"

  filename         = data.archive_file.get_product.output_path
  source_code_hash = data.archive_file.get_product.output_base64sha256

  role    = aws_iam_role.get_product_lambda.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME = aws_dynamodb_table.products.name
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.get_product_logs,
    aws_iam_role_policy_attachment.get_product_dynamodb
  ]
}

##
data "archive_file" "update_product" {
  type        = "zip"
  source_file = "${path.module}/../application/update_product/lambda_function.py"
  output_path = "${path.module}/update_product.zip"
}
resource "aws_lambda_function" "update_product" {
  function_name = "oms-dev-update-product"

  filename         = data.archive_file.update_product.output_path
  source_code_hash = data.archive_file.update_product.output_base64sha256

  role    = aws_iam_role.update_product_lambda.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME = aws_dynamodb_table.products.name
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.update_product_logs,
    aws_iam_role_policy_attachment.update_product_dynamodb
  ]
}

##
data "archive_file" "delete_product" {
  type        = "zip"
  source_file = "${path.module}/../application/delete_product/lambda_function.py"
  output_path = "${path.module}/delete_product.zip"
}
resource "aws_lambda_function" "delete_product" {
  function_name = "oms-dev-delete-product"

  filename         = data.archive_file.delete_product.output_path
  source_code_hash = data.archive_file.delete_product.output_base64sha256

  role    = aws_iam_role.delete_product_lambda.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME = aws_dynamodb_table.products.name
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.delete_product_logs,
    aws_iam_role_policy_attachment.delete_product_dynamodb
  ]
}


## lambda create product 

data "archive_file" "create_order" {
  type        = "zip"
  source_file = "${path.module}/../application/create_order/lambda_function.py"
  output_path = "${path.module}/create_order.zip"
}
resource "aws_lambda_function" "create_order" {
  function_name = "oms-dev-create-order"

  filename         = data.archive_file.create_order.output_path
  source_code_hash = data.archive_file.create_order.output_base64sha256

  role    = aws_iam_role.create_order_lambda_role.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 128
  timeout     = 10

  environment {
    variables = {
      PRODUCTS_TABLE_NAME        = aws_dynamodb_table.products.name
      ORDERS_TABLE_NAME          = aws_dynamodb_table.orders.name
      ORDER_PROCESSING_QUEUE_URL = aws_sqs_queue.order_processing.url
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.create_order_logs,
    aws_iam_role_policy_attachment.create_order_dynamodb
  ]

  tags = {
    Name        = "${var.project_name}-${var.environment}-create-order"
    Environment = var.environment
    Project     = var.project_name
  }
}

#Log Group de la lambda create order pour gerer la retention period :

resource "aws_cloudwatch_log_group" "create_order" {
  name = "/aws/lambda/${aws_lambda_function.create_order.function_name}"

  retention_in_days = 14
}

## Lambda Worker for processing orders from SQS
data "archive_file" "worker_order" {
  type        = "zip"
  source_dir  = "${path.module}/../application/worker_order"
  output_path = "${path.module}/worker_order.zip"
}

resource "aws_lambda_function" "worker_order" {
  function_name = "oms-dev-worker-order"

  role = aws_iam_role.worker_order_lambda_role.arn

  runtime = "python3.12"
  handler = "lambda_function.lambda_handler"

  filename = data.archive_file.worker_order.output_path

  source_code_hash = (
    data.archive_file.worker_order.output_base64sha256
  )

  timeout     = 30
  memory_size = 256

  environment {
    variables = {
      ORDERS_TABLE_NAME          = aws_dynamodb_table.orders.name,
      ORDER_PROCESSING_QUEUE_URL = aws_sqs_queue.order_processing.url,
      PRODUCTS_TABLE_NAME        = aws_dynamodb_table.products.name
    }
  }
}
## event source mapping for the worker lambda to process messages from the SQS queue
resource "aws_lambda_event_source_mapping" "order_processing" {
  event_source_arn = aws_sqs_queue.order_processing.arn
  function_name    = aws_lambda_function.worker_order.arn

  batch_size = 1
  enabled    = true

  function_response_types = [
    "ReportBatchItemFailures"
  ]

  depends_on = [
    aws_iam_role_policy_attachment.worker_order_dynamodb
  ]
}

## Lambda de S3 pre-signed URL for uploading product images

data "archive_file" "generate_upload_url" {
  type        = "zip"
  source_dir  = "${path.module}/../application/generate_upload_url"
  output_path = "${path.module}/generate_upload_url.zip"
}

resource "aws_lambda_function" "generate_upload_url" {
  function_name = "oms-dev-generate-upload-url"

  role = aws_iam_role.generate_upload_url_lambda_role.arn

  runtime = "python3.12"
  handler = "lambda_function.lambda_handler"

  filename = data.archive_file.generate_upload_url.output_path

  source_code_hash = (
    data.archive_file.generate_upload_url.output_base64sha256
  )

  timeout     = 15
  memory_size = 128

  environment {
    variables = {
      PRODUCT_IMAGES_BUCKET = aws_s3_bucket.product_images.bucket
      PRODUCTS_TABLE_NAME   = aws_dynamodb_table.products.name
    }
  }
}

#Lambda confirm product image upload

data "archive_file" "confirm_product_image" {
  type        = "zip"
  source_dir  = "${path.module}/../application/confirm_product_image"
  output_path = "${path.module}/confirm_product_image.zip"
}

resource "aws_lambda_function" "confirm_product_image" {
  function_name = "oms-dev-confirm-product-image"

  role = aws_iam_role.confirm_product_image_lambda_role.arn

  runtime = "python3.12"
  handler = "lambda_function.lambda_handler"

  filename = data.archive_file.confirm_product_image.output_path

  source_code_hash = (
    data.archive_file.confirm_product_image.output_base64sha256
  )

  timeout     = 15
  memory_size = 128

  environment {
    variables = {
      PRODUCT_IMAGES_BUCKET = aws_s3_bucket.product_images.bucket
      PRODUCTS_TABLE        = aws_dynamodb_table.products.name
    }
  }
}