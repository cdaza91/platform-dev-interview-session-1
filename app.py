import logging

from chalicelib.consumer import CashflowConsumer

logger = logging.getLogger(__name__)


def handle_sqs_event(event, consumer: CashflowConsumer):
    """Process an SQS-style event."""
    records = event.get("Records", [])
    for record in records:
        try:
            consumer.process_record(record)
        except Exception as exc:
            logger.error(
                "Failed to process message %s: %s", record.get("messageId"), exc
            )
    return {"ok": True, "processed": len(records)}
