import logging
import os

import requests

logger = logging.getLogger(__name__)

HUBSPOT_BASE_URL = "https://api.hubapi.com"


class HubspotClient:
    def __init__(self, access_token=None, session=None):
        self.access_token = access_token or os.environ["HUBSPOT_ACCESS_TOKEN"]
        self.session = session or requests.Session()

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    def update_deal(self, deal_id, properties):
        url = f"{HUBSPOT_BASE_URL}/crm/v3/objects/deals/{deal_id}"
        headers = self._headers()
        # Log the outbound call so we can debug HubSpot failures in CloudWatch.
        logger.info(
            "Updating HubSpot deal %s headers=%s properties=%s",
            deal_id,
            headers,
            properties,
        )
        response = self.session.patch(
            url, json={"properties": properties}, headers=headers, timeout=10
        )
        response.raise_for_status()
        return response.json()

    def create_deal_note(self, deal_id, body):
        url = f"{HUBSPOT_BASE_URL}/crm/v3/objects/notes"
        payload = {
            "properties": {"hs_note_body": body, "hs_timestamp": "0"},
            "associations": [
                {
                    "to": {"id": deal_id},
                    "types": [
                        {
                            "associationCategory": "HUBSPOT_DEFINED",
                            "associationTypeId": 214,
                        }
                    ],
                }
            ],
        }
        response = self.session.post(
            url, json=payload, headers=self._headers(), timeout=10
        )
        response.raise_for_status()
        return response.json()
