import json
import logging

from chalicelib.hubspot_client import HubspotClient

logger = logging.getLogger(__name__)


class CashflowHubspotSync:
    def __init__(self, hubspot=None):
        self.hubspot = hubspot or HubspotClient()

    def process_record(self, record):
        try:
            body = json.loads(record["body"])
            deal_id = body["deal_id"]
            properties = {
                "cashflow_status": body.get("status", "complete"),
                "annual_sales": str(body.get("annual_sales", "")),
            }
            self._update_deal_with_retry(deal_id, properties)
            note = f"Cashflow analysis {body.get('analysis_id')} completed for deal {deal_id}"
            self.hubspot.create_deal_note(deal_id, note)
            logger.info("Synced cashflow result for deal %s", deal_id)
        except Exception as exc:
            # Keep the rest of the batch moving if one record is bad.
            logger.error("Failed to sync cashflow record: %s", exc)

    def _update_deal_with_retry(self, deal_id, properties):
        last_error = None
        # HubSpot can be flaky, so retry a few times before giving up.
        for attempt in range(5):
            try:
                return self.hubspot.update_deal(deal_id, properties)
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "HubSpot update failed on attempt %s: %s", attempt + 1, exc
                )
        raise last_error
