class HubspotError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


class FakeHubspotClient:
    def __init__(self):
        self.deals = {}
        self.notes = []
        self.fail_with = None
        self.update_calls = 0

    def update_deal(self, deal_id, properties):
        self.update_calls += 1
        self._maybe_fail()
        current = self.deals.setdefault(deal_id, {})
        current.update(properties)
        return {"id": deal_id, "properties": dict(current)}

    def create_deal_note(self, deal_id, body):
        self._maybe_fail()
        note = {"id": f"note-{len(self.notes) + 1}", "deal_id": deal_id, "body": body}
        self.notes.append(note)
        return note

    def _maybe_fail(self):
        if self.fail_with is None:
            return
        error = self.fail_with
        if isinstance(error, list):
            if not error:
                return
            next_error = error.pop(0)
            if next_error is None:
                return
            raise next_error
        self.fail_with = None
        raise error
