# Opportunity Human Review & Verification Decisions

## Purpose and boundary

This stage adds a durable human-review workflow after field-scoped automated evidence assessment. It creates a leased review queue, captures field-by-field reviewer dispositions, records an immutable final decision, and writes audit events. It does not fetch sources, change source authority, alter machine assessments, score opportunities, or publish content.

The existing `review_tasks` table is reused as the work queue. Each immutable opportunity verification assessment is linked to exactly one opportunity review task. When an assessment is persisted, the service attaches it to an existing unassigned pending opportunity task where possible; otherwise it creates a new task.

## Workflow

1. The evidence service persists an immutable assessment and enqueues a linked review task in the same database transaction.
2. A reviewer claims one pending task using a bounded lease and receives a unique opaque claim token. PostgreSQL `FOR UPDATE SKIP LOCKED` prevents two reviewers from claiming the same active task; the token prevents an expired session from acting after the task is reclaimed, even by the same reviewer identity.
3. The reviewer receives the canonical item, cycle, assessment snapshot, per-field statuses, and task reason.
4. The reviewer records one of:
   - `approve_verified`: all assessed fields must be machine-verified, explicitly confirmed by the reviewer, and linked to field-scoped official-primary evidence.
   - `reject`: reviewer rejects the candidate with a mandatory rationale.
   - `return_for_changes`: at least one field must be challenged or marked as needing more evidence.
   - `defer`: decision is postponed with a mandatory rationale.
5. A completed task can be explicitly reopened. The prior decision remains immutable; the next decision references it through `supersedes_decision_id`.

## Field-level dispositions

- `confirm`: confirms a field only when the linked machine assessment marks it verified. At least one official-primary evidence record must be linked to that exact field and cycle.
- `challenge`: records a reviewer concern and rationale without changing the machine assessment.
- `request_evidence`: records the exact field needing further evidence.

A reviewer cannot use this workflow to turn unknown, stale, conflicted, or incomplete machine evidence into a verified claim. Those cases must be returned for additional evidence or deferred/rejected. A later evidence assessment creates a new review task and retains the previous review history.

## Audit and integrity

- Review decisions, field dispositions, and reviewer-to-evidence links are append-only.
- A decision must match the task, item, and exact assessment attached to the task.
- Only the reviewer holding the current unexpired claim and its exact claim token may decide the task. Claim tokens rotate on every reclaim and are cleared when the task is completed or reopened.
- A decision must supersede the latest previous decision for that task, if one exists.
- Approval is rejected unless the machine assessment is overall `verified`, every assessed field has an explicit `confirm` disposition, and every field links evidence.
- Database triggers enforce task ownership, assessment identity, field scope, cycle scope, official-primary authority for approvals, complete field coverage, and immutable decision history.
- Every claim, decision, and reopening writes an `audit_events` record. The mutable queue status is a projection; immutable decision rows are the authoritative review history.

## Reviewer identity and authorization boundary

The API requires a non-empty reviewer reference and matches it to the active task assignee. This is not a login system and does not authenticate a person by itself. In a future user interface or service deployment, the reviewer reference must come from an authenticated identity provider; callers must not be allowed to choose arbitrary reviewer identities. Role-based permissions and multi-person approval policies are not enabled by this stage. The claim token is a concurrency/lease guard, not a substitute for authentication.

## Separation from publication

`approve_verified` means only that a human reviewer accepted the evidence-complete opportunity record. It is not a publication authorization, Telegram action, public-delivery signal, or source-activation permission. No publication queue or delivery adapter is called or modified by this module. Any later publication gate must be a separate policy and workflow.

## API

- `sam_runtime.opportunity_review.claim_next_opportunity_review_task`: atomically claims the next eligible task, optionally by explicit task ID for controlled workflows.
- `sam_runtime.opportunity_review.record_opportunity_review_decision`: records a field-scoped decision and immutable audit trail.
- `sam_runtime.opportunity_review.reopen_opportunity_review_task`: requeues a completed task without deleting or rewriting prior decisions.

All tests use synthetic PostgreSQL fixtures. The workflow performs no network requests and has no Telegram integration.
