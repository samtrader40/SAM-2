# Reviewer Administration & Access Governance

## Scope

This stage adds administrator-only account lifecycle management to the authenticated reviewer system. Administrators can create accounts, change display names and roles, enable/disable accounts, reset passwords, revoke sessions, and inspect an append-only administrative audit log. It does not add public registration, email delivery, external identity providers, source activation, collection, or publishing.

## Roles

- `admin`: manage reviewer accounts and access; also review opportunities.
- `reviewer`: claim and decide review tasks.
- `reader`: read the review queue and decision history only.

Only an authenticated `admin` may call the administration API. The server derives the actor from the bearer session; actor IDs supplied by clients are ignored. Self-demotion and self-disable are rejected. The last enabled administrator cannot be demoted or disabled. Security-sensitive account changes revoke all active sessions for the target.

## API

- `GET /api/admin/users`: list accounts and active-session counts, without password hashes or salts.
- `POST /api/admin/users`: create an account with a role, temporary password, and mandatory reason.
- `PATCH /api/admin/users/{user_id}`: update display name, role, enabled state, and/or password; mandatory reason.
- `POST /api/admin/users/{user_id}/revoke-sessions`: revoke all active sessions; mandatory reason.
- `GET /api/admin/audit`: read paginated administrative events.

## Audit and invariants

Migration 0023 adds append-only administrative audit records. Database triggers record account creation/updates and session revocation. Audit records exclude password hashes and salts and cannot be updated or deleted. Actor identity and reason are transaction-local PostgreSQL settings supplied by the authenticated service. The one-time first-admin bootstrap is the only account creation path without an authenticated actor; its audit actor is null and the initial account is explicitly identifiable.

All account operations run in database transactions. Privilege-sensitive updates serialize last-admin checks. Account identifiers are validated as UUIDs, role values are allow-listed, passwords continue to use the existing salted PBKDF2-HMAC-SHA256 policy, and security changes revoke existing sessions.

## Console

The reviewer console exposes account administration and the audit trail only to administrators. Reviewer and reader roles do not receive these controls. There is no public sign-up page.

## Operational boundary

The API remains loopback-bound by default. Remote access requires a TLS-terminating reverse proxy and explicit acknowledgement. No external identity provider, SMTP, public account provisioning, live-source collection, or Telegram publishing is introduced.
