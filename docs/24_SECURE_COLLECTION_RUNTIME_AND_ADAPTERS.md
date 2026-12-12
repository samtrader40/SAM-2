# Secure Collection Runtime and Adapter Boundary

**Document ID:** COL-001  
**Status:** Accepted for fixture-only collection after CI validation — production source activation remains disabled  
**Scope:** SSRF-safe HTTP transport, RSS/Atom parsing, evidence capture, worker integration, and security acceptance tests.

## 1. Safety invariants

1. Collection accepts only the registered adapter keys rss-v1 and atom-v1 with parser version rss-atom-v1 and matching RSS/Atom document roots. No dynamic imports, downloaded code, browser execution, or arbitrary URL discovery.
2. A configured endpoint URL is untrusted input. HTTPS is required by default; only ports 443 (HTTPS) and, when explicitly enabled by policy, 80 (HTTP) are permitted. URL credentials, fragments, IP literals, localhost names, and control characters are rejected.
3. Resolve every hostname immediately before each request and redirect. Validate all A/AAAA answers; reject the destination if any answer is non-global, reserved, loopback, private, link-local, multicast, or otherwise non-public.
4. The transport connects to one of the validated numeric addresses directly, preserves the original hostname for Host and TLS SNI/certificate verification, and verifies the connected peer address. It must not resolve the hostname again or inherit ambient HTTP proxy settings.
5. Redirects are manual, bounded, and revalidated. HTTPS-to-HTTP downgrade is rejected. No redirect may bypass endpoint URL policy.
6. TLS certificate verification is mandatory. Accept-Encoding: identity avoids decompression expansion; response bytes, elapsed time, socket timeout, redirect count, content type, and content encoding are bounded. The feed parser has an independent 10 MiB and 100,000-node ceiling.
7. Secrets are not accepted in URLs or logged. Error messages are fixed safe summaries, not raw exception strings or response bodies.
8. XML is untrusted. DTD/entity expansion is rejected using a hardened parser. Feed links are recorded as evidence only; they are never fetched recursively.
9. The worker checks cancellation and governance immediately before network access and at safe checkpoints. A lost/expired lease prevents persistence and completion.
10. No production endpoint is activated by this implementation. Fixture-based tests are the only acceptance data until the explicit source onboarding and operational review is complete.

## 2. Runtime boundaries

- sam_runtime.security: URL parsing, scheme/port policy, DNS answer validation, and pinned destination metadata.
- sam_runtime.transport: direct HTTP(S) connection to a validated numeric address, TLS SNI using the original hostname, peer-address verification, manual redirects, conditional headers, and bounded response reads.
- sam_runtime.adapters.rss: strict RSS/Atom extraction into immutable entry values. It does not fetch links or write to the database.
- sam_runtime.database: lease, cancellation, observation persistence, and endpoint validator state operations.
- sam_runtime.worker: orchestration only; it coordinates the boundaries and owns no network/parser implementation.

## 3. Feed extraction contract

Each parsed entry retains title, source link (if present), original publication/update date text, summary excerpt, and source external identifier. Missing fields remain null. The collection timestamp is separate from source publication time. The feed body fingerprint is SHA-256 over the exact bytes returned by the server. One feed response is one immutable source observation; entry-level canonicalization and item deduplication are later pipeline stages.

## 4. Conditional retrieval and idempotency

Send stored ETag and Last-Modified values as conditional request headers. A 304 response creates no new observation. A successful changed feed is captured once using the existing unique (source_id, content_fingerprint) constraint. Validator updates must be scoped to the endpoint's current config revision so a stale worker cannot overwrite newer configuration state.

## 5. Failure policy

- Unsafe URL, non-public DNS answer, redirect violation, unsupported content type, malformed/unsafe XML, and unsupported adapter are terminal and must not be retried automatically.
- Timeouts and transient connection failures may use the existing bounded retry orchestration.
- HTTP 429 and 503 responses parse Retry-After as delta seconds or an HTTP date, cap the hint at one hour, persist only the validated integer in the run checkpoint, and apply it as a lower bound to exponential retry backoff. Missing or invalid hints fall back to the existing backoff.
- Response-size violations and parser-contract failures are terminal.
- Logs include run ID, endpoint ID, adapter key, failure class, and fixed safe message only. Never include query strings, credentials, response bodies, or raw transport exceptions.

## 6. Current implementation status

Implemented in SAM-2:
- DNS A/AAAA validation, explicit rejection of private/reserved/special-purpose and mapped/transition addresses, numeric-IP pinning, connected-peer verification, and canonical host-wide scheduling keys.
- HTTPS TLS verification with original-host SNI, manual redirect revalidation, downgrade refusal, cross-host conditional-header isolation, proxy-independent direct transport, bounded reads/timeouts, and compressed-body rejection.
- Strict RSS/Atom adapter and parser allowlists, hardened XML parsing, document-format checks, feed size/node/entry bounds, and non-fetching treatment of discovered links.
- Lease- and governance-guarded idempotent observation persistence and conditional validator writes.
- PostgreSQL integration coverage for correct ownership, duplicate suppression, current endpoint revision, non-owner rejection, and a local HTTPS fixture-transport worker run.
- PostgreSQL health, failure-class, and queue/lease metric views with SQL smoke coverage.

Verified CI:
- Python runtime tests on Python 3.11 and 3.12.
- PostgreSQL 16 migrations, all SQL smoke tests, and the Python collection database integration test.

Production activation gates still outstanding (tracked for the next operational-readiness phase):
- Operational metrics export, alert delivery, and production dashboards. The operational procedures are documented in 25_COLLECTION_OPERATIONS_RUNBOOK.md, but alert delivery is not wired.
- Source-by-source governance and endpoint test approval before any live source is enabled.

The implementation remains fail-closed. No live endpoint has been enabled or fetched.

## 7. Acceptance gates


- URL parser rejects credentials, fragments, IP literals, localhost, invalid schemes, non-standard ports, and control characters.
- DNS tests cover IPv4, IPv6, mixed public/private answers, mapped addresses, and resolver failures.
- Transport tests prove numeric-IP pinning, peer verification, TLS hostname verification, no proxy inheritance, redirect revalidation, downgrade refusal, redirect caps, timeouts, conditional headers, and byte limits.
- Parser tests cover RSS/Atom namespaces, malformed XML, DTD/entity payloads, oversized input, excessive entries, missing titles, and unsafe link values.
- Worker integration tests cover cancellation before fetch, lease renewal failure, configuration revision mismatch, 304, idempotent persistence, safe failure classes, and completion ownership.
- CI runs Python 3.11 and 3.12 plus PostgreSQL 16 migrations, SQL smoke tests, and the Python collection database integration.
- Live endpoints remain disabled until every required security test and a separate operational source-review gate pass.