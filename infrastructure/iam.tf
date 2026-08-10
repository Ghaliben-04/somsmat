resource "aws_iam_role" "create_product_lambda" {
  name = "oms-dev-create-product-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "create_product_logs" {
  role       = aws_iam_role.create_product_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "create_product_dynamodb" {
  name        = "oms-dev-create-product-dynamodb-policy"
  description = "Allows the create-product Lambda to add products to DynamoDB"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowProductCreation"
        Effect = "Allow"

        Action = [
          "dynamodb:PutItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "create_product_dynamodb" {
  role       = aws_iam_role.create_product_lambda.name
  policy_arn = aws_iam_policy.create_product_dynamodb.arn
}

#Role Lambda 2

resource "aws_iam_role" "get_products_lambda" {
  name = "oms-dev-get-products-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "get_products_logs" {
  role       = aws_iam_role.get_products_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}
resource "aws_iam_policy" "get_products_dynamodb" {
  name        = "oms-dev-get-products-dynamodb-policy"
  description = "Allows the get-products Lambda to scan the products table"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowProductsScan"
        Effect = "Allow"

        Action = [
          "dynamodb:Scan"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "get_products_dynamodb" {
  role       = aws_iam_role.get_products_lambda.name
  policy_arn = aws_iam_policy.get_products_dynamodb.arn
}
resource "aws_iam_role" "get_product_lambda" {
  name = "oms-dev-get-product-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "get_product_logs" {
  role       = aws_iam_role.get_product_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "get_product_dynamodb" {
  name        = "oms-dev-get-product-dynamodb-policy"
  description = "Allows the get-product Lambda to retrieve one product"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowGetProduct"
        Effect = "Allow"

        Action = [
          "dynamodb:GetItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "get_product_dynamodb" {
  role       = aws_iam_role.get_product_lambda.name
  policy_arn = aws_iam_policy.get_product_dynamodb.arn
}

####

resource "aws_iam_role" "update_product_lambda" {
  name = "oms-dev-update-product-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "update_product_logs" {
  role       = aws_iam_role.update_product_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "update_product_dynamodb" {
  name        = "oms-dev-update-product-dynamodb-policy"
  description = "Allows the update-product Lambda to update products in DynamoDB"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowUpdateProduct"
        Effect = "Allow"

        Action = [
          "dynamodb:UpdateItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "update_product_dynamodb" {
  role       = aws_iam_role.update_product_lambda.name
  policy_arn = aws_iam_policy.update_product_dynamodb.arn
}

###
resource "aws_iam_role" "delete_product_lambda" {
  name = "oms-dev-delete-product-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}
resource "aws_iam_role_policy_attachment" "delete_product_logs" {
  role       = aws_iam_role.delete_product_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "delete_product_dynamodb" {
  name        = "oms-dev-delete-product-dynamodb-policy"
  description = "Allows the delete-product Lambda to delete products from DynamoDB"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "AllowDeleteProduct"
        Effect = "Allow"

        Action = [
          "dynamodb:DeleteItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "delete_product_dynamodb" {
  role       = aws_iam_role.delete_product_lambda.name
  policy_arn = aws_iam_policy.delete_product_dynamodb.arn
}

### lambda order  ( create order ) 
resource "aws_iam_role" "create_order_lambda_role" {
  name = "oms-dev-create-order-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "create_order_logs" {
  role       = aws_iam_role.create_order_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "create_order_dynamodb_policy" {
  name = "${var.project_name}-${var.environment}-create-order-dynamodb-policy"

  description = "Allows the create order Lambda to read products and create orders"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ReadProducts"
        Effect = "Allow"

        Action = [
          "dynamodb:GetItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      },
      {
        Sid    = "CreateOrderTransaction"
        Effect = "Allow"

        Action = [
          "dynamodb:PutItem"
        ]

        Resource = aws_dynamodb_table.orders.arn
      }
      ,
      {
        Sid    = "SendMessageToSQS"
        Effect = "Allow"

        Action = [
          "sqs:SendMessage"
        ]

        Resource = aws_sqs_queue.order_processing.arn
      }
    ]
  })
}


resource "aws_iam_role_policy_attachment" "create_order_dynamodb" {
  role       = aws_iam_role.create_order_lambda_role.name
  policy_arn = aws_iam_policy.create_order_dynamodb_policy.arn
}

## IAM ROLE FOR WORKER LAMBDA
resource "aws_iam_role" "worker_order_lambda_role" {
  name = "oms-dev-worker-order-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "worker_order_logs" {
  role       = aws_iam_role.worker_order_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "worker_order_dynamodb_sqs_policy" {
  name = "oms-dev-worker-order-sqs-policy"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ConsumeOrderProcessingMessages"
        Effect = "Allow"

        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]

        Resource = aws_sqs_queue.order_processing.arn
      },
      {
        Sid    = "DynamoDBorderprocessing"
        Effect = "Allow"

        Action = [
          "dynamodb:TransactWriteItems",
          "dynamodb:UpdateItem",
          "dynamodb:Query"
        ]

        Resource = aws_dynamodb_table.orders.arn
      },
      {
        Sid    = "DynamoDBproductprocessing"
        Effect = "Allow"

        Action = [
          "dynamodb:UpdateItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
    ]
  })
}


resource "aws_iam_role_policy_attachment" "worker_order_dynamodb" {
  role       = aws_iam_role.worker_order_lambda_role.name
  policy_arn = aws_iam_policy.worker_order_dynamodb_sqs_policy.arn
}


#IAM LAMBDA GENERATE 

resource "aws_iam_role" "generate_upload_url_lambda_role" {
  name = "oms-dev-generate-upload-url-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "generate_upload_url_logs" {
  role       = aws_iam_role.generate_upload_url_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "generate_upload_url_dynamodb_policy" {
  name = "${var.project_name}-${var.environment}-generate-upload-url-dynamodb-policy"

  description = "Allows the generate upload URL Lambda to read products and create orders"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ReadProducts"
        Effect = "Allow"

        Action = [
          "dynamodb:GetItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      }
      ,
      {
        Sid    = "UploadImageToS3"
        Effect = "Allow"

        Action = [
          "s3:PutObject"
        ]

        Resource = "${aws_s3_bucket.product_images.arn}/products/*"
      }
    ]
  })
}


resource "aws_iam_role_policy_attachment" "generate_upload_url_dynamodb" {
  role       = aws_iam_role.generate_upload_url_lambda_role.name
  policy_arn = aws_iam_policy.generate_upload_url_dynamodb_policy.arn
}

#ROLE IAM LAMBDA CONFIRM PRODUCT IMAGE
resource "aws_iam_role" "confirm_product_image_lambda_role" {
  name = "oms-dev-confirm-product-image-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "confirm_product_image_logs" {
  role       = aws_iam_role.confirm_product_image_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_policy" "confirm_product_image_dynamodb_policy" {
  name = "${var.project_name}-${var.environment}-confirm-product-image-dynamodb-policy"

  description = "Allows the confirm product image Lambda to update products"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "UpdateProductImage"
        Effect = "Allow"

        Action = [
          "dynamodb:UpdateItem",
          "dynamodb:GetItem"
        ]

        Resource = aws_dynamodb_table.products.arn
      },
      {
        Sid    = "HeadS3Object"
        Effect = "Allow"

        Action = [
          "s3:GetObject"
        ]

        Resource = "${aws_s3_bucket.product_images.arn}/products/*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "confirm_product_image_dynamodb" {
  role       = aws_iam_role.confirm_product_image_lambda_role.name
  policy_arn = aws_iam_policy.confirm_product_image_dynamodb_policy.arn
}