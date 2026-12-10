# Dashboard, Search API, and Archive

## Purpose
Provide a searchable, auditable view of published intelligence and operational quality. Telegram remains the primary delivery channel; dashboard is complementary.

## Main views
Overview; Opportunities; Research; Events; Developments and Policy; Sources; Review Queue; Reports Archive; System Health.

## Search and filters
Support full-text search and filters by type, topic, geography, language, source, publication date, deadline, event date, verification state, lifecycle status, review state, and separate assessment dimensions.

Support full-text search and filters by type, topic, geography, language, source, publication date, deadline, event date, verification state, and lifecycle status. Results link to record details and original sources.

## Record detail
Show canonical fields, original title, Arabic title/summary, dates by type, eligibility, location, source list, claim-level evidence where available, independent source reliability/extraction confidence/claim verification/review/lifecycle states, separate score dimensions and explanations, update history, and correction notes. Distinguish verified facts from AI-generated summaries.

Show canonical fields, original title, Arabic title/summary, dates by type, eligibility, location, source list, verification state, score explanations, update history, and correction notes. Distinguish verified facts from AI-generated summaries.

## Access control
Public, private, and administrative visibility must be explicit. Default to private until publication and privacy requirements are decided. Reviewer/admin actions require authentication and audit logs. Apply least privilege and secure sessions.

## API principles
Expose versioned, paginated endpoints through the same service layer and authorization checks as the dashboard. Do not expose raw captures, internal prompts, credentials, or private reviewer notes to public clients.

## Archive
Published records and reports remain searchable after expiry, marked expired/withdrawn/updated as appropriate. Preserve corrections and previous report versions. Raw-content retention is governed separately.

## Usability
Mobile-first responsive layout, readable typography, keyboard navigation, semantic labels, clear empty/error states, and Arabic RTL support. Do not build the dashboard before core data and publication workflows are stable.
