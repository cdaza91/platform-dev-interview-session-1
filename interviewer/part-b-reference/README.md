# Reference solution — interviewer only

This is one acceptable Part B solution. Candidates may structure it differently.

Behavior:

- Retry HubSpot 429 / 5xx with backoff, up to 3 attempts in-process
- Do not retry malformed payloads
- After `max_receive_count` (default 3), move the message to the DLQ
- Skip note creation when `deal_id:analysis_id` was already synced
- Failed records are requeued or dead-lettered; they are not acked as success

Run from repo root:

```bash
python -m pytest interviewer/part-b-reference/tests -v
```

Keep this directory off the candidate screen share.
