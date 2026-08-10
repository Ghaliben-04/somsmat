# Serverless Order Management System on AWS

A serverless Order Management System built on AWS and fully provisioned with Terraform.

The project demonstrates how to design an event-driven backend for managing products, orders, inventory processing, and product images using managed AWS services.

## Architecture

The application is built around the following AWS services:

- Amazon API Gateway (HTTP API)
- AWS Lambda
- Amazon DynamoDB
- Amazon SQS
- Amazon S3
- AWS IAM
- Amazon CloudWatch
- Terraform

## Architecture Overview

```text
                         ┌─────────────────┐
                         │     Client      │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │   API Gateway   │
                         │    HTTP API     │
                         └────────┬────────┘
                                  │
             ┌────────────────────┼────────────────────┐
             │                    │                    │
             ▼                    ▼                    ▼
      Product Lambdas      Create Order Lambda    Image Lambdas
             │                    │                    │
             ▼                    ▼                    ├──────────────► S3
        DynamoDB               DynamoDB                │
                                  │                    ▼
                                  ▼                 DynamoDB
                                 SQS
                                  │
                                  ▼
                           Order Worker Lambda
                                  │
                                  ▼
                              DynamoDB
```

## Features

### Product Management

The API provides endpoints for:

- Creating products
- Updating products
- Deleting products
- Retrieving a product
- Listing products

Product information is persisted in DynamoDB.

### Order Processing

Orders are accepted through API Gateway and processed asynchronously.

```text
Client
→ API Gateway
→ Create Order Lambda
→ SQS
→ Order Worker Lambda
→ DynamoDB
```

Using SQS decouples order creation from inventory processing and allows the worker layer to scale independently.

The order worker handles inventory updates and order status changes.

### Product Image Uploads

Product images are stored in a private Amazon S3 bucket.

Instead of sending image files through API Gateway and Lambda, the backend generates a temporary S3 presigned URL.

```text
Client
→ API Gateway
→ Generate Upload URL Lambda
→ Presigned URL
→ Direct PUT to S3
```

After the upload, the client confirms the image:

```text
Client
→ Image Confirmation Lambda
→ Verify S3 object
→ Update product in DynamoDB
```

DynamoDB stores the S3 object key associated with the product rather than the image itself.

This keeps binary data in S3 while DynamoDB stores only the application metadata.


## Infrastructure as Code

The entire AWS infrastructure is managed with Terraform.

This includes:

- API Gateway routes and integrations
- Lambda functions
- IAM roles and policies
- DynamoDB tables
- SQS queues
- Dead-letter queue
- S3 bucket
- Lambda event source mappings
- CloudWatch logging
- Resource permissions

Typical deployment workflow:

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

To remove the development environment:

```bash
terraform destroy
```

## Reliability

The asynchronous processing architecture uses Amazon SQS to decouple order submission from order processing.

A Dead-Letter Queue (DLQ) is used for messages that cannot be processed successfully after the configured retry attempts.

This prevents failed messages from being silently lost and allows them to be inspected or reprocessed.

## Security

The project follows several AWS security principles:

- Private S3 bucket
- S3 Block Public Access
- Temporary presigned URLs for uploads
- IAM least-privilege permissions
- Resource-based Lambda permissions for API Gateway
- No AWS credentials exposed to clients
- Environment configuration separated from application code

Authentication and role-based authorization are intentionally outside the scope of the current version.

## DynamoDB

DynamoDB is used for product and order persistence.

The project uses DynamoDB's serverless capacity model (`PAY_PER_REQUEST`), avoiding manually provisioned read and write capacity for this development workload.

DynamoDB also provides managed high availability across multiple Availability Zones within an AWS Region.

## Project Structure

```text
order-management-system/
│
├── infrastructure/
│   ├── api_gateway.tf
│   ├── dynamodb.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── s3.tf
│   ├── sqs.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── ...
│
├── lambdas/
│   ├── create_product/
│   ├── get_product/
│   ├── get_products/
│   ├── update_product/
│   ├── delete_product/
│   ├── create_order/
│   ├── order_worker/
│   ├── generate_upload_url/
│   └── confirm_product_image/
│
└── README.md
```

> The exact structure may vary depending on the local packaging used for the Lambda functions.

## Key Design Decisions

**Why serverless?**

The workload is event-driven and does not require permanently running compute resources. Lambda, DynamoDB, SQS and API Gateway provide managed scaling while reducing infrastructure management.

**Why DynamoDB?**

The access patterns are simple and well suited to key-value/document storage. DynamoDB also integrates naturally with a serverless architecture.

**Why SQS?**

Order submission and order processing are decoupled so that temporary processing failures or traffic spikes do not directly affect the API request path.

**Why S3 presigned URLs?**

Images can be uploaded directly from the client to S3 without passing large binary payloads through API Gateway and Lambda.

**Why no VPC?**

The current application only communicates with managed AWS services such as DynamoDB, SQS and S3. There are no private resources such as RDS or ElastiCache that require Lambda functions to run inside a VPC.


## Technologies

**Cloud:** AWS  
**Infrastructure as Code:** Terraform  
**Backend:** Python  
**SDK:** Boto3  
**Architecture:** Serverless / Event-Driven  
**API:** Amazon API Gateway HTTP API  
**Database:** Amazon DynamoDB  
**Messaging:** Amazon SQS  
**Object Storage:** Amazon S3
