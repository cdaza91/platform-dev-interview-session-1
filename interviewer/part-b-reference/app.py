import logging

from chalicelib.consumer import CashflowConsumer, PoisonMessageError
from chalicelib.hubspot_client import HubspotError

logger = logging.getLogger(__name__)


def handle_sqs_event(
    event, consumer: CashflowConsumer, queue=None, max_receive_count=3
):
    """Process records and keep failed work on the queue or DLQ.

    Returns SQS partial-batch failure ids so successful records can be deleted
    without acking the ones that still need retry.
    """
    failures = []
    for record in event.get("Records", []):
        message_id = record.get("messageId")
        receive_count = int(
            (record.get("attributes") or {}).get("ApproximateReceiveCount", "1")
        )
        try:
            consumer.process_record(record)
        except PoisonMessageError as exc:
            logger.error("Poison message %s: %s", message_id, exc)
            if queue is not None:
                queue.send_to_dlq(record)
        except HubspotError as exc:
            logger.error(
                "HubSpot failed for message %s status=%s", message_id, exc.status_code
            )
            _retry_or_dead_letter(
                record, queue, receive_count, max_receive_count, failures, message_id
            )
        except Exception as exc:
            logger.error("Failed to process message %s: %s", message_id, exc)
            _retry_or_dead_letter(
                record, queue, receive_count, max_receive_count, failures, message_id
            )
    return {
        "batchItemFailures": [{"itemIdentifier": message_id} for message_id in failures]
    }


def _retry_or_dead_letter(
    record, queue, receive_count, max_receive_count, failures, message_id
):
    if receive_count >= max_receive_count:
        if queue is not None:
            queue.send_to_dlq(record)
        return
    if queue is not None:
        queue.requeue(record)
    failures.append(message_id)
