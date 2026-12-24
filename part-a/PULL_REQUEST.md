# Sync cashflow analysis results to HubSpot

A developer opened this PR with an AI assistant.

## Summary

- Add a Chalice SQS consumer for `CASHFLOW_ANALYSIS_NOTIFICATIONS`
- Update the HubSpot deal with cashflow status and annual sales
- Retry HubSpot if the update fails
- Add unit tests

## Test plan

- [x] `python -m pytest part-a/tests -v`
- [ ] Staging smoke test after merge

Please review this as a production change.
