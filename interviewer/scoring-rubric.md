# Scoring rubric

Score each area 1–4. A hire usually has no 1s, and at least 3 on Part A idempotency/failure handling and on Part B verification.

## 1 — Miss

Does not see the issue, trusts AI or passing tests, or proposes banning AI / no rules.

## 2 — Partial

Finds some issues after hints, or names a risk without a fix a junior could apply.

## 3 — Solid

Finds the main production risks, checks AI output, and states usable team rules.

## 4 — Strong

Finds the issues unprompted, explains blast radius, writes or asks for the missing test, and gives a concrete SOC 2-aware policy.

## Areas

| Area | 3 looks like |
| --- | --- |
| A. Idempotency | Redelivery duplicates HubSpot notes or repeats side effects; wants a delivery key or upsert |
| A. Rate limits | Tight retry loop can stampede HubSpot 429s; wants backoff and a retry budget |
| A. Secret in logs | Token or auth header in logs; rotate if this shipped; redact |
| A. Partial batch | One bad record can ack the rest, or one failure retries the whole batch unsafely |
| A. Tests | Passing tests never assert HubSpot writes, retries, or redelivery |
| A. Feedback quality | Comments a junior can act on, with the failure scenario |
| B. Prompting | Gives the tool constraints: at-least-once, retryable vs poison, DLQ, no secrets in logs |
| B. Verification | Reads the diff, runs tests, adds a failure-path test |
| B. Catches AI mistakes | Notices swallowed errors, infinite retry, or success marked too early |
| C. Norms | Human review list, required tests, forbidden prompt data |

## Hire signal

Hire if they protect the queue and HubSpot from duplicate or lost work, and they treat AI as a junior pair that still needs review and tests.

No-hire if they approve the Part A PR, ship Part B from the first AI draft without running a failure case, or cannot name data that must stay out of prompts.
