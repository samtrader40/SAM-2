# Collection Operations Runbook

**Document ID:** OPS-002  
**Status:** Initial operational procedure — production source activation is not authorized by this document alone.

## 1. Scope and safety boundary

The current collector supports only the reviewed RSS/Atom adapters:
- adapter key: rss-v1 or atom-v1
- parser key: rss or atom
- parser version: rss-atom-v1

Collection is HTTPS-only by default, on port 443, with public DNS destinations only. URL credentials, IP literals, localhost/private/reserved destinations, unsafe redirects, HTTPS downgrade, compressed responses, and unsupported content types are rejected. The feed parser has a 10 MiB and 100,000-node ceiling. Configure feed response limits at or below 10 MiB.

No production endpoint is enabled by the implementation baseline. Treat all onboarding steps below as a controlled procedure requiring source-owner and governance approval.

## 2. Prerequisites

- PostgreSQL 16 or a validated compatible major version, with migrations applied.
- Separate migration and runtime database roles. Apply schema changes through `sam2_migration`; run scheduler, worker, healthcheck, and application services through a dedicated LOGIN member of `sam2_runtime`. The runtime role must not own schema objects, have database/schema CREATE, or be a superuser. See [Database Role Separation and Runtime Permission Verification](43_DATABASE_ROLE_SEPARATION_AND_RUNTIME_PERMISSIONS.md).
- SAM_DATABASE_URL supplied through secret storage, never committed to source control.
- Supervised scheduler and worker processes with stable worker IDs.
- Backup and restore procedure verified before production source onboarding.
- A named accountable source owner and documented access/terms review.

Install the package with:

~~~bash
pip install -e .
~~~

Run separate supervised processes and the health snapshot plus durable alert-state command:

~~~bash
sam2-scheduler
sam2-worker
sam2-healthcheck
~~~

Required setting: SAM_DATABASE_URL. Optional settings include SAM_SCHEDULER_POLL_SECONDS, SAM_SCHEDULER_BATCH_SIZE, SAM_SCHEDULER_JITTER_SECONDS, SAM_WORKER_POLL_SECONDS, SAM_WORKER_LEASE_SECONDS, and SAM_WORKER_ID. The worker caps a single fetch timeout below its lease duration and the configured `SAM_WORKER_MAX_FETCH_SECONDS` (default 30 seconds); shutdown interrupts idle waits and prevents new claims, while an interrupted in-flight attempt is recorded as retryable.

## 3. Source onboarding

1. Create a source in proposed/testing state with an accountable owner.
2. Create the endpoint disabled and in proposed/testing state. Use a stable endpoint key and a canonical HTTPS URL. Store DNS names as lowercase ASCII IDNA A-labels (punycode where needed), without a trailing dot. Host-wide scheduling keys normalize case and trailing dots and reject credentials, IP literals, local names, and malformed authorities.
3. Select only rss-v1 or atom-v1, the matching parser key, and parser version rss-atom-v1.
4. Record current governance reviews for terms, robots, privacy, copyright, and access policy. Use approved or not_applicable only when supported by evidence. Endpoint-scoped decisions override source-wide decisions.
5. Record a successful endpoint test against the current config_revision. A later failed test or any material configuration change invalidates earlier success.
6. Activate the endpoint only after the latest test and effective governance gates pass.
7. Activate the parent source only after at least one eligible endpoint is active and governance-cleared.
8. Confirm endpoint host rate limits, response-size cap, timeout, polling interval, and operational hold state before allowing scheduled runs.

Database triggers enforce activation prerequisites. Do not bypass them with direct state changes or disable constraints to force activation.

## 4. Run behavior

The scheduler enqueues due eligible endpoints. The worker claims one run, checks cancellation/policy state, renews its lease, retrieves a bounded response, parses the configured feed format, and persists one immutable observation using the response SHA-256 fingerprint.

- One feed response is one source observation; entry-level canonicalization and item deduplication are later pipeline stages.
- Feed links are recorded as evidence and are never fetched recursively.
- ETag and Last-Modified are sent conditionally. HTTP 304 creates no new observation.
- Repeated identical response bodies do not create duplicate source observations for the same source.
- Only transient_network, timeout, rate_limited, and worker_lease_expired failures are retryable.
- Retries are capped at five attempts, start at 30 seconds, and use exponential backoff up to one hour. Valid Retry-After hints from 429/503 responses are capped at one hour and used as a lower bound.
- Unsafe URL, TLS validation, redirect, content type/encoding, parser, and configuration failures are terminal until an operator corrects the cause.

## 5. Operational checks

Queue age:

~~~sql
SELECT count(*) AS queued_runs,
       max(now() - created_at) AS oldest_queue_age
FROM source_runs
WHERE status = 'queued';
~~~

Expired leases:

~~~sql
SELECT id, endpoint_id, lease_owner, lease_expires_at
FROM source_runs
WHERE status = 'running' AND lease_expires_at < now()
ORDER BY lease_expires_at;
~~~

Endpoints with repeated failures:

~~~sql
SELECT id, source_id, endpoint_key, consecutive_failures,
       last_attempt_at, last_success_at, operational_hold
FROM source_endpoints
WHERE consecutive_failures >= 3
ORDER BY consecutive_failures DESC, last_attempt_at;
~~~

Current scheduling eligibility:

~~~sql
SELECT * FROM source_endpoint_scheduling_eligibility
ORDER BY priority DESC, next_due_at;
~~~

Collection health by endpoint:

~~~sql
SELECT * FROM source_collection_health
ORDER BY failures_24h DESC, last_success_at NULLS FIRST;
~~~

Failure classes in the last 24 hours:

~~~sql
SELECT * FROM source_collection_failure_metrics
ORDER BY failures_24h DESC;
~~~

Queue and lease summary:

~~~sql
SELECT * FROM source_collection_queue_metrics;
~~~

Retry and run-state detail:

~~~sql
SELECT * FROM source_run_operations
ORDER BY scheduled_for DESC NULLS LAST, created_at DESC
LIMIT 100;
~~~

## 6. Pause and incident response

For an unsafe source, suspected SSRF attempt, terms concern, or unexpected request volume:
1. Set endpoint operational_hold=true and/or enabled=false immediately.
2. If the source as a whole is affected, transition it to paused using the approved lifecycle operation.
3. Confirm no new run is claimed; running workers must observe cancellation/policy state before another request and before persistence.
4. Preserve run records, safe error summaries, and audit evidence. Do not delete evidence to hide the incident.
5. Review endpoint URL, DNS answers, redirects, governance records, adapter/parser version, and host budget.
6. Correct configuration, incrementing its revision as required; retest the endpoint and obtain current governance approval before reactivation.
7. Resume from paused through testing. Never jump directly from paused to active.

For parser breakage, keep the endpoint paused or held, retain the failing run, add a regression fixture, and deploy only after CI passes. For repeated transient failures, inspect retry count, Retry-After checkpoint, host budgets, and provider policy before increasing limits.

## 7. Logging, alerting, and evidence

Runtime logs contain timestamps, severity, component, run IDs, adapter identifiers, counters, and fixed safe failure summaries. They must not contain full URLs, query strings, credentials, response bodies, or raw external payloads.

`sam2-healthcheck` emits a safe JSON snapshot and synchronizes durable alert state in `operational_alerts`; lifecycle transitions are appended to immutable `operational_alert_events`. Migration 0026 rejects direct alert-state mutation outside `sync_operational_alerts`, arbitrary payload keys, URLs, credentials, and non-counter payload data. Exit code 0 means healthy, 1 means degraded, and 2 means the health query/configuration or alert-state synchronization is unavailable. This is durable alert evaluation/state, not external notification delivery; an approved delivery adapter and destination are still required before production activation. Configure SAM_HEALTH_MAX_QUEUE_AGE_SECONDS and SAM_HEALTH_FAILURE_THRESHOLD to staging-validated thresholds. Recommended initial alerts:
- any expired worker lease;
- oldest queued run exceeding twice its configured poll interval;
- endpoint consecutive_failures >= 3;
- any unsafe_url, unsafe_destination, unsafe_redirect, or tls_validation failure;
- governance review expired or endpoint operational_hold raised;
- no successful run for an active endpoint across two expected polling intervals.

Inspect active alert state with `SELECT alert_key,severity,status,first_seen_at,last_seen_at,occurrence_count FROM operational_alerts WHERE status='active' ORDER BY severity,last_seen_at DESC;` and lifecycle history with `SELECT alert_key,event_type,severity,created_at FROM operational_alert_events ORDER BY created_at DESC LIMIT 100;`. These thresholds must be validated in staging. Durable alert state is implemented; external alert delivery is not yet wired.

## 8. Release and recovery

Apply forward-only migrations after backup and CI validation. Do not edit released migration files. Confirm Python 3.11/3.12 runtime tests, PostgreSQL 16 migrations, SQL smoke tests, and collection integration tests. Keep production endpoints disabled until source-specific access approval, operational ownership, monitoring, and restore readiness are confirmed.

## 9. Process stop and restart

Send SIGTERM through the service manager; do not use SIGKILL for routine maintenance. The scheduler completes its current database cycle and stops before another cycle. The worker stops claiming new work; if retrieval is interrupted, it records a retryable transient failure so the normal retry manager can create a new attempt. A committed observation is finalized before exit. Confirm the service exits within its configured TimeoutStopSec, then inspect active/expired leases and retry history before restart. The systemd templates and timeout relationship are documented in [Process Lifecycle and Graceful Shutdown](44_PROCESS_LIFECYCLE_AND_GRACEFUL_SHUTDOWN.md). No template is installed or started by CI.


## 10. Backup and recovery

Use `sam2-backup --prune` with `SAM_BACKUP_DATABASE_URL` set to a dedicated member of `sam2_backup`. Verify existing archives with `sam2-backup --verify-only <archive>`. The command writes a custom-format dump and SHA-256 manifest, verifies the archive, and prunes only complete archive/manifest pairs outside the configured age and newest-count retention. The daily systemd service/timer is not enabled automatically. Restore with `pg_restore` into a separate isolated database and compare core records; never test restore against the source database. Follow [Backup Operations and Recovery Evidence](45_BACKUP_OPERATIONS_AND_RECOVERY_EVIDENCE.md). Production encryption, off-host storage, approved retention, RPO/RTO, and operator-led restore drill remain mandatory before production source activation.
