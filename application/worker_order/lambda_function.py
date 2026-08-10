import json
import logging
import os
from typing import Any

from service import OrderService, RetryableProcessingError


logger = logging.getLogger()
logger.setLevel(
    os.environ.get("LOG_LEVEL", "INFO")
)

service = OrderService()


def lambda_handler(
    event: dict[str, Any],
    context: Any,
) -> dict[str, list[dict[str, str]]]:
    batch_item_failures: list[dict[str, str]] = []

    for record in event.get("Records", []):
        message_id = record.get("messageId", "unknown")

        try:
            message_body = json.loads(
                record.get("body") or "{}"
            )

            order_id = message_body.get("orderId")

            if not isinstance(order_id, str) or not order_id.strip():
                logger.error(
                    "Invalid SQS message %s: orderId missing.",
                    message_id,
                )

                # Message invalide : pas de retry.
                # Sinon il tournerait inutilement jusqu'à la DLQ.
                continue

            result = service.process_order(
                order_id.strip()
            )

            logger.info(
                "Message %s processed successfully. Result: %s",
                message_id,
                result,
            )

        except json.JSONDecodeError:
            logger.error(
                "Invalid JSON in SQS message %s.",
                message_id,
            )

            # Message irrécupérable : aucun retry.
            continue

        except ValueError as error:
            logger.error(
                "Invalid message %s: %s",
                message_id,
                error,
            )

            # Erreur de données définitive : aucun retry.
            continue

        except RetryableProcessingError as error:
            logger.exception(
                "Retryable error for message %s: %s",
                message_id,
                error,
            )

            batch_item_failures.append(
                {
                    "itemIdentifier": message_id
                }
            )

        except Exception as error:
            logger.exception(
                "Unexpected error for message %s: %s",
                message_id,
                error,
            )

            batch_item_failures.append(
                {
                    "itemIdentifier": message_id
                }
            )

    return {
        "batchItemFailures": batch_item_failures
    }