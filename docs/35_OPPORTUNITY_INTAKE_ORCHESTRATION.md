# Opportunity Intake Orchestration

## Purpose
This stage adds a separate PostgreSQL-backed processor for candidate metadata already stored in captured source observations. It is deliberately downstream of collection: collection success does not depend on candidate normalization or persistence.

## Processing flow
1. Discover observations whose JSON payload contains `opportunity_candidates` or the legacy singular `opportunity_candidate` key.
2. Insert one durable queue job per observation. A unique observation constraint makes discovery idempotent.
3. Claim jobs in bounded batches with `FOR UPDATE SKIP LOCKED` and a time-limited lease.
4. Delegate to the existing deterministic intake service. Candidate provenance remains discovery-only; verification and human review remain mandatory.
5. Mark completed, partial, skipped, retry, or failed. Exceptions are recorded only by safe class name, never by copying untrusted exception text.
6. Expired processing leases are recovered. Retries use bounded exponential backoff and stop after five attempts.

## Safety boundaries
- Reads only existing PostgreSQL observations; no HTTP, feed fetch, or source activation.
- Does not mark an opportunity verified, deliverable, or approved for publication.
- Does not send Telegram messages or activate Telegram publishing.
- No schedule is enabled by this migration. The command is an explicit operational entry point.
- Batch size is bounded to 1–250.
- PostgreSQL row locks prevent concurrent workers from claiming the same job.

## Run
`sam2-opportunity-intake --batch-size 25`

The command requires the existing runtime environment and database URL. It processes only observations already captured by the system.

## Operational semantics
- `completed`: all candidate handling returned without a candidate rejection.
- `partial`: one or more candidates were rejected or the observation produced a non-terminal review result.
- `skipped`: no explicit candidate was eligible for intake.
- `retry`: a processing exception occurred and attempts remain.
- `failed`: maximum attempts reached or a processing lease expired after the final attempt.

The queue is an orchestration ledger, not an approval or publication queue.
