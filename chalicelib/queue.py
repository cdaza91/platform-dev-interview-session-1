import time
from collections import deque
from datetime import datetime, timezone


class InMemoryQueue:
    """Tiny SQS stand-in: a main queue and a dead-letter queue."""

    def __init__(self, clock=time.time):
        self.messages = deque()
        self.dead_letter = deque()
        self.clock = clock

    def send(self, body, message_id):
        self.messages.append(
            {
                "messageId": message_id,
                "body": body,
                "attributes": {"ApproximateReceiveCount": "0"},
            }
        )

    def receive_batch(self, batch_size=10):
        """Take up to batch_size messages, leaving any still waiting on a delay."""
        now = self.clock()
        batch = []
        waiting = []
        while self.messages and len(batch) < batch_size:
            message = self.messages.popleft()
            if message.get("not_before", 0) > now:
                waiting.append(message)
                continue
            message.pop("not_before", None)
            receive_count = int(message["attributes"]["ApproximateReceiveCount"]) + 1
            message["attributes"]["ApproximateReceiveCount"] = str(receive_count)
            batch.append(message)
        self.messages.extendleft(reversed(waiting))
        return batch

    def requeue(self, message, delay=0):
        message["not_before"] = self.clock() + delay
        self.messages.append(message)

    def send_to_dlq(self, message, error):
        message["error"] = error
        message["failed_at"] = datetime.fromtimestamp(
            self.clock(), timezone.utc
        ).isoformat()
        self.dead_letter.append(message)

    def redrive(self, message_id=None):
        """Move one dead-lettered message, or all of them, back to the main queue.

        Returns how many messages were moved.
        """
        moved = [
            message
            for message in self.dead_letter
            if message_id is None or message.get("messageId") == message_id
        ]
        for message in moved:
            self.dead_letter.remove(message)
            del message["error"], message["failed_at"]
            # Start again at zero, or the next failure would dead-letter it at once.
            message["attributes"]["ApproximateReceiveCount"] = "0"
            self.requeue(message)
        return len(moved)
