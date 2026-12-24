import json
import logging
import time

from chalicelib.hubspot_client import HubspotError

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class PoisonMessageError(Exception):
    """Raised when the SQS body can never be processed."""


class CashflowConsumer:
    def __init__(self, hubspot, processed=None, sleeper=None, max_attempts=3):
        self.hubspot = hubspot
        self.processed = processed if processed is not None else set()
        self.sleeper = sleeper or time.sleep
        self.max_attempts = max_attempts

    def process_record(self, record):
        body = self._parse_body(record)
        idempotency_key = f"{body['deal_id']}:{body['analysis_id']}"
        if idempotency_key in self.processed:
            logger.info("Skipping already synced cashflow result %s", idempotency_key)
            return

        properties = {
            "cashflow_status": body.get("status", "complete"),
            "annual_sales": str(body.get("annual_sales", "")),
        }
        self._update_deal_with_retry(body["deal_id"], properties)
        note = f"Cashflow analysis {body['analysis_id']} completed for deal {body['deal_id']}"
        self.hubspot.create_deal_note(body["deal_id"], note)
        self.processed.add(idempotency_key)
        logger.info("Synced cashflow result for deal %s", body["deal_id"])

    def _parse_body(self, record):
        try:
            body = json.loads(record["body"])
        except (TypeError, json.JSONDecodeError) as exc:
            raise PoisonMessageError("Message body is not valid JSON") from exc
        if not body.get("deal_id") or not body.get("analysis_id"):
            raise PoisonMessageError("deal_id and analysis_id are required")
        return body

    def _update_deal_with_retry(self, deal_id, properties):
        last_error = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                return self.hubspot.update_deal(deal_id, properties)
            except HubspotError as exc:
                last_error = exc
                if (
                    exc.status_code not in RETRYABLE_STATUS_CODES
                    or attempt == self.max_attempts
                ):
                    raise
                delay = 0.05 * (2 ** (attempt - 1))
                logger.warning(
                    "Retryable HubSpot error status=%s attempt=%s deal_id=%s",
                    exc.status_code,
                    attempt,
                    deal_id,
                )
                self.sleeper(delay)
        raise last_error
