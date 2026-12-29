# Cashflow HubSpot sync

Consumes cashflow analysis notifications and updates the matching HubSpot deal.

## Local setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

The local runner uses an in-memory queue and a fake HubSpot client. AWS credentials and a HubSpot token are not required.

## Layout

| Path | Role |
| --- | --- |
| `app.py` | SQS-style entrypoint, retry rules and dead-letter routes |
| `chalicelib/consumer.py` | Parses a message and updates HubSpot |
| `chalicelib/hubspot_client.py` | Fake HubSpot client used by tests |
| `chalicelib/queue.py` | In-memory queue and dead-letter queue |
| `events/sample_message.json` | Example payload |
| `tests/` | Unit tests |

## Failed messages

| Failure | What happens |
| --- | --- |
| HubSpot 429, 5xx or no status code, or an unexpected error | Tried 3 times in total, waiting 30s then 60s, then dead-lettered |
| Any other HubSpot 4xx | Dead-lettered on the first failure |
| Invalid JSON, or no `deal_id` or `analysis_id` | Dead-lettered before any HubSpot call |

These routes list and retry dead-lettered messages:

| Route | Result |
| --- | --- |
| `GET /dlq` | Lists message ID, error, attempts and failure time. Bodies are left out because they contain deal financials. |
| `POST /dlq/{message_id}/retry` | Moves one message back to the main queue. Returns 404 if it isn't in the dead-letter queue. |
| `POST /dlq/retry` | Moves every message back to the main queue |

Retrying only requeues a message, with its attempts reset. `poll_once(queue, consumer)` in `app.py` then processes it.

The routes require AWS IAM authorization when deployed. `chalice local` does not enforce it.

### Known limits

- **The queue is in memory.** Deployed routes and consumers would run in separate processes and not share it, so production needs an SQS-backed queue.
- **Nothing calls `poll_once` automatically.** There is no background loop.
- **A late retry can overwrite newer data.** If a newer analysis for the same deal succeeds first, retrying the older one replaces it. The payload has no timestamp or version to detect this.
- **The duplicate-note check is not atomic.** Two consumers running at once could still both create a note.
- **A rejected HubSpot token (401 or 403) dead-letters messages immediately.** Fix the token, then retry them all.
