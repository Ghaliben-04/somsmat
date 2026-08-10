import logging
from datetime import datetime, timezone
from typing import Any

from constants import FailureCode, OrderStatus
from repository import OrderRepository


logger = logging.getLogger(__name__)


class RetryableProcessingError(Exception):
    """
    Technical error for which SQS should retry the message.
    """


class OrderService:
    def __init__(
        self,
        repository: OrderRepository | None = None,
    ) -> None:
        self.repository = repository or OrderRepository()

    def process_order(
        self,
        order_id: str,
    ) -> dict[str, Any]:
        """
        Process one order received from SQS.

        Business failures are stored as FAILED and acknowledged.
        Technical failures are raised so SQS can retry.
        """
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError(
                "orderId must be a non-empty string."
            )

        order_id = order_id.strip()

        logger.info(
            "Starting order processing: %s",
            order_id,
        )

        try:
            order = self.repository.get_order(order_id)

        except RuntimeError as error:
            raise RetryableProcessingError(
                f"Unable to read order '{order_id}'."
            ) from error

        if order is None:
            logger.warning(
                "Order does not exist: %s",
                order_id,
            )

            return {
                "orderId": order_id,
                "result": FailureCode.ORDER_NOT_FOUND.value,
            }

        metadata = order["metadata"]
        current_status = metadata.get("status")

        # Idempotence:
        # a command already completed must not be processed again.
        if current_status in {
            OrderStatus.CONFIRMED.value,
            OrderStatus.FAILED.value,
        }:
            logger.info(
                "Order %s already completed with status %s.",
                order_id,
                current_status,
            )

            return {
                "orderId": order_id,
                "status": current_status,
                "result": "ALREADY_PROCESSED",
            }

        if current_status == OrderStatus.PROCESSING.value:
            # Another Worker may already be processing it.
            logger.info(
                "Order %s is already PROCESSING.",
                order_id,
            )

            return {
                "orderId": order_id,
                "status": current_status,
                "result": "ALREADY_PROCESSING",
            }

        if current_status != OrderStatus.PENDING.value:
            logger.warning(
                "Order %s has invalid status %s.",
                order_id,
                current_status,
            )

            return {
                "orderId": order_id,
                "status": current_status,
                "result": FailureCode.INVALID_STATUS.value,
            }

        # Atomic lock:
        # only one Worker can change PENDING to PROCESSING.
        try:
            processing_metadata = self.repository.update_status(
                order_id=order_id,
                current_status=OrderStatus.PENDING.value,
                new_status=OrderStatus.PROCESSING.value,
                additional_fields={
                    "processingStartedAt": (
                        datetime.now(timezone.utc).isoformat()
                    ),
                },
            )

        except RuntimeError as error:
            # Most likely, another Worker changed the status first.
            logger.info(
                "Order %s could not be locked for processing.",
                order_id,
            )

            return {
                "orderId": order_id,
                "result": "LOCK_NOT_ACQUIRED",
            }

        order["metadata"] = processing_metadata

        try:
            result = self.repository.process_order_transaction(
                order
            )

            logger.info(
                "Order confirmed successfully: %s",
                order_id,
            )

            return result

        except RuntimeError as error:
            error_message = str(error)

            # TransactionCanceledException represents a business conflict:
            # insufficient stock, missing product, or invalid order status.
            if "transaction was cancelled" in error_message.lower():
                return self._mark_order_failed(
                    order_id=order_id,
                    failure_code=FailureCode.INVENTORY_CONFLICT,
                    failure_message=(
                        "One or more products are unavailable "
                        "or have insufficient stock."
                    ),
                )

            # Other failures may be temporary: throttling, networking,
            # or an AWS service problem. SQS must retry them.
            raise RetryableProcessingError(
                f"Technical failure while processing "
                f"order '{order_id}'."
            ) from error

    def _mark_order_failed(
        self,
        order_id: str,
        failure_code: FailureCode,
        failure_message: str,
    ) -> dict[str, Any]:
        processed_at = datetime.now(
            timezone.utc
        ).isoformat()

        try:
            failed_order = self.repository.update_status(
                order_id=order_id,
                current_status=OrderStatus.PROCESSING.value,
                new_status=OrderStatus.FAILED.value,
                additional_fields={
                    "failureCode": failure_code.value,
                    "failureMessage": failure_message,
                    "processedAt": processed_at,
                },
            )

        except RuntimeError as error:
            # If FAILED cannot be persisted because of a technical
            # problem, SQS must retry the message.
            raise RetryableProcessingError(
                f"Unable to mark order '{order_id}' as FAILED."
            ) from error

        logger.warning(
            "Order %s failed: %s",
            order_id,
            failure_code.value,
        )

        return {
            "orderId": order_id,
            "status": failed_order["status"],
            "failureCode": failure_code.value,
            "failureMessage": failure_message,
        }