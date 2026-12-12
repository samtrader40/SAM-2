# Reviewer API Production Hardening & Operational Readiness

## Scope and safety boundary

This stage hardens the authenticated reviewer API and its operating boundary. It adds a maintained Gunicorn WSGI runtime, a loopback-only development server, strict request middleware, host/origin validation, response security headers, trusted-proxy configuration, bounded worker settings, login throttling by account and observed peer IP, and absolute plus idle session expiry.

This stage does not deploy the service, expose it to the public internet, activate source collection, enable a scheduler, connect Telegram, publish records, or introduce external identity providers. All tests use synthetic requests and the existing PostgreSQL CI fixture.

## Runtime separation

- `sam2-review-api` is the production entrypoint and runs the WSGI application through Gunicorn.
- `sam2-review-api-dev` is the built-in `wsgiref` development server and is strictly loopback-only.
- Production defaults to loopback binding. A non-loopback bind requires all of:
  - `SAM_REVIEW_ALLOW_INSECURE_BIND=1` as an explicit acknowledgement that TLS is terminated by a reverse proxy;
  - `SAM_REVIEW_TRUSTED_PROXY_IPS` containing exact proxy IP addresses;
  - `SAM_REVIEW_ALLOWED_HOSTS` containing the accepted hostnames.
- Gunicorn trusts forwarded scheme headers only from the configured proxy addresses. The application never reads arbitrary `X-Forwarded-For` or `X-Forwarded-Proto` values itself.
- No deployment manifest or public listener is created by this stage.

## Request and response controls

The production middleware:
- Allows only GET, POST, and PATCH methods.
- Requires JSON content type and a declared bounded content length for POST/PATCH; rejects oversized bodies and transfer-encoding requests at the application boundary.
- Rejects malformed/oversized paths, unexpected Host values when an allowlist is configured, and cross-origin browser requests.
- Adds `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cache-Control: no-store`, and a restrictive content security policy.
- Adds HSTS only when Gunicorn has established an HTTPS WSGI scheme from a trusted proxy or direct TLS terminator.
- Does not enable CORS or cookie-based authentication.

The API continues to enforce its own 256 KiB JSON body limit. Authorization remains a bearer token held in page memory; the browser console does not persist it to local storage.

## Authentication and sessions

- Passwords remain PBKDF2-HMAC-SHA256 with per-account random salts and the existing iteration policy.
- Failed login attempts are stored in PostgreSQL. The rolling 15-minute throttle limits a username key to five failures and an observed peer IP to thirty failures. Old attempt rows are pruned during login.
- The observed peer address comes from the WSGI connection's `REMOTE_ADDR`; forwarded client-address headers are not trusted or stored.
- Unknown and disabled usernames perform a dummy password-hash operation to reduce username-enumeration timing differences.
- Sessions retain the eight-hour absolute expiry and now also expire after 30 minutes without activity. Activity timestamps are refreshed at most once per minute.
- Revocation, account disablement, and role revalidation continue to be enforced by the database-backed session lookup.

Migration 0024 adds the observed peer IP field and supporting indexes. Existing login-attempt rows remain valid with a null peer address.

## Operations

1. Apply migrations through `0024_reviewer_authentication_hardening.sql`.
2. Install the project dependencies, including Gunicorn.
3. Configure `SAM_DATABASE_URL`.
4. For local development, run `sam2-review-api-dev`; it binds only to loopback.
5. For a production-like private environment, run `sam2-review-api` behind a TLS-terminating reverse proxy with exact trusted proxy IP addresses and an allowed-host list. Keep the service network-restricted; do not expose the Gunicorn listener directly to the internet.
6. Rotate credentials and revoke reviewer sessions after suspected compromise. Monitor Gunicorn access/error logs and PostgreSQL availability through the host's existing operations stack.

Gunicorn worker and thread counts can be set with `SAM_REVIEW_WORKERS` and `SAM_REVIEW_THREADS`. The defaults are two workers and four threads per worker.

## Verification

Unit tests cover unsupported methods, JSON content-type enforcement, oversized bodies, Host allowlisting, cross-origin rejection, response security headers, and HTTPS-only HSTS. Existing reviewer API/authentication tests remain in the suite. PostgreSQL CI applies migration 0024 and runs the full SQL smoke and integration suites.

Acceptance requires all Python 3.11/3.12 tests, PostgreSQL 16 migration/smoke/integration tests, and backup/restore checks to pass on the pull request and again after merge. This stage is not complete until those workflow results are verified.
