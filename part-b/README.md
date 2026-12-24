# Part B starter — cashflow SQS consumer

This is a small local stand-in for a Chalice SQS worker. It reads a cashflow notification and updates a HubSpot deal through a fake client. You do not need AWS or a real HubSpot token.

## Setup

```bash
cd part-b
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

The starter tests should pass before you change anything.

## Task (interview)

Add **retry** and **dead-letter** handling to this SQS consumer.

You may use any AI coding tool. Talk through what you are asking it to do, and check the result before you trust it.

Constraints that matter in production:

- SQS delivery is at-least-once.
- HubSpot can return 429 or 5xx. Those can be retried.
- A malformed message will never succeed. Retrying it forever is not useful.
- After a bounded number of failures, the message should land on a dead-letter queue instead of disappearing.
- Do not log secrets or full auth headers.

## What is already here

| Path | Role |
| --- | --- |
| `app.py` | SQS-style entrypoint. Today it processes records and always returns success. |
| `chalicelib/consumer.py` | Parses the message and calls HubSpot. |
| `chalicelib/hubspot_client.py` | Fake HubSpot client used by tests. |
| `chalicelib/queue.py` | In-memory queue + DLQ so you can test without AWS. |
| `events/sample_message.json` | Example payload. |
| `tests/` | Happy-path tests only. |

## Done looks like

- Transient HubSpot failures are retried with backoff.
- Poison messages go to the DLQ after the retry budget.
- A redelivered message does not create a second HubSpot note.
- You added or updated tests that would fail if retry or DLQ handling were missing.
- You can explain what happens when HubSpot is down for one record in a batch of two.

If your AI tool fails during the session, say so. The interviewer has a fallback environment.
