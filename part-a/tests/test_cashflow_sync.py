import json
from unittest.mock import Mock

from chalicelib.cashflow_sync import CashflowHubspotSync


def _record(deal_id="deal-1", analysis_id="an-1"):
    return {
        "messageId": "msg-1",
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


def test_process_record_updates_hubspot():
    hubspot = Mock()
    hubspot.update_deal.return_value = {"id": "deal-1"}
    hubspot.create_deal_note.return_value = {"id": "note-1"}

    CashflowHubspotSync(hubspot=hubspot).process_record(_record())

    hubspot.update_deal.assert_called()
    hubspot.create_deal_note.assert_called()


def test_process_record_does_not_raise_when_hubspot_fails():
    hubspot = Mock()
    hubspot.update_deal.side_effect = Exception("hubspot down")

    CashflowHubspotSync(hubspot=hubspot).process_record(_record())


def test_retry_calls_hubspot_more_than_once_on_failure():
    hubspot = Mock()
    hubspot.update_deal.side_effect = [Exception("timeout"), {"id": "deal-1"}]
    hubspot.create_deal_note.return_value = {"id": "note-1"}

    CashflowHubspotSync(hubspot=hubspot).process_record(_record())

    assert hubspot.update_deal.call_count == 2
