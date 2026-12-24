# Part A answer key — do not share

The PR is about 100 lines of Chalice + HubSpot sync. Tests pass. Five issues were planted.

## 1. No idempotency on redelivered messages

SQS is at-least-once. `process_record` always calls `create_deal_note`. A redelivery writes a second note on the same deal. There is no check on `messageId`, analysis id, or an existing HubSpot write.

Deal property updates are mostly overwrite-safe. The note is not.

**Junior-ready feedback:** "SQS can deliver this message twice. `create_deal_note` will add a second HubSpot note. Store a processed key (`messageId` or `deal_id` + `analysis_id`) and skip the note if that analysis was already synced."

## 2. Retries that can hit HubSpot rate limits with no backoff

`_update_deal_with_retry` loops 5 times immediately on any exception, including HTTP 429. There is no sleep, jitter, or `Retry-After`. A batch of 10 records can multiply that. The handler also retries errors that will never succeed (401, 404).

**Junior-ready feedback:** "Retry only transient errors (429, 5xx, timeout). Sleep with backoff and honor `Retry-After`. Do not retry 4xx validation or auth failures five times in a tight loop."

## 3. A secret logged in plain text

`HubspotClient.update_deal` logs `headers`, which includes `Authorization: Bearer <HUBSPOT_ACCESS_TOKEN>`. `.chalice/config.json` also puts a token in source. `app.debug = True` makes Chalice noisier.

**Junior-ready feedback:** "This log line writes the HubSpot bearer token to CloudWatch. Log deal id and status only. If this ran anywhere real, rotate the token."

## 4. No handling of a partial batch failure

`batch_size=10`. `process_record` catches every exception and returns. The Lambda then succeeds, so SQS deletes **all** messages in the batch, including the ones that failed. Those HubSpot updates are lost. There is no `batchItemFailures` / partial batch response.

The opposite bug is also worth credit: if they raise, Chalice/Lambda retries the whole batch, and already-synced records hit issue 1.

**Junior-ready feedback:** "Catching the error and returning acks the whole batch. Failed records disappear. Either fail the invoke so SQS retries, or return partial batch failures for the records that did not sync. Pair that with idempotency."

## 5. Tests that pass but don't check the behavior that matters

- `test_process_record_updates_hubspot` only checks that HubSpot methods were called, not the properties written.
- `test_process_record_does_not_raise_when_hubspot_fails` **locks in** the silent-failure bug.
- `test_retry_calls_hubspot_more_than_once_on_failure` treats any second call as success and never checks backoff, 429, or duplicate notes.

No test covers redelivery, batch partial failure, or log redaction.

**Junior-ready feedback:** "These tests pass if HubSpot is never updated correctly, and one test requires the handler to swallow errors. Add tests for redelivery, 429 backoff, and a failed record in a batch of two."

## Extra credit (not required)

- `deal_id` from the SQS body is used as the HubSpot id with no validation. Fine to mention; apply-api uses HubSpot `deal.id`, never `application_number`.
- No DLQ / max receive count in this PR.
- `hs_timestamp: '0'` is sloppy but not the point of the session.

## How to score Part A

Strong: finds 1, 4, and 5 unprompted, plus at least one of 2 or 3.

Solid: finds 3 quickly and 1 or 4 after walking through a failure.

Weak: style comments only, or "tests pass so it looks fine."
