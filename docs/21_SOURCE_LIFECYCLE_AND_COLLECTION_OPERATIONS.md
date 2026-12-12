# Source Lifecycle and Collection Operations

**Document ID:** SRC-002  
**Status:** Approved design baseline — implementation follows as migration 0010  
**Version:** 1.0  
**Scope:** Source/endpoint lifecycle, governance eligibility, endpoint testing, scheduling, run execution, retries, concurrency, and operational recovery.

## 1. Design objectives

This specification turns the source registry into an operable control plane without implementing source adapters or network collection yet. It must provide safe activation, independent endpoint control, auditable policy decisions, predictable scheduling, bounded execution, idempotent run creation, and recovery after worker interruption.

The initial implementation remains a modular monolith using PostgreSQL as the source of truth. Do not add a message broker, distributed scheduler, microservices, paid API, or browser automation platform at this stage.

## 2. Lifecycle model

Sources and endpoints each use: `proposed`, `testing`, `active`, `degraded`, `paused`, `retired`. Their states are independent.

### 2.1 Allowed transitions

| Current | Allowed next states |
|---|---|
| proposed | testing, paused, retired |
| testing | active, degraded, paused, retired |
| active | degraded, paused, retired |
| degraded | testing, active, paused, retired |
| paused | testing, retired |
| retired | none |

No direct transition from proposed, paused, or retired to active is allowed. Resume from paused must pass through testing. Retired is terminal; create a new source/endpoint identity if a genuinely new monitored origin is required.

The database rejects invalid transitions. A service action that changes lifecycle must write the corresponding audit event in the same transaction, including actor, reason, object, and before/after state. Bulk state changes must be explicit and auditable.

### 2.2 Source versus endpoint state

A source represents the publisher-level relationship and governance. An endpoint represents one retrieval route. A failed endpoint must not automatically pause healthy sibling endpoints. Endpoint failures first affect that endpoint's health/state. Source-level degraded/paused state is reserved for publisher-wide issues, policy concerns, ownership changes, or an operator decision.

A source must be active for normal scheduled collection. A source in proposed, testing, degraded, paused, or retired state is not eligible for normal collection. An endpoint must independently be active and enabled. A paused or retired endpoint never receives scheduled work.

Disabling an endpoint is an immediate operational stop, even if a worker has already queued work: workers must re-check eligibility immediately before network access. A run already fetching may finish only if cancellation is not required by a policy/security hold; otherwise it must be cancelled safely.

## 3. Governance scope and effective decisions

Governance reviews are append-only and may be source-wide or endpoint-specific. A source-wide review applies as the default for its endpoints. An endpoint-specific review overrides the source-wide result for that review type on that endpoint. The latest review in the applicable scope is authoritative.

Review types: `terms`, `robots`, `privacy`, `copyright`, `access_policy`. Outcomes: `approved`, `not_applicable`, `restricted`, `rejected`, `unknown`.

For an endpoint to be eligible, every required review type must resolve to either approved or explicitly not_applicable after applying endpoint override/source inheritance. Missing, unknown, restricted, or rejected effective decisions block collection. A policy change or newly restricted review blocks future runs immediately; it does not erase completed runs or observations. The source must also have all source-level review types resolved before source activation.

A review records the evidence reference, reviewer/actor, timestamp, notes, and next review date. Expired reviews are not silently treated as current: if next_review_at is in the past, eligibility is blocked pending a new review. Corrections are new review records, never updates/deletes.

## 4. Endpoint test and configuration revision

An endpoint cannot become active based on a manually supplied timestamp. Each representative test is an append-only row in `source_endpoint_tests`, with:
- endpoint and source identity;
- configuration revision tested;
- outcome (success/failure);
- test timestamp and tester/actor;
- HTTP status/content type where relevant;
- adapter/parser versions;
- safe error summary and optional permitted evidence reference.

Every material endpoint configuration change increments `config_revision`: URL, type, access method, adapter/parser, cadence, limits, adapter options, secret reference, or relevant policy configuration. Activation requires the latest successful representative test to match the current config_revision. A later configuration change invalidates the old test for activation purposes. Test rows are immutable.

A successful test proves only that the configured retrieval path worked under the tested conditions; it does not certify factual accuracy, permanent availability, or future permission. Network URL/redirect safety is still validated at execution time.

## 5. Scheduler eligibility

An endpoint is eligible for normal scheduled collection only when all conditions hold:
1. Parent source is active.
2. Endpoint lifecycle is active and enabled.
3. Effective governance reviews are current and cleared.
4. Latest representative test succeeded against current config_revision.
5. Endpoint is due (`next_due_at <= now()`) and not under a policy/operational hold.
6. Adapter/parser is registered and supported by the deployed application.
7. Host-wide and endpoint-level rate/concurrency budgets permit execution.

The database exposes a read-only eligibility view for operational inspection. The scheduler must still re-check eligibility in the transaction that claims work and immediately before network access; a view alone is not a locking mechanism.

## 6. Scheduling and fairness

Scheduling is endpoint-based. Each endpoint stores its next due time and last attempt/success metadata. The scheduler selects due endpoints in a stable order using due time, priority, and a fairness tie-breaker. It claims a bounded batch in a short transaction using row-level locking with `FOR UPDATE SKIP LOCKED`, creates queued runs, and advances schedule state atomically.

The initial scheduler is a single logical service and may run in more than one process because PostgreSQL row locks provide claim coordination. Do not hold database transactions open during network requests. Enforce both endpoint-level request limits and host-wide rate/concurrency limits across endpoints sharing a host.

Cadence is a minimum interval, not a promise of exact execution time. Add bounded deterministic jitter to avoid synchronized bursts. A missed schedule creates one catch-up run, not one run per missed interval. Manual runs must also be idempotent and respect all governance, rate, and safety gates.

## 7. Run state, idempotency, and worker leases

A run is one bounded execution against one endpoint. Its lifecycle is:
- queued → running or cancelled;
- running → succeeded, partial, failed, or cancelled;
- terminal states cannot transition back to running.

Each scheduled run has a stable idempotency key derived from endpoint identity and schedule slot. A uniqueness constraint prevents duplicate queued/running runs for the same slot. A deliberate manual re-run uses a distinct explicit request key and records its actor/reason.

Workers claim queued runs atomically, set a lease owner and expiry, and record the actual start time. Network I/O occurs outside database transactions. Workers periodically renew leases while active. If a worker disappears and the lease expires, a recovery process may re-queue or mark the run failed according to its state and bounded attempt policy. Recovery must never create a second active run for the same idempotency key.

A run stores a snapshot of effective endpoint configuration, endpoint config_revision, adapter/parser versions, and applicable limits. Historical run context is never rewritten by later endpoint edits.

## 8. Retry and failure policy

Classify outcomes distinctly: success, partial, transient network failure, timeout, rate-limited, forbidden/blocked, policy hold, unsafe redirect/URL, malformed content, unsupported format, parser/schema change, content-empty, and permanent failure.

Retry only transient classes. Respect Retry-After, use exponential backoff with a cap and jitter, and cap attempts. Do not retry forbidden, blocked, policy-held, or unsafe-target outcomes automatically. Repeated parser/schema failures move the endpoint to degraded and require review or adapter repair. A content-empty response is not automatically a transport failure; retain the result and adjust cadence only under an explicit rule.

One endpoint failure must not stop other endpoints or sources. Persist safe summaries and structured failure classes, never credentials, authorization headers, or unnecessary response bodies.

## 9. Run persistence and observation guarantees

Create the source run before collection. Captured observations reference the same source and run, and where applicable the same endpoint via the run. Store retrieval time, response metadata, content fingerprint, parser version, and permitted evidence reference. Do not mutate captured evidence; reprocessing creates versioned processing results or new derived records.

A worker retry must not duplicate observations or canonical items. Use stable content fingerprints and idempotent upsert/insert-on-conflict handling at the observation boundary. Deduplication across distinct endpoints remains an item-matching concern and must not erase source provenance.

## 10. Pause, retire, and emergency stop

Pausing a source prevents all new scheduled runs for its endpoints. Pausing an endpoint stops only that endpoint. Retiring either prevents new runs permanently while preserving history. A policy/security hold blocks eligibility regardless of enabled flags or previously successful tests.

Emergency stop must be possible at source and endpoint scope and take effect before the next network request. Do not delete queued/run/evidence history. If a run is in progress, cancel it at a safe checkpoint and retain its terminal outcome.

## 11. Observability and health

Health is derived from recent runs, freshness expectations, failure streaks, parser compatibility, and governance status. Authority tier is not a health score. Track at minimum: last attempt, last success, next due, consecutive failures, run duration, captured/failed counts, failure class, and stale-endpoint age.

Health thresholds and degraded-state automation are application policy configuration, not scattered SQL constants. State changes caused by automation must include an audit event and a machine actor identity. Alerting is a later integration; the initial system must at least expose queryable operational status.

## 12. Security and operational boundaries

All URLs and redirects are validated immediately before fetch. Reject loopback, private, link-local, metadata-service, non-HTTP(S), and disallowed destinations; protect against DNS rebinding. Revalidate every redirect. Do not follow untrusted extracted links automatically. Never bypass authentication, paywalls, CAPTCHAs, access controls, or rate restrictions.

Use least-privilege roles. Registry administration, scheduler, and worker permissions are separated. Worker roles may read eligible endpoints and create runs/observations but cannot change source authority, governance decisions, or lifecycle approvals. Secrets stay in a secret manager; only opaque references are stored.

## 13. Implementation sequence and acceptance gates

The next database slice adds governance scope, immutable endpoint test history, config revisions, due scheduling metadata, run idempotency/leases, lifecycle transition guards, an eligibility view, and focused SQL regression tests. It does not implement HTTP clients, parsers, a scheduler loop, or source onboarding.

After migration and smoke tests pass, the next separate phase designs and implements the scheduler/run manager. Adapters and actual network collection come only after that scheduler contract is tested. No source is populated or activated as part of schema tests.
