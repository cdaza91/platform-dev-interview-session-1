# Part C — team norms (5 min)

Ask:

> How would you set AI coding norms for a team of six?

Then, if they stay abstract, follow with:

1. What still needs a human reviewer, even if the author used AI?
2. What must have tests before merge?
3. What data must never go into a prompt, given SOC 2?

## Listen for

**Human review**

- Auth, payments, PII, queue ack/retry/DLQ, infra, and anything that writes to HubSpot or a system of record
- The reviewer is accountable for the change, including AI-written lines
- Juniors can use AI; they still need review on production paths

**Tests**

- Behavior tests for retries, idempotency, and failure handling
- Passing tests that only assert "no exception" are not enough
- CI must run without live HubSpot / SQS / customer data

**Never in a prompt**

- Access tokens, API keys, `.env` files, HubSpot private app tokens
- Customer PII, bank account numbers, SSNs, full application payloads
- Production logs or SQS bodies that contain the above
- SOC 2 evidence that includes customer data

**Weak answers**

- Ban AI
- Anything goes if tests pass
- "Don't paste secrets" with no review or test bar
- Trust the vendor because the tool is "enterprise"

A strong answer is a short working policy a team of six could follow next week.
