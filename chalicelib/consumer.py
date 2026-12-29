import json
import logging

from chalicelib.hubspot_client import HubspotError

logger = logging.getLogger(__name__)


class InvalidMessage(Exception):
    """The message can never be processed, however often it is retried."""


def is_permanent(exc):
    """Return True if retrying the message cannot help."""
    if isinstance(exc, HubspotError):
        status = exc.status_code
        return status is not None and 400 <= status < 500 and status != 429
    return isinstance(exc, InvalidMessage)


def _parse_body(record):
    try:
        body = json.loads(record["body"])
    except (KeyError, TypeError, ValueError) as exc:
        raise InvalidMessage("body is missing or not valid JSON") from exc
    if not isinstance(body, dict):
        raise InvalidMessage("body is not a JSON object")
    missing = [field for field in ("deal_id", "analysis_id") if not body.get(field)]
    if missing:
        raise InvalidMessage(f"missing required fields: {', '.join(missing)}")
    return body


class CashflowConsumer:
    def __init__(self, hubspot):
        self.hubspot = hubspot

    def process_record(self, record):
        body = _parse_body(record)
        deal_id = body["deal_id"]
        properties = {
            "cashflow_status": body.get("status", "complete"),
            "annual_sales": str(body.get("annual_sales", "")),
        }
        self.hubspot.update_deal(deal_id, properties)
        note = f"Cashflow analysis {body['analysis_id']} completed for deal {deal_id}"
        # A retry may follow an attempt that saved the note but lost the response.
        if not self.hubspot.has_deal_note(deal_id, note):
            self.hubspot.create_deal_note(deal_id, note)
        logger.info("Synced cashflow result for deal %s", deal_id)
