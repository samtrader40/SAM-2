# Opportunity Feed Extraction and Classification

**Status:** Implemented; CI verification pending.
**Scope:** Conservative rule-based detection of opportunity candidates in RSS/Atom feed entries already collected by the secure worker.
**Safety:** No external requests beyond the existing governed feed fetch; no source activation; no AI inference; no official-source promotion; no automated delivery.

## Extraction rules

The extractor evaluates feed-entry titles against explicit, versioned keyword patterns for the ten supported opportunity subtypes: scholarship, grant, fellowship, research position, internship, training, award, call for papers, funding call, and professional programme.

Only strong title signals create a candidate. Ordinary news, general research articles, campus announcements, and generic calls are left as ordinary observations. Candidate extraction is intentionally conservative and will miss opportunities whose titles do not contain supported signals; this is preferable to promoting unrelated news as opportunities.

## Facts intentionally not inferred

The extractor does not infer or populate issuer, host institution, eligibility, funding coverage, opening date, deadline, application route, country, or official status. It retains the original title, captured entry URL, bounded summary, publication text, and extraction-rule identifier. ISO date strings mentioned in summaries are retained only as unverified discovery clues, never as deadlines.

The captured source remains discovery evidence, regardless of its registry tier. An issuer not yet identified is a warning and human-review condition rather than a reason to discard a potentially useful lead. Incomplete records cannot pass the verified-delivery gate.

## Multiple candidates

One feed observation may contain multiple opportunity candidates. The intake processes up to 100 candidates per observation, stores each as a separate canonical item, and links each item to the same immutable observation evidence. Candidate identities use the individual entry URL and cycle where available.

## Test coverage

Unit tests cover all supported subtype signals, non-opportunity negatives, no invented facts, duplicate suppression, and candidate limits. PostgreSQL integration tests cover multiple candidates sharing one observation. The worker integration fixture confirms that a collected feed item is extracted and stored with its candidate metadata without contacting external sources.

## Boundary

This stage does not independently verify candidates against official issuer pages. It does not activate or onboard sources, nor does it authorize Telegram delivery. Those remain separate governed stages.
