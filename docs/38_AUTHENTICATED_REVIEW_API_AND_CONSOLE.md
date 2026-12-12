# Authenticated Review API & Reviewer Console

## Scope and safety boundary

This stage adds named reviewer accounts, password authentication, revocable opaque sessions, server-enforced roles, a JSON review API, and a browser-based reviewer console. It operates only on the existing opportunity human-review queue. It does not fetch sources, activate source endpoints, modify machine evidence assessments, score opportunities, or publish to Telegram.

## Identity and session security

- Reviewer accounts are stored in PostgreSQL. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes (310,000 iterations), never plaintext.
- The initial administrator is created once with `sam2-review-bootstrap`; bootstrap refuses to run after any reviewer account exists.
- Roles: `admin` and `reviewer` may claim and decide; `reader` may inspect the queue and history only.
- Login issues a cryptographically random opaque bearer token. PostgreSQL stores only its SHA-256 digest. Sessions expire after eight hours and can be revoked at logout.
- Five failed login attempts for a username within 15 minutes trigger a temporary login throttle.
- Reviewer identity for all decisions is taken from the authenticated session, never from request JSON. Claim tokens remain separate lease/concurrency controls.
- Usernames and identity keys are immutable; disabling accounts and role changes are administrative database operations until a dedicated account-management API is separately reviewed.

## API

- `POST /api/login`: authenticate and issue a bearer session.
- `POST /api/logout`: revoke the current session.
- `GET /api/me`: return authenticated identity and role.
- `GET /api/reviews`: list pending and in-progress opportunity review tasks.
- `POST /api/reviews/{task_id}/claim`: reviewer/admin claim a task and receive assessment plus field-scoped evidence.
- `POST /api/reviews/{task_id}/decision`: reviewer/admin record a decision; server injects authenticated reviewer identity.
- `GET /api/reviews/{task_id}/history`: read immutable decision history.

All API responses are JSON except the root console. Request bodies are limited to 256 KiB. Responses set no-store, nosniff, and a restrictive content security policy. No CORS policy is enabled. The development server is loopback-only. Production uses the Gunicorn entrypoint documented in [Reviewer API Production Hardening](40_REVIEWER_API_PRODUCTION_HARDENING.md); non-loopback binding requires an explicit TLS-terminating proxy, trusted proxy IPs, and an allowed-host list. Do not expose the application listener directly to the internet.

## Reviewer Console

The root page provides sign-in, queue refresh, task claiming, field-by-field evidence display, dispositions, rationale capture, decision submission, and clear separation from publishing. Session token remains in page memory (not localStorage); refreshing the page requires signing in again. The history API is available for audit review.

## Operational setup

1. Apply migration 0022 using the migration role.
2. Set `SAM_DATABASE_URL`.
3. Set `SAM_REVIEW_ADMIN_USERNAME`, `SAM_REVIEW_ADMIN_DISPLAY_NAME`, and a strong `SAM_REVIEW_ADMIN_PASSWORD`; run `sam2-review-bootstrap` once, then unset the password environment variable.
4. For local development, run `sam2-review-api-dev`; it listens on `127.0.0.1:8080` only.
5. For a private production-like environment, run `sam2-review-api` (Gunicorn) behind a TLS-terminating reverse proxy. Set `SAM_REVIEW_TRUSTED_PROXY_IPS` to exact proxy IP addresses, `SAM_REVIEW_ALLOWED_HOSTS` to accepted hostnames, and `SAM_REVIEW_ALLOW_INSECURE_BIND=1` before using a non-loopback bind. Do not expose the Gunicorn listener directly to the internet.

## Verification

Unit tests cover password hashing, minimum password length, and one-way session-token hashing. PostgreSQL CI applies the migration and runs all SQL smoke and integration tests. The feature has no live-source, scheduler, or Telegram side effects.
