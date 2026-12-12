# Source Registry and Governance

This document defines the operating policy for the source registry. The normalized data model and implementation decisions are specified in [SOURCE_REGISTRY_ARCHITECTURE.md](20_SOURCE_REGISTRY_ARCHITECTURE.md).

## Purpose
The registry is the authoritative inventory of publishers and monitored origins SAM is permitted and configured to monitor. A source is not trusted merely because it is popular or frequently cited. Source authority, technical reliability, endpoint health, and claim verification are separate concepts.

## Source classes
Official intergovernmental and government institutions; national ministries and public agencies; university admissions offices, graduate schools, scholarship offices, departments, laboratories, and research centres; foundations, trusts, scholarship providers, and funding bodies; research institutes and project owners; conference, workshop, hackathon, competition, award, incubator, and accelerator organizers; publishers, journals, and scientific repositories; recognized NGOs and professional associations; and reputable specialist media, directories, newsletters, and community listings used primarily for discovery and corroboration.

For Education & Opportunities, source identity and authority must distinguish the original issuer/funder/host/organizer from a discovery directory or third-party application platform. See [Education & Opportunities Intelligence](28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md).

## Authority tiers
- Tier A — Primary authority: original issuing organization, official call page, policy text, dataset, journal article, or event organizer.
- Tier B — Recognized institutional source: credible institution reporting or interpreting primary evidence.
- Tier C — Discovery source: aggregator, newsletter, community page, or media item that may lead to primary evidence.

Tier is an editorial authority classification, not an uptime or accuracy score. Prefer Tier A for final facts. Tier C sources do not replace available primary evidence.

## Identity and endpoint separation
A source represents the publisher/institution/origin. One source may have multiple independently managed endpoints: API routes, RSS/Atom feeds, datasets, sitemaps, or permitted pages. Endpoint cadence, adapter, parser, limits, and operational state are independent.

## Required source metadata
Stable source key, name, canonical domain, source class, authority tier, languages, geography, discovery topic hints, owner, lifecycle, and review schedule.

## Required endpoint metadata
Stable endpoint key, endpoint type, absolute URL, access method, adapter/parser identifiers, independent lifecycle and enabled flag, polling interval, priority, timeout, rate/size/pagination limits, and adapter-specific non-secret options.

## Governance evidence
Record separate dated reviews for terms, robots, privacy, copyright, and access policy as applicable. Each review includes outcome, reviewer/actor, evidence reference, notes, and next-review date where appropriate. Missing or unknown evidence is not approval. Restricted or rejected outcomes block activation.

## Activation gates
A source can be activated only when an accountable owner, at least one tested endpoint, permitted access method, applicable policy reviews, safe operational limits, and a supported adapter/parser are recorded. Do not bypass authentication, paywalls, CAPTCHAs, access controls, or technical restrictions. Validate redirects and network destinations to prevent SSRF and unsafe internal-network access.

## Source topic metadata
Topics recorded against a source are discovery and monitoring hints only. They are not record-level taxonomy assignments and must not be copied automatically to every item collected from that source. Canonical item types, opportunity subtypes, topic domains, and subtopics are assigned to each record under the controlled, versioned framework in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md).

## Lifecycle and quality
Source and endpoint lifecycles are independent: proposed, testing, active, degraded, paused, retired. Pausing an endpoint must not disable unrelated endpoints. Retiring a source or endpoint prevents new scheduled collection but preserves historical runs, observations, and governance evidence. Reassess reliability, accessibility, relevance, and changed terms periodically.

## Restrictions
Respect terms, robots directives, API policies, rate limits, copyright, and privacy rules. Use bounded retries and host-wide rate limits. Keep credentials outside the database and logs; store references to secrets only. Aggregators must not replace available primary sources.


## Lifecycle operations
Follow [SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md](21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md) for the allowed state-transition matrix, endpoint-specific governance overrides, representative test requirements, emergency stop, and audit requirements. A timestamp alone is not proof of a successful endpoint test.
