# Part B evaluation — do not share

Starter gaps the candidate is meant to notice:

- Handler swallows exceptions and returns success, so SQS would delete failed messages
- No retry, no backoff, no DLQ
- No idempotency on notes
- Tests only cover the happy path

## Strong session

- Prompt includes at-least-once delivery, retryable vs poison, max receives, DLQ
- Reads the generated code before running it
- Adds a test where HubSpot fails, then succeeds
- Adds a test where a bad payload ends on the DLQ
- Notices if the AI retries 400s, retries forever, or logs tokens
- Talks about not creating a second note on redelivery

## Acceptable if time runs out

They do not finish DLQ wiring, but they:

- Refuse to ack a failed message
- Bound retries
- Write at least one failing-then-passing test
- Can explain the remaining gap

## Weak session

- "Add retries" as the only prompt
- Accepts the first diff
- Leaves the swallow-and-return handler in place
- Tests still only cover the happy path
- Cannot say what happens to a failed message

Reference implementation: `interviewer/part-b-reference/`. Use it to discuss, not to grade line-by-line.
