# Security Event Monitoring & Incident Response

## Scope and non-live boundary

This stage adds administrator-only security telemetry and a controlled incident workflow for the reviewer identity plane. It observes local authentication attempts, session lifecycle events, and account/privilege changes. It does not collect external source data, contact external services, send email/chat notifications, publish records, or enable Telegram.

All event generation and alert detection are database-backed. Security events and incident history are append-only. Operational response is performed by an enabled administrator through the existing authenticated reviewer API and console.

## Security event model

Migration `0025_reviewer_security_monitoring.sql` adds:

- `reviewer_security_events`: immutable event stream for successful/failed logins, session creation/revocation, and account creation/security changes.
- `reviewer_security_incidents`: administrator-managed cases with severity, state, timestamps, occurrence count, and resolution.
- `reviewer_security_incident_events`: immutable actor-attributed incident history.

The event stream stores no password, password hash, salt, bearer token, or session token hash. Failed login telemetry retains the normalized username key and observed peer IP already recorded for rate limiting. Session events retain only the session UUID, never the bearer credential.

Database triggers capture events at the persistence boundary, including direct SQL changes. Update/delete operations on security events and incident events are rejected by database triggers. Account and session events are separate from the reviewer administration audit trail; neither stream authorizes review decisions or publication.

## Detection rules

The administrator security view derives active alerts from failed login attempts in a rolling 15-minute window:

- **Account threshold:** at least five failed attempts for the same normalized username.
- **Peer-IP threshold:** at least thirty failed attempts from the same observed peer IP.\n- **Privilege-change alert:** every reviewer role, enabled-state, or password credential change is surfaced to administrators in the same 15-minute view.

The alert list is deterministic and read-only. It does not automatically block accounts, change roles, revoke sessions, or create an incident without administrator action. Existing authentication throttling remains authoritative and independent.

Incident fingerprints use a SHA-256 digest of the alert category, a digest of the subject, and a 15-minute time bucket. Incident records expose the subject digest rather than storing the account/IP again. An administrator can open a case only while a matching active threshold alert exists.

## Incident lifecycle

- `open`: created from a currently active threshold alert.
- `acknowledged`: an administrator accepts responsibility for investigation.
- `resolved`: an administrator records the resolution reason.
- A resolved case is immutable as a workflow state. A later alert window receives a distinct fingerprint and can create a new case. Repeated detections for an existing active fingerprint refresh the occurrence count and append a `refreshed` event; a resolved fingerprint may be reopened only if the same alert window is still active.
- Every creation, acknowledgement, and resolution requires a 5–500 character reason and is written to an append-only, actor-attributed event history.

The API provides administrator-only endpoints:

- `GET /api/admin/security/events`
- `GET /api/admin/security/alerts`
- `GET /api/admin/security/incidents`
- `POST /api/admin/security/incidents`
- `PATCH /api/admin/security/incidents/{id}`
- `GET /api/admin/security/incidents/{id}/history`

These routes inherit the authenticated role check and production request middleware. Reader and reviewer roles cannot access the security console or endpoints.

## Operations and limitations

1. Apply migration `0025_reviewer_security_monitoring.sql`.
2. Sign in with an enabled administrator account.
3. Open the Security Monitoring section in the reviewer console.
4. Review recent events and active threshold alerts.
5. Open an incident with a documented reason, acknowledge it when investigation begins, and resolve it with the containment/resolution reason.
6. Review the immutable incident history when auditing response actions.

This is an in-product administrative console, not an external alerting integration or SIEM exporter. It has no background notification worker, email/SMS/Telegram delivery, automatic IP blocking, automated account suspension, or incident-response orchestration outside the reviewer application. Those capabilities remain disabled and require separate governance and operational approval.

## Verification and acceptance

Tests cover:
- Event capture for failed/successful login attempts, account creation, and session creation/revocation.
- Account and peer-IP threshold detection using synthetic records.
- Incident creation, acknowledgement, resolution, and history attribution.
- Rejection of event/history tampering.
- Administrator-only route enforcement and existing reviewer access regression tests.
- PostgreSQL 16 migration, SQL smoke, full integration, and backup/restore.

The stage is not complete until Python 3.11/3.12, PostgreSQL 16, all smoke/integration tests, and post-merge GitHub Actions checks pass. No real sources or external notification channels are activated.
