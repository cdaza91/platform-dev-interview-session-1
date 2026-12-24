# Fallback environment

Use this if the candidate's laptop, AI tool, or network fails.

## Interviewer laptop

Keep this repo cloned, with Part B already installed:

```bash
cd part-b
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

Share your screen only long enough to confirm tests pass, then give them control of the editor if your interview tool allows it. If they cannot type, they can dictate the change and you type.

## If their AI tool fails

Offer one backup, in this order:

1. Cursor chat in this repo, already signed in on the fallback machine
2. A browser AI tool the candidate already knows
3. No AI: they design retry + DLQ on a whiteboard or in comments, then implement the smallest version with you watching

The session still scores judgment. A candidate who notices the tool produced an infinite retry loop is doing the job even if the tool is flaky.

## If pytest is not installed

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install pytest
python -m pytest tests -v
```

No AWS account, Docker, or HubSpot token is required.
