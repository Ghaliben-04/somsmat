# DEAD LETTER QUEUE

resource "aws_sqs_queue" "order_processing_dlq" {
  name = "oms-dev-order-processing-dlq"

  message_retention_seconds = 1209600
}


# ORDER PROCESSING QUEUE


resource "aws_sqs_queue" "order_processing" {
  name = "oms-dev-order-processing-queue"

  visibility_timeout_seconds = 60
  message_retention_seconds  = 345600

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.order_processing_dlq.arn
    maxReceiveCount     = 3
  })
}