# Scheduler and Run Manager — Hardening Addendum

Migration 0012 tightens two safety properties discovered during implementation:

1. Endpoint eligibility depends on the latest test outcome for the current configuration revision. A later failed representative test revokes an earlier success; it is not enough that any historical success exists.
2. A worker completion received after a cancellation request is committed as cancelled, even if the worker reports success or failure. Cancellation is authoritative at the finalization boundary.

The same latest-test predicate is applied to endpoint activation, source activation, scheduled eligibility, manual run requests, and worker claims. The SQL smoke suite includes a regression where a success is followed by a later failure for the same revision.

This addendum remains database control-plane behavior. Application runtime must still validate URL/DNS/redirect safety and adapter availability before network access.


## Runtime gate update

The PostgreSQL scheduler/run manager and first Python process runtime now exist. The scheduler performs expired-lease recovery, bounded retry orchestration, and due-run enqueueing. The worker claims runs and fails closed because the approved adapter registry is intentionally empty. Unit CI covers Python 3.11 and 3.12. This is a control-plane runtime, not a live collector. The adapter security gate remains mandatory before network retrieval.
