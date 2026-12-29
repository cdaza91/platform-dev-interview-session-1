class HubspotError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


class FakeHubspotClient:
    """In-memory HubSpot stand-in. Tests can force the next call to fail."""

    def __init__(self):
        self.deals = {}
        self.notes = []
        self.fail_with = None

    def update_deal(self, deal_id, properties):
        self._maybe_fail()
        current = self.deals.setdefault(deal_id, {})
        current.update(properties)
        return {"id": deal_id, "properties": dict(current)}

    def create_deal_note(self, deal_id, body):
        self._maybe_fail()
        note = {"id": f"note-{len(self.notes) + 1}", "deal_id": deal_id, "body": body}
        self.notes.append(note)
        return note

    def has_deal_note(self, deal_id, body):
        self._maybe_fail()
        return any(
            note["deal_id"] == deal_id and note["body"] == body for note in self.notes
        )

    def _maybe_fail(self):
        if self.fail_with is None:
            return
        error = self.fail_with
        self.fail_with = None
        raise error
