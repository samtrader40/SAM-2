# Security, Privacy, and Responsible Data Handling

## Objectives
Protect credentials, user access, source integrity, stored records, and delivery channels. Minimize collected data and make privileged actions auditable.

## Secrets
Never commit tokens, passwords, API keys, private keys, database URLs, or webhook secrets. Use environment variables locally and an appropriate secret manager in production. Provide an example environment file with placeholders only. Rotate exposed credentials immediately.

## Access control
Use least privilege, separate administrator/reviewer/reader roles, restrict bot destinations and admin commands, and require strong authentication for dashboard administration. Avoid shared accounts.

## Untrusted content and AI
Treat retrieved webpages, files, feed entries, metadata, and search text as untrusted. Defend against prompt injection, malicious links, oversized content, parser exploits, and unsafe file types. Never execute source content or let it override system policy.

## Network and application security
Use TLS, validate URLs and redirects, block unsafe internal-network targets where user-controlled URLs are fetched, set timeouts and size limits, pin dependencies through lockfiles, and apply security updates. Avoid unnecessary inbound ports.

## Privacy
Collect only data needed for public-interest intelligence. Avoid sensitive personal data and individual profiling. Minimize Telegram chat metadata and define retention/deletion rules. Do not infer sensitive traits about applicants or researchers.

## Integrity and incident response
Use database constraints, backups, migration review, audit logs, and controlled write paths. Document response for credential leakage, unauthorized access, malicious content, data corruption, and accidental publication: contain, rotate, recover, notify as appropriate, and review.

## Compliance
Review source terms, copyright, privacy obligations, and jurisdictional requirements before enabling sources or public features. This is a technical policy, not legal advice.
