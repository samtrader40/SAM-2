# Operational Readiness and Controlled Source Onboarding

**Document ID:** OPS-003  
**Status:** Implementation in progress. Production source activation remains disabled.

## 1. Objective

Move the fixture-validated collector toward a controlled staging and production posture without weakening the security gates established in the Secure Collection Runtime & Adapters phase.

## 2. Current baseline

- Secure RSS/Atom collection runtime is accepted for fixture-only operation.
- PostgreSQL exposes endpoint health, failure-class, and queue/lease metric views.
- sam2-healthcheck emits a safe JSON health snapshot, synchronizes durable operational alert state, records lifecycle transitions, and returns a process exit code. External notification delivery remains unconfigured.
- Collection Operations Runbook documents source onboarding, pause/incident response, SQL checks, and release controls.
- No production source endpoint is enabled.

## 3. Work packages

### 3.1 Monitoring integration

1. Implemented: `sam2-healthcheck` evaluates fixed health reasons and synchronizes current alert state into `operational_alerts`; opened, reopened, severity-changed, and resolved transitions are retained in append-only `operational_alert_events`.
2. Validate thresholds and alert transitions in staging using normal, queued, expired-lease, repeated-failure, security-failure, and recovery fixtures.
3. Select and connect an external monitoring/alert destination only after its credentials, ownership, access scope, security model, and cost are reviewed. No provider or destination is assumed or enabled.
4. Add external delivery receipts, acknowledgement, escalation, and incident ownership after the destination is approved. Durable database state is not external alert delivery.
5. Keep health/readiness distinct from individual source health; one failed source must not make the entire scheduler unavailable.

### 3.2 Deployment readiness

1. Separate migration and runtime database roles.
2. Configure process supervision, restart policy, resource limits, stable worker IDs, and graceful shutdown.
3. Verify PostgreSQL backup, restore, retention, and recovery objectives. CI performs a custom-format `pg_dump`/`pg_restore` roundtrip and compares core collection-table row counts; this is a regression check, not a substitute for deployment backup retention or a production restore drill.
4. Run the complete migration, unit, SQL smoke, and local HTTPS worker integration suites before each release.

### 3.3 Source onboarding

1. Initial research baseline is documented in [Official Source Candidate Inventory](27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md). It identifies official/primary global and MENA candidates, distinguishes feed-ready candidates from HTML discovery pages, and records unresolved endpoint/terms checks. None are registered or enabled.
2. Refine and verify the candidate inventory across the approved global and MENA scope.
3. For each candidate, document owner, domain, terms, robots policy, privacy, copyright, access method, endpoint format, expected cadence, and rate limits.
4. Keep candidate records proposed/testing and disabled by default.
5. Run endpoint tests against the exact current configuration revision.
6. Require current governance approval and an accountable reviewer before activation.
7. Start with one low-risk staging endpoint. Inspect logs, queue metrics, observation provenance, parser output, and retry behavior before considering another source.
8. Do not enable production collection until the user has reviewed the candidate source list and the operational owner has approved each source.

## 4. Explicit non-goals for this phase

- Do not activate a production endpoint automatically.
- Do not collect arbitrary websites, crawl discovered links, or add unreviewed adapters.
- Do not add paid APIs, external monitoring subscriptions, or alert destinations without documented approval.
- Do not enable Telegram publication or downstream classification/AI pipelines as a side effect of source onboarding.

## 5. Acceptance gates

- Health snapshot unit tests pass on Python 3.11 and 3.12.
- Health snapshot integration reads real PostgreSQL metric views without exposing URLs, credentials, or payloads.
- Durable alert lifecycle and recovery transitions are tested; an approved external alert destination is configured and tested, or production activation remains blocked.
- Backup restore is demonstrated, not merely configured.
- Source inventory and governance evidence are reviewed; each staging endpoint passes the current endpoint test and lifecycle gates.
- A staging pilot completes without unsafe URL, TLS, redirect, parser, lease, or idempotency regressions.
- Production sources remain disabled until explicit source-by-source approval.