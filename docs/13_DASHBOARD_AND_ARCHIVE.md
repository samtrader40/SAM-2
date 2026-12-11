# Dashboard, Search API, and Archive

## Purpose
Provide a searchable, auditable view of published intelligence and operational quality. Telegram remains the primary delivery channel; dashboard is complementary.

## Main views
Overview; Opportunities; Research; Events; Developments and Policy; Sources; Review Queue; Reports Archive; System Health.

## Search and filters
Support full-text search and filters by:
- Primary item type and opportunity subtype.
- Topic domain and approved subtopic.
- Geography and language.
- Source and source-authority tier.
- Publication date, deadline, and event date.
- Claim-verification, review, and lifecycle states.
- Each assessment dimension independently.

Taxonomy filters must use the active, versioned definitions in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Do not mix topic domains with item types, assessment dimensions, or operational statuses. Results link to record details and original sources.

## Record detail
Show canonical fields, original title, Arabic title/summary, dates by type, eligibility, location, source list, claim-level evidence where available, independent source reliability/extraction confidence/claim verification/review/lifecycle states, separate score dimensions and explanations, taxonomy labels and taxonomy version, update history, and correction notes. Distinguish verified facts from AI-generated summaries.

## Access control
Public, private, and administrative visibility must be explicit. Default to private until publication and privacy requirements are decided. Reviewer/admin actions require authentication and audit logs. Apply least privilege and secure sessions.

## API principles
Expose versioned, paginated endpoints through the same service layer and authorization checks as the dashboard. Do not expose raw captures, internal prompts, credentials, or private reviewer notes to public clients. API responses that include classifications must expose stable identifiers and taxonomy version in addition to display labels.

## Archive
Published records and reports remain searchable after expiry, marked expired/withdrawn/updated as appropriate. Preserve corrections and previous report versions. Preserve historical taxonomy assignments and their version; do not silently rewrite archived classifications when the active taxonomy changes. Raw-content retention is governed separately.

## Usability
Mobile-first responsive layout, readable typography, keyboard navigation, semantic labels, clear empty/error states, and Arabic RTL support. Do not build the dashboard before core data and publication workflows are stable.