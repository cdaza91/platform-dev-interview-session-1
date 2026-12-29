import json

from app import handle_sqs_event
from chalicelib.consumer import CashflowConsumer
from chalicelib.hubspot_client import FakeHubspotClient
from chalicelib.queue import InMemoryQueue


def _event(deal_id="deal-1", analysis_id="an-1", message_id="msg-1"):
    return {
        "Records": [
            {
                "messageId": message_id,
                "body": json.dumps(
                    {
                        "taskType": "CASHFLOW_ANALYSIS_NOTIFICATIONS",
                        "deal_id": deal_id,
                        "analysis_id": analysis_id,
                        "status": "complete",
                        "annual_sales": 120000,
                    }
                ),
            }
        ]
    }


def test_handle_sqs_event_updates_deal_and_writes_note():
    hubspot = FakeHubspotClient()
    consumer = CashflowConsumer(hubspot)

    result = handle_sqs_event(_event(), consumer, InMemoryQueue())

    assert result["ok"] is True
    assert hubspot.deals["deal-1"]["cashflow_status"] == "complete"
    assert hubspot.deals["deal-1"]["annual_sales"] == "120000"
    assert len(hubspot.notes) == 1
    assert hubspot.notes[0]["deal_id"] == "deal-1"
