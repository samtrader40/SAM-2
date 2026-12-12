# Opportunity Intelligence Engine — Implementation Baseline

**Status:** Implemented as a deterministic, source-agnostic processing component; verified by GitHub Actions on Python 3.11 and 3.12.
**Scope:** Normalization, data-quality validation, funding transparency, evidence gating, lifecycle correction, canonical identity, duplicate grouping, and material-change detection.
**Safety boundary:** No network fetching, source activation, database writes, AI-generated verification, Telegram publishing, or live collection.

## Components

- `src/sam_runtime/opportunity_engine.py`: pure Python normalization and validation logic.
- `tests/unit/test_opportunity_engine.py`: deterministic regression tests.
- Existing PostgreSQL tables remain authoritative for persistence: `items`, `item_facts`, `fact_evidence`, `claims`, `claim_evidence`, `claim_verifications`, `duplicate_candidates`, `duplicate_decisions`, and delivery history. The module intentionally does not duplicate the schema.

## Processing contract

1. Input is a mapping produced by an already-permitted collector/parser; no URL is fetched by this module.
2. Missing facts remain unknown. Funding is represented component-by-component; the engine never infers fully funded from a title or marketing label.
3. Only the approved ten opportunity subtypes are accepted.
4. Every evidence row retains source identity, URL, role, official flag, observation timestamp, and optional evidence reference.
5. A candidate is not deliverable unless it passes deterministic field checks, has an official primary evidence row, has an application URL, has documented eligibility and deadline, and has no contradictory evidence or unknown funding components.
6. Passing this gate means eligible for a subsequent verified-review step; it does not itself create a human verification record or authorize publication.
7. Expired deadlines are normalized to `closed`; the engine does not guess time zones or deadlines.
8. Canonical identity includes cycle, so a new annual cycle is not collapsed into the prior cycle. Duplicate grouping is advisory and never merges database records.
9. Only material fields trigger update candidates; title wording changes alone do not.
10. All database persistence and source onboarding remain separate, governed stages.

## Funding vocabulary

Each of eight components is recorded as `provided`, `not_provided`, `unknown`, or `conditional`: tuition, living stipend, accommodation, health insurance, travel, research costs, dependants support, and other. Amount and currency are retained only when supplied as typed values. Unknown and conditional components prevent a fully-funded conclusion.

## Verification boundary

Third-party discovery evidence cannot satisfy the official-primary-source gate. Contradictory evidence forces human review. A clean deterministic result is only a precondition for review, not proof that the issuer's claims are true.

## Tests

The unit suite covers normalization, funding uncertainty, official-source gating, subtype rejection, date ordering, expiry, same-cycle duplicate grouping, annual-cycle separation, material updates, and unsafe URL schemes. The repository's existing Runtime tests workflow runs the suite on Python 3.11 and 3.12.
