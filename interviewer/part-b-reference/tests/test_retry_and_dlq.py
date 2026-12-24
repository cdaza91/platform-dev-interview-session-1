import json

from app import handle_sqs_event
from chalicelib.consumer import CashflowConsumer
from chalicelib.hubspot_client import FakeHubspotClient, HubspotError
from chalicelib.queue import InMemoryQueue


def _record(
    message_id="msg-1",
    deal_id="deal-1",
    analysis_id="an-1",
    receive_count="1",
    body=None,
):
    payload = (
        body
        if body is not None
        else json.dumps(
            {
                "taskType": "CASHFLOW_ANALYSIS_NOTIFICATIONS",
                "deal_id": deal_id,
                "analysis_id": analysis_id,
                "status": "complete",
                "annual_sales": 120000,
            }
        )
    )
    return {
        "messageId": message_id,
        "body": payload,
        "attributes": {"ApproximateReceiveCount": receive_count},
    }


def test_retries_hubspot_429_then_succeeds():
    hubspot = FakeHubspotClient()
    hubspot.fail_with = [HubspotError("rate limited", status_code=429), None]
    consumer = CashflowConsumer(hubspot, sleeper=lambda _delay: None)

    result = handle_sqs_event({"Records": [_record()]}, consumer)

    assert result["batchItemFailures"] == []
    assert hubspot.deals["deal-1"]["cashflow_status"] == "complete"
    assert hubspot.update_calls == 2
    assert len(hubspot.notes) == 1


def test_redelivery_does_not_create_a_second_note():
    hubspot = FakeHubspotClient()
    consumer = CashflowConsumer(hubspot, sleeper=lambda _delay: None)
    event = {"Records": [_record()]}

    handle_sqs_event(event, consumer)
    handle_sqs_event(event, consumer)

    assert len(hubspot.notes) == 1


def test_poison_message_goes_to_dlq():
    hubspot = FakeHubspotClient()
    queue = InMemoryQueue()
    consumer = CashflowConsumer(hubspot, sleeper=lambda _delay: None)
    record = _record(body="not-json")

    result = handle_sqs_event({"Records": [record]}, consumer, queue=queue)

    assert result["batchItemFailures"] == []
    assert len(queue.dead_letter) == 1
    assert hubspot.deals == {}


def test_exhausted_hubspot_failures_go_to_dlq():
    hubspot = FakeHubspotClient()
    hubspot.fail_with = HubspotError("unavailable", status_code=503)
    queue = InMemoryQueue()
    consumer = CashflowConsumer(hubspot, sleeper=lambda _delay: None, max_attempts=1)
    record = _record(receive_count="3")

    result = handle_sqs_event(
        {"Records": [record]}, consumer, queue=queue, max_receive_count=3
    )

    assert result["batchItemFailures"] == []
    assert len(queue.dead_letter) == 1
    assert hubspot.notes == []


def test_partial_batch_failure_keeps_the_failed_record():
    hubspot = FakeHubspotClient()
    queue = InMemoryQueue()
    consumer = CashflowConsumer(hubspot, sleeper=lambda _delay: None, max_attempts=1)

    original_update = hubspot.update_deal

    def update_deal(deal_id, properties):
        if deal_id == "deal-2":
            raise HubspotError("unavailable", status_code=503)
        return original_update(deal_id, properties)

    hubspot.update_deal = update_deal
    event = {
        "Records": [
            _record("msg-1", "deal-1", "an-1"),
            _record("msg-2", "deal-2", "an-2"),
        ]
    }

    result = handle_sqs_event(event, consumer, queue=queue)

    assert result["batchItemFailures"] == [{"itemIdentifier": "msg-2"}]
    assert "deal-1" in hubspot.deals
    assert "deal-2" not in hubspot.deals
    assert len(queue.messages) == 1
