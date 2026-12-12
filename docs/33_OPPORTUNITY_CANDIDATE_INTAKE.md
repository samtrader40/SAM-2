# Opportunity Candidate Intake Pipeline

**Status:** Implemented; CI verification pending.
**Scope:** Explicitly marked opportunity candidates from already-captured observations into the deterministic engine and PostgreSQL repository.
**Safety:** No network requests, no live source activation, no inference that generic feed entries are opportunities, and no automatic source-authority promotion.

## Processing contract

1. The intake reads only existing `source_observations`; it never fetches a URL.
2. A feed observation is eligible only when its extracted payload contains an explicit object named `opportunity_candidate`. Generic RSS/Atom entries remain untouched.
3. The intake sets canonical URL fallback from the captured observation, preserving the observation as the discovery provenance.
4. The captured source is always represented as `discovery` evidence with `official=false`. The intake does not infer primary-source status from domain, authority tier, or publisher text.
5. Deterministic normalization and structural validation run before persistence.
6. Structurally invalid candidates are marked rejected and receive a high-priority review task linked to the observation.
7. Structurally valid candidates are persisted through the transactional repository and remain pending human verification. A candidate may be persisted even when incomplete, but it cannot pass the verified-delivery gate.
8. Reprocessing a normalized observation is idempotent. Rejected observations are not silently retried.
9. Observations without the explicit candidate object are left unchanged for other domain processors.

## Integration boundary

The RSS/Atom worker now emits a bounded `opportunity_candidates` array using the conservative title-rule extractor documented in [Opportunity Feed Extraction](34_OPPORTUNITY_FEED_EXTRACTION.md). The intake accepts that array, as well as the earlier singular `opportunity_candidate` contract for compatibility. It remains a separately invoked processing stage; the worker does not yet invoke intake automatically. Source evidence remains discovery-only.

## Tests

PostgreSQL integration tests verify explicit-candidate gating, discovery-only provenance, human-review requirements, idempotent reprocessing, rejection queueing, and the non-promotion of generic feed entries. The Database migrations workflow runs the complete integration suite against PostgreSQL 16.
