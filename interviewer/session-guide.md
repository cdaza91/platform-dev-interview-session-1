# Session guide — 40 minutes

Role: Platform Developer. You are hiring for judgment with AI-assisted Python on a Chalice / SQS / HubSpot stack, close to apply-api cashflow work.

Do not tell the candidate which issues were planted. Do not hint at idempotency or partial batch failure unless the 15 minutes are almost gone and they have not looked at failure paths at all. One nudge is allowed: "Walk me through what happens if this message is delivered twice."

## Timeline

1. **0:00–2:00** — Frame the session. They will review a PR, then build with any AI tool, then talk team norms. Screen share for Part B.
2. **2:00–17:00** — Part A. Share `part-a/`. Give them 2 minutes to read, then ask them to review out loud as if this were a teammate's PR.
3. **17:00–37:00** — Part B. They already cloned `part-b/`. Task is in `part-b/README.md`. Watch prompting, verification, and tests.
4. **37:00–40:00** — Part C. Use `part-c/prompts.md`. Stop on time.

## Part A — how to run it

Share the PR description in `part-a/PULL_REQUEST.md` and the code. Tell them:

> A developer wrote this with an AI assistant. It is a Chalice Lambda that consumes an SQS message and updates a HubSpot record. Please review it as you would a teammate's PR. Tests currently pass.

If they only comment on style, ask: "Would you approve this for production?"

Capture:

- Did they find idempotency without a hint?
- Did they find partial batch failure?
- Did they notice the secret in logs?
- Did they distrust the passing tests?
- Was the feedback specific enough for a junior to fix?

Answer key: `interviewer/part-a-answer-key.md`.

## Part B — how to run it

They should have the starter running before the call. If setup is broken, switch to the fallback in `part-b/FALLBACK.md` immediately. Do not spend the 20 minutes on pip.

Task you read aloud:

> Add retry and dead-letter handling to this SQS consumer. Use any AI tool you like. Talk through what you are doing.

Watch, and write down:

- The first prompt (vague "add retries" vs constraints: idempotency, 429, poison messages, DLQ)
- Whether they read the generated diff or accept it
- Whether they run tests, and whether they add a test for the failure path
- Whether they catch AI mistakes: swallowing errors, infinite retry, retrying 4xx, logging secrets, marking success before the HubSpot call
- Whether they ask about at-least-once delivery

A strong candidate does not need a perfect DLQ implementation. They need a design they can explain, a test that would fail if retry/DLQ were missing, and skepticism toward untested AI code.

Evaluation notes: `interviewer/part-b-evaluation.md`.
Reference solution (do not share): `interviewer/part-b-reference/`.

## Part C — how to run it

Ask the three questions in `part-c/prompts.md`. Listen for SOC 2 data handling, required human review, and required tests. Score with `interviewer/scoring-rubric.md`.

## After the session

Fill `interviewer/scorecard.md` the same day. Hire / no-hire should rest on judgment, not on whether they finished every line of Part B.
