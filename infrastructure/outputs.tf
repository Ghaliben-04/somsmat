############################################
# AWS CONTEXT
############################################

output "aws_account_id" {
  description = "AWS account used by Terraform"
  value       = data.aws_caller_identity.current.account_id
}

output "aws_user_arn" {
  description = "AWS identity used by Terraform"
  value       = data.aws_caller_identity.current.arn
}

output "aws_region" {
  description = "AWS region used by Terraform"
  value       = data.aws_region.current.name
}


############################################
# API GATEWAY
############################################

output "api_endpoint" {
  description = "Base URL of the Order Management System HTTP API"
  value       = aws_apigatewayv2_api.oms.api_endpoint
}


############################################
# PRODUCTS TABLE
############################################

output "products_table_name" {
  description = "Name of the DynamoDB products table"
  value       = aws_dynamodb_table.products.name
}

output "products_table_arn" {
  description = "ARN of the DynamoDB products table"
  value       = aws_dynamodb_table.products.arn
}


############################################
# CREATE PRODUCT
# POST /admin/products
############################################

output "create_product_lambda_name" {
  description = "Name of the Lambda that creates products"
  value       = aws_lambda_function.create_product.function_name
}

output "create_product_lambda_arn" {
  description = "ARN of the Lambda that creates products"
  value       = aws_lambda_function.create_product.arn
}

output "create_product_endpoint" {
  description = "Administrative endpoint used to create a product"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/admin/products"
}


############################################
# GET PRODUCTS
# GET /products
############################################

output "get_products_endpoint" {
  description = "Public endpoint used to retrieve all products"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/products"
}


############################################
# GET PRODUCT
# GET /products/{productId}
############################################

output "get_product_lambda_name" {
  description = "Name of the Lambda that retrieves one product"
  value       = aws_lambda_function.get_product.function_name
}

output "get_product_lambda_arn" {
  description = "ARN of the Lambda that retrieves one product"
  value       = aws_lambda_function.get_product.arn
}

output "get_product_endpoint_template" {
  description = "Public endpoint template used to retrieve one product"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/products/{productId}"
}


############################################
# UPDATE PRODUCT
# PUT /admin/products/{productId}
############################################

output "update_product_lambda_name" {
  description = "Name of the Lambda that updates one product"
  value       = aws_lambda_function.update_product.function_name
}

output "update_product_lambda_arn" {
  description = "ARN of the Lambda that updates one product"
  value       = aws_lambda_function.update_product.arn
}

output "update_product_endpoint_template" {
  description = "Administrative endpoint template used to update one product"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/admin/products/{productId}"
}


############################################
# DELETE PRODUCT
# DELETE /admin/products/{productId}
############################################

output "delete_product_lambda_name" {
  description = "Name of the Lambda that deletes one product"
  value       = aws_lambda_function.delete_product.function_name
}

output "delete_product_lambda_arn" {
  description = "ARN of the Lambda that deletes one product"
  value       = aws_lambda_function.delete_product.arn
}

output "delete_product_endpoint_template" {
  description = "Administrative endpoint template used to delete one product"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/admin/products/{productId}"
}


############################################
# ORDERS TABLE
############################################

output "orders_table_name" {
  description = "Name of the DynamoDB orders table"
  value       = aws_dynamodb_table.orders.name
}

output "orders_table_arn" {
  description = "ARN of the DynamoDB orders table"
  value       = aws_dynamodb_table.orders.arn
}


############################################
# CREATE ORDER
# POST /orders
############################################

output "create_order_lambda_name" {
  description = "Name of the Lambda that creates orders"
  value       = aws_lambda_function.create_order.function_name
}

output "create_order_lambda_arn" {
  description = "ARN of the Lambda that creates orders"
  value       = aws_lambda_function.create_order.arn
}

output "create_order_endpoint" {
  description = "Public endpoint used to create an order"
  value       = "${aws_apigatewayv2_api.oms.api_endpoint}/orders"
}


############################################
# ORDER WORKER
############################################

output "worker_order_lambda_name" {
  description = "Name of the Lambda that processes orders"
  value       = aws_lambda_function.worker_order.function_name
}

output "worker_order_lambda_arn" {
  description = "ARN of the Lambda that processes orders"
  value       = aws_lambda_function.worker_order.arn
}


############################################
# SQS
############################################

output "order_processing_queue_url" {
  description = "URL of the SQS queue used to process orders"
  value       = aws_sqs_queue.order_processing.url
}

output "order_processing_queue_arn" {
  description = "ARN of the SQS queue used to process orders"
  value       = aws_sqs_queue.order_processing.arn
}

output "order_processing_dlq_url" {
  description = "URL of the order-processing dead letter queue"
  value       = aws_sqs_queue.order_processing_dlq.url
}

output "order_processing_dlq_arn" {
  description = "ARN of the order-processing dead letter queue"
  value       = aws_sqs_queue.order_processing_dlq.arn
}


#s3

output "product_images_bucket_name" {
  description = "Name of the S3 bucket storing product images"
  value       = aws_s3_bucket.product_images.bucket
}

output "product_images_bucket_arn" {
  description = "ARN of the S3 bucket storing product images"
  value       = aws_s3_bucket.product_images.arn
}