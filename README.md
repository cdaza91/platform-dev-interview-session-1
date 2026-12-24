# Platform developer interview — Session 1

Hands-on technical session for Platform Developers. Goal: confirm the candidate can ship safe Python faster with AI and hold the team to that bar.

The session tests judgment over AI-assisted code. It has no LeetCode-style puzzles.

| Part | Time | What you are watching |
| --- | --- | --- |
| A — Review AI-written code | 15 min | Can they find production-safety issues in a short Chalice SQS → HubSpot PR? |
| B — AI-assisted build | 20 min | How they prompt, check, catch mistakes, and test retry + dead-letter handling |
| C — Team norms | 5 min | Concrete AI guardrails for a team of six under SOC 2 |

## What good looks like

- Spots the idempotency and failure-handling problems unprompted
- Does not trust AI output it has not checked or tested
- Gives feedback a junior engineer could act on
- Has a concrete view on AI guardrails rather than "ban it" or "anything goes"

## Repo layout

| Path | Who sees it | Purpose |
| --- | --- | --- |
| `interviewer/` | You only | Timing, answer keys, scoring, day-before email |
| `part-a/` | Candidate during the session | The ~100 line PR to review |
| `part-b/` | Candidate the day before | Starter SQS consumer + setup notes |
| `part-c/` | You only | Discussion prompts (keep off the candidate screen) |

Do **not** send `interviewer/` or `part-c/` to the candidate.

## Before the interview

1. Read `interviewer/session-guide.md`.
2. Send `interviewer/day-before-email.md` and access to `part-b/` the day before.
3. Run Part B setup yourself once, including the fallback path in `part-b/FALLBACK.md`.
4. Keep `part-a/` ready to screenshare. Do not open the answer key on a shared display.

## Local checks

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r part-a/requirements.txt -r part-b/requirements.txt
./scripts/run_tests.sh
```

Run Part A and Part B tests separately. Both trees use a `chalicelib` package.

Part A tests are supposed to pass. That is one of the planted issues.
