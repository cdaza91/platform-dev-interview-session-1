import json

import pytest
from chalice import IAMAuthorizer
from chalice.test import Client

import app as app_module
from app import handle_sqs_event, poll_once
from chalicelib.consumer import CashflowConsumer
from chalicelib.hubspot_client import FakeHubspotClient, HubspotError
from chalicelib.queue import InMemoryQueue


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def queue(clock, monkeypatch):
    queue = InMemoryQueue(clock=clock)
    monkeypatch.setattr(app_module, "message_queue", queue)
    return queue


@pytest.fixture
def hubspot():
    return FakeHubspotClient()


@pytest.fixture
def consumer(hubspot):
    return CashflowConsumer(hubspot)


def _body(**overrides):
    body = {"deal_id": "deal-1", "analysis_id": "an-1", "annual_sales": 120000}
    body.update(overrides)
    return json.dumps({k: v for k, v in body.items() if v is not None})


def _counts(processed=0, retried=0, dead_lettered=0):
    return {
        "ok": True,
        "processed": processed,
        "retried": retried,
        "dead_lettered": dead_lettered,
    }


def test_temporary_failure_is_retried_after_backoff(queue, clock, hubspot, consumer):
    queue.send(_body(), "msg-1")
    hubspot.fail_with = HubspotError("unavailable", 503)

    assert poll_once(queue, consumer) == _counts(retried=1)
    clock.now += 29
    assert poll_once(queue, consumer) == _counts()
    clock.now += 1
    assert poll_once(queue, consumer) == _counts(processed=1)

    assert len(hubspot.notes) == 1
    assert not queue.messages and not queue.dead_letter


def test_third_temporary_failure_goes_to_dlq(queue, clock, hubspot, consumer):
    queue.send(_body(), "msg-1")

    for wait in (30, 60):
        hubspot.fail_with = HubspotError("unavailable", 503)
        assert poll_once(queue, consumer) == _counts(retried=1)
        clock.now += wait - 1
        assert poll_once(queue, consumer) == _counts()
        clock.now += 1

    hubspot.fail_with = HubspotError("unavailable", 503)
    assert poll_once(queue, consumer) == _counts(dead_lettered=1)
    assert not queue.messages
    assert "unavailable" in queue.dead_letter[0]["error"]


@pytest.mark.parametrize(
    "body",
    ["not json", "[]", None, _body(deal_id=None), _body(analysis_id=None)],
)
def test_invalid_message_goes_straight_to_dlq(queue, hubspot, consumer, body):
    queue.send(body, "msg-1")

    assert poll_once(queue, consumer) == _counts(dead_lettered=1)
    assert hubspot.deals == {} and hubspot.notes == []


@pytest.mark.parametrize(
    "error, expected",
    [
        (HubspotError("not found", 404), _counts(dead_lettered=1)),
        (HubspotError("rate limited", 429), _counts(retried=1)),
        (HubspotError("connection reset"), _counts(retried=1)),
        (RuntimeError("unexpected"), _counts(retried=1)),
    ],
)
def test_failure_type_decides_retry_or_dlq(queue, hubspot, consumer, error, expected):
    queue.send(_body(), "msg-1")
    hubspot.fail_with = error

    assert poll_once(queue, consumer) == expected


def test_one_bad_record_does_not_stop_the_batch(queue, hubspot, consumer):
    queue.send("not json", "bad")
    queue.send(_body(), "good")

    assert poll_once(queue, consumer) == _counts(processed=1, dead_lettered=1)
    assert "deal-1" in hubspot.deals


def test_record_without_receive_count_can_be_retried(queue, clock, hubspot, consumer):
    hubspot.fail_with = HubspotError("unavailable", 503)
    event = {"Records": [{"messageId": "msg-1", "body": _body()}]}

    assert handle_sqs_event(event, consumer, queue) == _counts(retried=1)
    clock.now += 30
    assert poll_once(queue, consumer) == _counts(processed=1)


def test_waiting_messages_keep_their_order(queue, clock):
    for message_id in ("a", "b"):
        queue.requeue({"messageId": message_id, "attributes": {"ApproximateReceiveCount": "1"}}, 30)
    queue.send(_body(), "ready")

    assert [m["messageId"] for m in queue.receive_batch()] == ["ready"]
    clock.now += 30
    assert [m["messageId"] for m in queue.receive_batch()] == ["a", "b"]


def test_retry_does_not_duplicate_a_note_that_was_saved(queue, clock):
    class LostResponseClient(FakeHubspotClient):
        def create_deal_note(self, deal_id, body):
            super().create_deal_note(deal_id, body)
            raise HubspotError("timed out")

    hubspot = LostResponseClient()
    consumer = CashflowConsumer(hubspot)
    queue.send(_body(), "msg-1")

    assert poll_once(queue, consumer) == _counts(retried=1)
    clock.now += 30
    assert poll_once(queue, consumer) == _counts(processed=1)
    assert len(hubspot.notes) == 1


def _dead_letter(queue, *message_ids):
    for message_id in message_ids:
        queue.send(_body(analysis_id=message_id), message_id)
    for message in queue.receive_batch():
        message["attributes"]["ApproximateReceiveCount"] = "3"
        queue.send_to_dlq(message, "HubspotError: unavailable")


def test_list_dlq_hides_message_bodies(queue):
    _dead_letter(queue, "msg-1")

    with Client(app_module.app) as client:
        response = client.http.get("/dlq")

    assert response.status_code == 200
    assert response.json_body == {
        "messages": [
            {
                "message_id": "msg-1",
                "error": "HubspotError: unavailable",
                "attempts": 3,
                "failed_at": "1970-01-01T00:16:40+00:00",
            }
        ]
    }


def test_retry_one_message_resets_its_attempts(queue, hubspot, consumer):
    _dead_letter(queue, "msg-1", "msg-2")

    with Client(app_module.app) as client:
        response = client.http.post("/dlq/msg-1/retry")

    assert (response.status_code, response.json_body) == (202, {"requeued": 1})
    assert [m["messageId"] for m in queue.dead_letter] == ["msg-2"]

    # With its attempts reset, another temporary failure is retried, not dead-lettered.
    hubspot.fail_with = HubspotError("unavailable", 503)
    assert poll_once(queue, consumer) == _counts(retried=1)


def test_retry_all_messages(queue, consumer):
    _dead_letter(queue, "msg-1", "msg-2")

    with Client(app_module.app) as client:
        response = client.http.post("/dlq/retry")

    assert (response.status_code, response.json_body) == (202, {"requeued": 2})
    assert not queue.dead_letter
    assert poll_once(queue, consumer) == _counts(processed=2)


def test_retry_unknown_message_returns_404(queue):
    _dead_letter(queue, "msg-1")

    with Client(app_module.app) as client:
        response = client.http.post("/dlq/unknown/retry")

    assert response.status_code == 404
    assert len(queue.dead_letter) == 1


def test_every_route_requires_iam():
    entries = [e for methods in app_module.app.routes.values() for e in methods.values()]

    assert len(entries) == 3
    assert all(isinstance(e.authorizer, IAMAuthorizer) for e in entries)
