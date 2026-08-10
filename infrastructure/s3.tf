# S3 Bucket - Product Images

resource "aws_s3_bucket" "product_images" {
  bucket = "${var.project_name}-${var.environment}-product-images"

  tags = {
    Name        = "${var.project_name}-${var.environment}-product-images"
    Environment = var.environment
    Project     = var.project_name
  }
}

# Block all public access

resource "aws_s3_bucket_public_access_block" "product_images" {
  bucket = aws_s3_bucket.product_images.id

  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}

#chiffrement

resource "aws_s3_bucket_server_side_encryption_configuration" "product_images" {
  bucket = aws_s3_bucket.product_images.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

#versionning

resource "aws_s3_bucket_versioning" "product_images" {
  bucket = aws_s3_bucket.product_images.id

  versioning_configuration {
    status = "Enabled"
  }
}

## lifecycle

resource "aws_s3_bucket_lifecycle_configuration" "product_images" {
  bucket = aws_s3_bucket.product_images.id

  rule {
    id     = "cleanup-old-versions"
    status = "Enabled"

    noncurrent_version_expiration {
      noncurrent_days = 30
    }
  }

  depends_on = [
    aws_s3_bucket_versioning.product_images
  ]
}

#cors
resource "aws_s3_bucket_cors_configuration" "product_images" {
  bucket = aws_s3_bucket.product_images.id

  cors_rule {
    allowed_methods = [
      "PUT",
      "GET"
    ]

    allowed_origins = [
      "http://localhost:3000"
    ]

    allowed_headers = [
      "*"
    ]

    expose_headers = [
      "ETag"
    ]

    max_age_seconds = 3600
  }
}

