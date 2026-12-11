# Telegram Bot Specification

## Role
Telegram is SAM's primary delivery and lightweight interaction channel. The bot presents records that have passed SAM's processing and publication controls; it is not the collection engine or canonical database.

## Accepted publication policy: mixed
SAM uses automated processing with a human-review gate for uncertain, conflicting, high-impact, or otherwise flagged records.

### Automatic publication eligibility
A record may be published automatically only when all applicable conditions pass:
- Required fields for its item type are present or explicitly marked not applicable.
- A traceable primary source exists, or a documented source exception is approved.
- The source is active and within its reviewed access/compliance policy.
- Extraction checks pass and material facts have supporting evidence.
- No unresolved material conflict exists for deadlines, eligibility, funding, event dates, or other consequential facts.
- Freshness and lifecycle checks pass; expired or withdrawn items are excluded from active feeds.
- Deduplication is resolved sufficiently to avoid duplicate delivery.
- The record is not classified as high-impact or flagged for human review.
- The publication formatter passes link, date, and content checks.

Failure of any mandatory condition routes the record to review or holds it; it must not be published by fallback.

### Mandatory human-review cases
Human approval is required for conflicting or unclear deadlines/eligibility/funding; uncertain source authority; low extraction confidence; unresolved duplicate candidates; material policy or environmental-health claims; high-impact or urgent alerts; suspected misinformation; and any exception to standard source or publication rules.

Review decisions record reviewer, timestamp, decision, rationale, and evidence. A reviewer may approve, reject, request correction, or defer. Approval applies to the reviewed version; material subsequent changes re-enter the gate.

## Classification in bot output
Use the canonical item type and reader-friendly topic labels from the controlled taxonomy in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Show an opportunity subtype when useful and show subtopics only when they add meaningful context. Do not expose internal taxonomy identifiers by default. Search and filter commands must distinguish item types from topic domains; assessment dimensions and operational statuses must not be presented as content categories.

## Delivery channels and access
Support private bot interactions and explicitly configured broadcast channels/groups. Private commands use enrollment/allowlist rules. Public-channel posting requires administrator authorization and a configured destination. Separate reader, reviewer, and administrator permissions. Users should opt in to non-essential alerts and be able to change or stop subscriptions.

## Proposed commands
- /start — explain SAM and access rules.
- /help — command guide.
- /latest — latest published brief.
- /opportunities — recent active opportunities.
- /research — recent research/publications.
- /events — upcoming conferences/events.
- /search terms — search published records.
- /item ID — show a record and its sources.
- /settings — manage permitted subscriptions and preferences.
- /status — limited service status for administrators.

Finalize command limits and destination model during implementation. Validate input and paginate results.

## Message design
Arabic-first and mobile-readable. Each item shows type, original title, concise Arabic summary, verified key dates, eligibility/location when known, and original source link. Show relevant topic labels without overwhelming the message. Distinguish unknown or unverified details explicitly. Do not imply endorsement or guaranteed eligibility. Split long messages safely within Telegram limits.

## Delivery reliability and idempotency
Persist report/item delivery jobs before sending. Use a stable idempotency key derived from content version, destination, and delivery purpose. Persist attempts, Telegram message IDs, timestamps, and errors. Handle rate limits and retry-after responses. Retry transient failures with bounded backoff; do not retry permanent failures indefinitely. A manual resend must be an explicit audited action and must not accidentally duplicate a successful delivery.

## Operations and security
Store bot token in environment/secret manager, never Git. Protect webhook secrets and administrator identifiers. Minimize stored chat metadata. Provide dry-run, private test destination, preview, pause switch, delivery logs, and controlled manual resend. Bot failure must not corrupt canonical records or halt collection. Do not publish review-queue content through user-facing commands.