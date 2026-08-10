resource "aws_apigatewayv2_api" "oms" {
  name          = "oms-dev-http-api"
  protocol_type = "HTTP"
}

# Default stage

resource "aws_apigatewayv2_stage" "default" {
  api_id = aws_apigatewayv2_api.oms.id

  name        = "$default"
  auto_deploy = true
}

# GET /products

resource "aws_apigatewayv2_integration" "get_products" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.get_products.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "get_products" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "GET /products"
  target    = "integrations/${aws_apigatewayv2_integration.get_products.id}"
}

resource "aws_lambda_permission" "allow_api_gateway_get_products" {
  statement_id  = "AllowApiGatewayInvokeGetProducts"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.get_products.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/GET/products"
}

# GET /products/{productId}

resource "aws_apigatewayv2_integration" "get_product" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.get_product.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "get_product" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "GET /products/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.get_product.id}"
}

resource "aws_lambda_permission" "allow_api_gateway_get_product" {
  statement_id  = "AllowApiGatewayInvokeGetProduct"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.get_product.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/GET/products/*"
}

# POST /admin/products

resource "aws_apigatewayv2_integration" "create_product" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.create_product.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "create_product" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "POST /admin/products"
  target    = "integrations/${aws_apigatewayv2_integration.create_product.id}"

  authorization_type = "JWT"
  authorizer_id      = aws_apigatewayv2_authorizer.cognito_jwt.id
}

resource "aws_lambda_permission" "allow_api_gateway_create_product" {
  statement_id  = "AllowApiGatewayInvokeCreateProduct"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.create_product.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/POST/admin/products"
}

# PUT /admin/products/{productId}

resource "aws_apigatewayv2_integration" "update_product" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.update_product.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "update_product" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "PUT /admin/products/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.update_product.id}"

  authorization_type = "JWT"
  authorizer_id      = aws_apigatewayv2_authorizer.cognito_jwt.id
}

resource "aws_lambda_permission" "allow_api_gateway_update_product" {
  statement_id  = "AllowApiGatewayInvokeUpdateProduct"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.update_product.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/PUT/admin/products/*"
}

# DELETE /admin/products/{productId}

resource "aws_apigatewayv2_integration" "delete_product" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.delete_product.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "delete_product" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "DELETE /admin/products/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.delete_product.id}"

  authorization_type = "JWT"
  authorizer_id      = aws_apigatewayv2_authorizer.cognito_jwt.id
}

resource "aws_lambda_permission" "allow_api_gateway_delete_product" {
  statement_id  = "AllowApiGatewayInvokeDeleteProduct"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.delete_product.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/DELETE/admin/products/*"
}

# POST /orders

resource "aws_apigatewayv2_integration" "create_order" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.create_order.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "create_order" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "POST /orders"
  target    = "integrations/${aws_apigatewayv2_integration.create_order.id}"
}

resource "aws_lambda_permission" "allow_api_gateway_create_order" {
  statement_id  = "AllowApiGatewayInvokeCreateOrder"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.create_order.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/POST/orders"
}

# POST /admin/products/{productId}/image-upload-url

resource "aws_apigatewayv2_integration" "generate_upload_url" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.generate_upload_url.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "generate_upload_url" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "POST /admin/products/{productId}/image-upload-url"
  target    = "integrations/${aws_apigatewayv2_integration.generate_upload_url.id}"

  authorization_type = "JWT"
  authorizer_id      = aws_apigatewayv2_authorizer.cognito_jwt.id
}

resource "aws_lambda_permission" "allow_api_gateway_generate_upload_url" {
  statement_id  = "AllowApiGatewayInvokeGenerateUploadUrl"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.generate_upload_url.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/POST/admin/products/*/image-upload-url"
}

# POST /admin/products/{productId}/image-confirm

resource "aws_apigatewayv2_integration" "confirm_product_image" {
  api_id = aws_apigatewayv2_api.oms.id

  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.confirm_product_image.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "confirm_product_image" {
  api_id = aws_apigatewayv2_api.oms.id

  route_key = "POST /admin/products/{productId}/image-confirm"
  target    = "integrations/${aws_apigatewayv2_integration.confirm_product_image.id}"

  authorization_type = "JWT"
  authorizer_id      = aws_apigatewayv2_authorizer.cognito_jwt.id
}

resource "aws_lambda_permission" "allow_api_gateway_confirm_product_image" {
  statement_id  = "AllowApiGatewayInvokeConfirmProductImage"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.confirm_product_image.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.oms.execution_arn}/*/POST/admin/products/*/image-confirm"
}

