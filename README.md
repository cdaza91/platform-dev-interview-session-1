# Cashflow HubSpot sync

Chalice SQS consumer that updates HubSpot deals when cashflow analysis finishes.

## Local setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

Set `HUBSPOT_ACCESS_TOKEN` and `QUEUE_CASHFLOW_NAME` for a deployed stage. Local tests mock HubSpot.

## Layout

| Path | Role |
| --- | --- |
| `app.py` | Chalice SQS handler |
| `chalicelib/cashflow_sync.py` | Parses a message, retries HubSpot, writes a deal note |
| `chalicelib/hubspot_client.py` | HubSpot CRM client |
| `events/sample_batch.json` | Example SQS batch |
| `tests/` | Unit tests |
