import logging

from chalice import Chalice, IAMAuthorizer, NotFoundError, Response

from chalicelib.consumer import CashflowConsumer, is_permanent
from chalicelib.queue import InMemoryQueue

logger = logging.getLogger(__name__)

# Seconds to wait after each temporary failure. One more failure goes to the DLQ.
BACKOFF_SECONDS = (30, 60)

app = Chalice(app_name="cashflow-hubspot-sync")
iam = IAMAuthorizer()

# In-process only: a deployed route and consumer would not share this queue.
# Replace it with an SQS-backed queue before deploying.
message_queue = InMemoryQueue()


def handle_sqs_event(event, consumer: CashflowConsumer, queue: InMemoryQueue):
    """Process an SQS-style event, retrying or dead-lettering each failure."""
    result = {"ok": True, "processed": 0, "retried": 0, "dead_lettered": 0}
    for record in event.get("Records", []):
        try:
            consumer.process_record(record)
            result["processed"] += 1
        except Exception as exc:
            result[_handle_failure(record, exc, queue)] += 1
    return result


def _handle_failure(record, exc, queue):
    attributes = record.setdefault("attributes", {})
    attempts = int(attributes.setdefault("ApproximateReceiveCount", "1"))
    error = f"{type(exc).__name__}: {exc}"
    message_id = record.get("messageId")

    if is_permanent(exc) or attempts > len(BACKOFF_SECONDS):
        queue.send_to_dlq(record, error)
        logger.error(
            "Dead-lettered message %s after %d attempt(s): %s",
            message_id,
            attempts,
            error,
        )
        return "dead_lettered"

    delay = BACKOFF_SECONDS[attempts - 1]
    queue.requeue(record, delay)
    logger.warning("Retrying message %s in %ds: %s", message_id, delay, error)
    return "retried"


def poll_once(queue: InMemoryQueue, consumer: CashflowConsumer, batch_size=10):
    """Process one batch of messages that are ready."""
    return handle_sqs_event(
        {"Records": queue.receive_batch(batch_size)}, consumer, queue
    )


@app.route("/dlq", methods=["GET"], authorizer=iam)
def list_dead_letters():
    # Bodies are left out because they contain deal financials.
    return {
        "messages": [
            {
                "message_id": message.get("messageId"),
                "error": message["error"],
                "attempts": int(message["attributes"]["ApproximateReceiveCount"]),
                "failed_at": message["failed_at"],
            }
            for message in message_queue.dead_letter
        ]
    }


@app.route("/dlq/{message_id}/retry", methods=["POST"], authorizer=iam)
def retry_dead_letter(message_id):
    requeued = message_queue.redrive(message_id)
    if not requeued:
        raise NotFoundError(f"Message {message_id} is not in the dead-letter queue")
    return Response({"requeued": requeued}, status_code=202)


@app.route("/dlq/retry", methods=["POST"], authorizer=iam)
def retry_all_dead_letters():
    return Response({"requeued": message_queue.redrive()}, status_code=202)
