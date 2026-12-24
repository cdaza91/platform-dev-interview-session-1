from collections import deque


class InMemoryQueue:
    """Tiny SQS stand-in: a main queue and a dead-letter queue."""

    def __init__(self):
        self.messages = deque()
        self.dead_letter = deque()

    def send(self, body, message_id):
        self.messages.append(
            {
                "messageId": message_id,
                "body": body,
                "attributes": {"ApproximateReceiveCount": "0"},
            }
        )

    def receive_batch(self, batch_size=10):
        batch = []
        while self.messages and len(batch) < batch_size:
            message = self.messages.popleft()
            receive_count = int(message["attributes"]["ApproximateReceiveCount"]) + 1
            message["attributes"]["ApproximateReceiveCount"] = str(receive_count)
            batch.append(message)
        return batch

    def requeue(self, message):
        self.messages.append(message)

    def send_to_dlq(self, message):
        self.dead_letter.append(message)
