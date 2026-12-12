# Opportunity PostgreSQL Persistence Integration

**Status:** Implemented; CI verification pending.
**Scope:** Transactional persistence of normalized opportunity candidates into the existing PostgreSQL model.
**Safety:** Fixture observations only. No live collection, source activation, verification promotion, or Telegram delivery.

## Architecture

- `src/sam_runtime/opportunity_repository.py` maps the source-agnostic opportunity engine onto the existing relational schema.
- It reuses `items`, `item_taxonomy_assignments`, `item_facts`, `fact_evidence`, `item_observations`, `review_tasks`, and `source_observations`.
- No new migration is required: canonical idempotency uses the existing unique `items.public_id`; subtype assignment uses active taxonomy v1.0; facts are versioned with `valid_from` and `valid_until`.
- Each candidate requires at least one existing source-observation UUID. Unresolved or missing evidence references fail closed.
- New items receive one pending `opportunity_verification` review task. Even a clean automated result is not a human verification.
- Evidence links and fact evidence are append-only under the existing schema. Material fact changes close the prior fact interval and insert a new version.
- The source observation's processing annotation advances to `normalized` only inside the same successful transaction.

## Transaction contract

1. Re-evaluate structural validation; reject invalid candidates.
2. Confirm all evidence observation references exist.
3. Upsert a deterministic public item ID derived from the canonical cycle-aware identity.
4. Ensure one item-type and one opportunity-subtype taxonomy assignment.
5. Link source observations without duplicating associations.
6. Store normalized facts as JSON-typed facts, preserving funding component status and unknowns.
7. Version changed facts and attach observation-level evidence.
8. Create a review task once for newly created canonical items.
9. Mark evidence observations normalized and commit all changes atomically.

## Tests

The PostgreSQL integration suite checks idempotent reprocessing, taxonomy mapping, fact/evidence persistence, single review-task creation, material fact versioning, multiple evidence observations, and fail-closed behavior for missing or invalid provenance. The Database migrations workflow runs these tests against PostgreSQL 16 after applying the complete migration chain.

## Explicit non-goals

No source is registered or activated by this integration. It does not fetch URLs, parse raw feeds, infer verification, merge duplicate database items, score opportunities, or publish Telegram messages.
