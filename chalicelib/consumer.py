import json
import logging

logger = logging.getLogger(__name__)


class CashflowConsumer:
    def __init__(self, hubspot):
        self.hubspot = hubspot

    def process_record(self, record):
        body = json.loads(record["body"])
        deal_id = body["deal_id"]
        properties = {
            "cashflow_status": body.get("status", "complete"),
            "annual_sales": str(body.get("annual_sales", "")),
        }
        self.hubspot.update_deal(deal_id, properties)
        note = (
            f"Cashflow analysis {body.get('analysis_id')} completed for deal {deal_id}"
        )
        self.hubspot.create_deal_note(deal_id, note)
        logger.info("Synced cashflow result for deal %s", deal_id)
