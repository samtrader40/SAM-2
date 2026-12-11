# Source Registry and Governance

## Purpose
The registry is the authoritative inventory of sources SAM is permitted and configured to monitor. A source is not trusted merely because it is popular or frequently cited.

## Source classes
Official intergovernmental and government institutions; universities, research centers, journals, and scientific repositories; foundations and scholarship providers; conference organizers; recognized environmental NGOs and professional associations; reputable specialist media used primarily for discovery and corroboration.

## Authority tiers
- Tier A — Primary authority: original issuing organization, official call page, policy text, dataset, journal article, or event organizer.
- Tier B — Recognized institutional source: credible institution reporting or interpreting primary evidence.
- Tier C — Discovery source: aggregator, newsletter, community page, or media item that may lead to primary evidence.

Tier is a starting point, not a guarantee. Prefer Tier A for final facts.

## Required fields
Source ID, name, canonical domain, source class, authority tier, language, discovery topics, geography, access method, feed/API/page entry point, terms/robots review, rate limit, enabled status, last reviewed date, owner, and operational notes.

## Source topic metadata
Topics recorded against a source are discovery and monitoring hints only. They are not record-level taxonomy assignments and must not be copied automatically to every item collected from that source. Canonical item types, opportunity subtypes, topic domains, and subtopics are assigned to each record under the controlled, versioned framework in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md).

## Onboarding
Identify source and owner; confirm relevance and stable attribution; review access rules, terms, robots directives, privacy and copyright; choose official feed/API or low-impact retrieval; define frequency, limits, extraction expectations, and failure handling; test representative pages; record limitations; approve and enable.

## Lifecycle and quality
States: proposed, testing, active, degraded, paused, retired. Reassess reliability, accessibility, relevance, and changed terms periodically. Track freshness, completeness, historical accuracy, correction behavior, and links to primary evidence.

## Restrictions
Do not bypass authentication, paywalls, CAPTCHAs, access controls, or technical restrictions. Avoid unnecessary personal data. Respect rate limits. Aggregators must not replace available primary sources.
