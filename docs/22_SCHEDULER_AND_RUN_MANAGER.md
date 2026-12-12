# Scheduler and Run Manager

**Document ID:** OPS-001  
**Status:** Implementation baseline  
**Version:** 1.0  
**Scope:** Database-backed scheduling, atomic worker claims, host/endpoint budgets, manual execution, leases, cancellation, retries, recovery, and operational visibility.

## 1. Architecture

SAM-2 uses a PostgreSQL-backed queue and a stateless scheduler/worker process within the existing modular-monolith deployment. PostgreSQL is the durable coordination point. No Redis, RabbitMQ, Kafka, cloud queue, paid scheduler, or microservice is introduced.

The database migration provides the transactional primitives and contracts. A later application-runtime slice will implement polling loops, adapter registry integration, DNS/IP/redirect validation, HTTP execution, parser dispatch, and graceful process shutdown. This migration intentionally does not perform network access.

## 2. Scheduler responsibilities

The scheduler calls `enqueue_due_source_runs(batch_size, jitter_seconds)` periodically. The function:
- selects only due rows from the eligibility view;
- locks endpoint rows with `FOR UPDATE SKIP LOCKED`;
- snapshots the endpoint configuration and revision into the run;
- creates one idempotent logical schedule slot;
- advances the next due time only when a run was inserted;
- schedules one catch-up run after downtime, not a backlog of missed intervals.

The initial recommended polling cadence is 15–30 seconds with batches capped at 50. These are runtime defaults, not schema guarantees. A scheduler may run in multiple replicas because row locks and unique idempotency keys coordinate claims.

## 3. Worker claim and host fairness

Workers call `claim_source_run(worker_id, lease_seconds)`. The function:
- atomically locks one queued run;
- rechecks source/endpoint lifecycle, enablement, operational hold, current governance, and current endpoint test evidence;
- locks a per-host runtime row to serialize shared-host budget decisions;
- enforces host concurrency and minimum inter-request spacing;
- enforces endpoint-level request spacing and one active run per endpoint;
- grants a bounded lease and records the actual start timestamp.

Host defaults are deliberately conservative: one concurrent run and at least one second between requests. Operators may raise host capacity only after establishing the publisher's permitted rate and the application's capacity. The application must additionally apply the endpoint's configured requests-per-minute limit and any stricter publisher/API policy. The database budget is a coordination floor, not permission to exceed terms or provider limits.

## 4. Worker lifecycle

A worker must:
1. claim a run and retain its worker ID;
2. load only the snapshotted configuration;
3. validate URL scheme, DNS answers, resolved IP ranges, and every redirect immediately before network access;
4. verify adapter/parser support and secret reference availability without exposing secrets;
5. check `source_run_cancellation_requested` immediately before fetch and at safe checkpoints;
6. renew its lease before expiry;
7. perform bounded fetch/parse work outside database transactions;
8. persist observations idempotently;
9. call `finish_source_run` with counters, checkpoint, outcome, and a sanitized error summary.

A worker must not fetch if its lease cannot be renewed, cancellation is requested, the source/endpoint is no longer eligible, or URL safety validation fails. Do not follow arbitrary links extracted from content.

## 5. Completion, retry, and recovery

Terminal outcomes are succeeded, partial, failed, and cancelled. Completion is accepted only from the current lease owner while the lease remains valid.

Retries create a new run row under the same logical job key with a monotonically increasing attempt number and a parent-run reference. Only transient_network, timeout, rate_limited, and worker_lease_expired are retryable. The default cap is five attempts; the default delay starts at 30 seconds and doubles to a one-hour ceiling. A validated Retry-After hint from HTTP 429/503 responses is stored in the failed run checkpoint and acts as a lower bound on the next delay, capped by the retry policy. Forbidden, blocked, policy, unsafe URL, parser-contract, and permanent failures are not retried automatically.

Expired worker leases become failed attempts with failure_class=worker_lease_expired. Recovery never silently restarts an unknown in-flight request; an operator or retry policy creates a new auditable attempt. Idempotent observation fingerprints protect against duplicate capture if the remote server processed a request before worker failure.

## 6. Manual runs and cancellation

Manual runs require a unique request key, actor, and reason. They bypass cadence only. They do not bypass lifecycle, governance, successful test evidence, host/endpoint budgets, URL validation, or adapter support.

Queued runs can be cancelled immediately. Running runs receive a cancellation request; workers observe it before network access and at safe checkpoints, then finish as cancelled. Policy or security holds must stop the next network request even if a worker lease remains active.

## 7. Operational visibility

The `source_run_operations` view exposes queued, waiting, active, expired-lease, and terminal states with timing, worker, retry, host, and count metadata. Combine it with `source_endpoint_scheduling_eligibility` and endpoint last-success/failure counters to build operational dashboards and alerts later.

Do not treat run status as source authority or data quality. Do not combine the four independent assessment dimensions into one score.

## 8. Security and limitations

The database host key is a normalized URL hostname used only for rate coordination. It is not a security validation. Runtime code must prevent SSRF, DNS rebinding, private/loopback/link-local/metadata-service access, unsafe redirects, and non-HTTP(S) schemes. Re-resolve and validate every redirect target. Never bypass authentication, paywalls, CAPTCHAs, access controls, or rate restrictions. Store only opaque secret references.

This phase establishes database-level scheduling and worker coordination. It does not claim that a live scheduler, worker binary, adapter, or network collector has been deployed. The next phase must implement and test the application runtime against these SQL contracts before any source is activated for real collection.


## 9. Runtime implementation status

The initial runtime package is implemented in `src/sam_runtime/` with two executable entry points: `sam2-scheduler` and `sam2-worker`. The scheduler runs lease recovery, idempotent retry processing, and due-run enqueueing in that order. The worker atomically claims runs, checks cancellation/policy holds before dispatch, and fails closed when no explicitly approved adapter is registered. No source HTTP requests are made by this runtime release.

Runtime configuration is environment-based and validates PostgreSQL DSN, poll intervals, batch size, jitter, lease duration, and worker identity. Python unit tests run on Python 3.11 and 3.12. Database integration contracts remain covered by PostgreSQL 16 migrations and smoke tests. Runtime deployment is not yet configured and no production process is running.

The next implementation gate is the adapter security boundary: strict URL/DNS/IP and redirect validation, bounded HTTP transport, approved adapter/parser registry, lease heartbeat during long work, and idempotent observation persistence. Do not activate adapters or enable live collection until that gate and its integration tests pass.
