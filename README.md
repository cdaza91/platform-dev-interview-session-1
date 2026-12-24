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
| `app.py` | SQS-style entrypoint |
| `chalicelib/consumer.py` | Parses a message and updates HubSpot |
| `chalicelib/hubspot_client.py` | Fake HubSpot client used by tests |
| `chalicelib/queue.py` | In-memory queue and dead-letter queue |
| `events/sample_message.json` | Example payload |
| `tests/` | Unit tests |
