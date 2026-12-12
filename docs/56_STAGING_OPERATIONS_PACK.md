# SAM-2 Staging Operations Pack

**Document ID:** OPS-STAGING-056  
**Status:** Preparation specification only — no staging host is provisioned or verified by this document.  
**Target repository:** samtrader40/SAM-2, branch main.  
**Predecessor:** [Read-only Metrics Deployment Preflight (Stage 52)](52_READ_ONLY_METRICS_DEPLOYMENT_PREFLIGHT.md).  
**Governance:** [Implementation Status and Acceptance Register](53_IMPLEMENTATION_STATUS_AND_ACCEPTANCE_REGISTER.md).

## 1. Purpose and strict boundary

This pack consolidates the operational work required before a controlled staging deployment. It is a runbook and evidence template, not a deployment record or permission to activate production services.

Until source governance is separately satisfied:
- Do not insert candidate sources or endpoints into PostgreSQL.
- Do not run a live collector or scheduler against external sources.
- Do not enable Telegram, public dashboard delivery, external alert delivery or outbound webhooks.
- Do not enable the optional metrics timer as a side effect of preflight.
- Use synthetic fixtures and isolated test databases for rehearsals that do not require an approved staging source.

The secure collector remains fixture-only accepted. A passing CI run or Stage 52 preflight is not staging verification.

## 2. Deployment topology and trust boundaries

1. Application runtime: SAM-2 worker/API processes under a dedicated unprivileged runtime identity; no migration privileges.
2. PostgreSQL: isolated staging database with separate migration and runtime identities. Apply schema changes with the migration identity; application processes use the runtime identity only.
3. Backup path: dedicated local staging backup directory plus an independently administered encrypted off-host target before any recovery claim is made.
4. Monitoring: read-only health/metrics commands; Prometheus and Alertmanager remain external operator-managed components.
5. Operator/reviewer access: authenticated and least-privilege; separate operational administration from opportunity/source review.
6. Egress boundary: deny-by-default outbound network policy. No arbitrary URL following, recursive crawling or unreviewed destination access.

No cloud provider, hostname, region, network CIDR, storage vendor, monitoring receiver or cost-bearing service is assumed.

## 3. Host and environment inventory

| Item | Required record | Acceptance condition |
|---|---|---|
| Staging host | Provider/physical location, OS release, architecture, patch baseline, hostname and owner | Approved, isolated from production and documented |
| Network | Ingress rules, egress allowlist, DNS resolver, TLS trust, firewall/security group | Least privilege; no unrestricted outbound collection |
| Runtime | Python version, immutable release commit, virtual environment path, service unit versions | Reproducible install from reviewed commit |
| PostgreSQL | Version, endpoint/network boundary, database owner, migration/runtime roles, TLS policy | Isolated database; runtime cannot perform DDL or administer roles |
| Storage | Backup filesystem, capacity, mount ownership, off-host encryption and access owner | Separate from application writable paths; capacity/retention monitored |
| Identity | OS service users/groups, operator identities, reviewer identities | Non-login service identities; no shared human/service account |
| Monitoring | Collector version, scrape path/cadence, textfile ownership, alert owner and escalation | Read-only metrics; no unapproved receiver |
| Recovery | Backup owner, off-host copy owner, retention, restore operator, RPO/RTO approval | Measured restore drill before staging acceptance |

Resource limits must be set from measured fixture/staging load, database size and backup duration. Do not invent CPU, RAM, disk or worker-count values before measurement.

## 4. Secrets and identity controls

- Provision secrets through an approved host secret mechanism or root-controlled environment file; never commit secrets, paste them into GitHub, shell history, issue comments or logs.
- The Stage 52 baseline expects the runtime environment file to be a regular non-symlink file, root- or service-owned, with no group/world permissions. Follow exact ownership and mode checks in the installed preflight contract.
- Do not expose database URLs, tokens, passwords, webhook URLs, private keys or raw exception payloads in health output, metrics, test artifacts or reports.
- Keep migration credentials out of runtime processes. The application runtime must not have schema-owner or superuser privileges.
- Use unique service identities, rotate credentials through an auditable process and revoke staging credentials when the environment is retired.
- Review SSH/operator access separately from application service identities. No shared operator account.

## 5. Installation and deployment sequence

Execute and record each step against a pinned commit:

1. Confirm repository, release commit and clean deployment artifact; verify signatures/provenance if configured.
2. Provision isolated host, firewall, DNS, TLS trust, service users/groups and required directories.
3. Install the reviewed runtime and pinned dependencies in a dedicated virtual environment.
4. Provision the staging database and least-privilege roles. Apply migrations with the migration identity; run application processes only with the runtime identity.
5. Install reviewed systemd service templates. Run systemd-analyze verify against installed units before any start.
6. Provision the protected environment file using the host secret process; validate owner, mode and non-symlink status without printing contents.
7. Configure backup directory ownership, filesystem capacity monitoring and an encrypted off-host backup target. Do not claim off-host protection until copy and restore are demonstrated.
8. Run database migrations, SQL smoke tests, unit tests, service-template checks and health checks.
9. Keep collector/scheduler disabled. Do not add source or endpoint rows.
10. Run Stage 52 sam2-preflight-metrics in the intended host environment. Record fixed check results; ready is advisory only.
11. Perform a controlled process start/stop/restart rehearsal using synthetic fixtures and inspect graceful shutdown, lease release and restart behaviour.
12. Run a backup and isolated restore drill, record content-integrity checks, elapsed time, storage location and measured recovery results.
13. Review metrics output for absence of secrets, source URLs, filenames, database identifiers, reviewer details and unbounded labels.
14. Complete security, operational and source-governance reviews before proposing any controlled source pilot.

No step in this sequence authorizes a production deployment.

## 6. PostgreSQL and migration acceptance

Required evidence:
- Staging database is isolated and access-controlled.
- Migration role alone can apply schema migrations.
- Runtime role can perform only required application operations and cannot create/alter schema, manage roles or bypass record controls.
- Migration order and checksums are recorded.
- SQL smoke and integration tests pass on the deployed PostgreSQL major version.
- No source or endpoint records are created merely to test readiness.
- Reviewer and source-administration privileges are tested separately.
- Database backup is created using the designated backup identity; restore is performed into a separate database.
- Restore validation includes row counts and deterministic content comparisons for the core tables covered by CI, with explicit limits for tables not included.

A CI restore result is not a substitute for a staging-host restore drill.

## 7. Process supervision and runtime controls

- Use dedicated non-login service users and group ownership; no root application process.
- Apply reviewed systemd hardening directives, restrictive filesystem access and resource controls from repository templates.
- Use stable worker identity and cooperative SIGTERM shutdown. Confirm work is not silently marked successful when interrupted.
- Configure restart policy and start-rate limits to avoid restart loops.
- Keep scheduler and collector units disabled during readiness rehearsals.
- Validate service logs are structured, bounded and free of secrets, full URLs and unnecessary personal data.
- Verify a failed endpoint cannot make the whole scheduler appear unavailable and security-classified failures fail closed.

## 8. Backup, retention and recovery

Before Staging-verified status:
- Define backup owner and approved backup schedule.
- Select encrypted off-host destination with separately controlled credentials and access logs.
- Define retention only after storage capacity and legal/data-retention requirements are reviewed.
- Verify archive integrity and manifest/archive identity.
- Restore to a clean, isolated database; compare core-table row counts and row-content digests.
- Measure backup and restore durations on the intended staging host and data volume.
- Approve RPO/RTO based on measured evidence; do not copy CI timings or invent targets.
- Record restore operator, timestamp, commit, database version, backup identifier, results, failures and remediation.
- Test that loss of local backup directory does not also destroy the only off-host copy.

Current CI evidence is synthetic PostgreSQL 16 backup/restore coverage. It does not prove encrypted off-host storage, staging performance, production retention or approved recovery objectives.

## 9. Metrics and alerting

- sam2-healthcheck may collect a safe snapshot and synchronize internal operational-alert state when its database environment is intentionally configured.
- sam2-metrics is read-only and writes exposition to stdout.
- sam2-metrics-file uses atomic textfile replacement; verify destination is a regular non-symlink file with exact owner/group/mode required by the installed contract.
- Stage 51 systemd service/timer templates are optional. Keep timer disabled until an operator approves collector, cadence, ownership, path and resource impact.
- Run Stage 52 sam2-preflight-metrics; record pass/fail only. Never treat ready as automatic authorization.
- Prometheus rules are version-controlled and CI-validated but are not deployed by the repository.
- Alertmanager, external receivers, email/chat/webhook destinations and escalation are not configured or approved. Select none by assumption.
- Verify alert firing and resolution with synthetic conditions before any real notification route is considered.

## 10. Source governance and controlled onboarding gate

Before any source or endpoint is written to PostgreSQL, the source-specific record must contain:

1. Legal source owner and canonical official domain.
2. Authority role for the exact fact/record family.
3. Exact URL/protocol and access method; no guessed endpoints.
4. Terms of service, robots/access policy, copyright, privacy, data-retention and jurisdiction review.
5. Authentication and credentials scope, if any.
6. TLS/DNS/IP/redirect validation and protection against SSRF/private/reserved addresses.
7. Response content type, maximum size, timeout, cadence, retry and rate-limit policy.
8. Supported adapter/parser key and version; no arbitrary HTML scraping.
9. Fixture tests for parsing, timestamps, duplicate handling, updates, deletions and failure classes.
10. Data provenance and primary-source linkage; conflict handling and human review policy.
11. Named source owner, accountable reviewer, approval timestamp and configuration revision.
12. Explicit lifecycle transition and rollback/disable procedure.

Only after all evidence is accepted may a separate staging pilot be proposed. That pilot must use one low-risk, officially owned source, a narrowly scoped endpoint and conservative cadence. It must be separately approved, monitored and reversible. This task does not perform registration or the pilot.

## 11. Monitoring, incident response and rollback

- Define operational owner, reviewer owner, security contact and escalation route before staging acceptance.
- Document incident severity, acknowledgement, containment, evidence preservation, communication and recovery.
- Pause the relevant worker and disable the endpoint on unexpected redirects, DNS/IP policy failures, access-policy changes, repeated parser errors, excessive response size, suspicious content or unexplained volume spikes.
- Revoke compromised credentials and rotate affected secrets.
- Preserve append-only alert/security events and relevant safe logs; do not copy sensitive payloads into tickets.
- Roll back by disabling the affected unit/source configuration and deploying the last reviewed immutable release. Database rollback must follow migration-specific recovery instructions; never assume every migration is reversible.
- Validate recovery and alert resolution with fixtures after remediation.

## 12. Staging acceptance checklist

A stage is Staging-verified only when all applicable items have evidence attached to a deployment record:

- [ ] Host and network isolation approved.
- [ ] Release commit and dependency set pinned.
- [ ] Runtime/migration/backup identities and permissions tested.
- [ ] Protected secrets provisioned without disclosure.
- [ ] Migrations and SQL smoke/integration tests pass on staging PostgreSQL.
- [ ] Service templates verified and process lifecycle rehearsal passes.
- [ ] Collector and scheduler remain disabled unless a separately approved source pilot exists.
- [ ] Backup archive and manifest verified.
- [ ] Encrypted off-host copy demonstrated.
- [ ] Isolated restore drill passes and integrity evidence recorded.
- [ ] Measured backup/restore duration and approved RPO/RTO recorded.
- [ ] Metrics output is read-only and contains no sensitive labels/data.
- [ ] Prometheus scrape and alert firing/resolution tested if deployed.
- [ ] Alert ownership and external receiver approval recorded; otherwise external delivery remains disabled.
- [ ] Security and access-control review passes.
- [ ] Source governance remains pending or is separately approved for an exact, bounded pilot.
- [ ] Rollback and incident procedures rehearsed.
- [ ] Accountable operator signs the staging acceptance record.

## 13. Evidence record template

| Field | Value to record |
|---|---|
| Environment ID / host owner | |
| Release commit SHA | |
| Deployment timestamp and operator | |
| OS / Python / PostgreSQL versions | |
| Migration result and migration identity | |
| Runtime identity permission test | |
| Unit / integration / SQL smoke result | |
| Service-template verification | |
| Process start/stop/restart result | |
| Stage 52 preflight result | |
| Backup ID, archive verification and storage target | |
| Restore target, duration and content-integrity result | |
| Measured RPO/RTO and approving owner | |
| Metrics/Prometheus/Alertmanager result | |
| Source registry state and explicit no-live-collection confirmation | |
| Security review and unresolved risks | |
| Rollback rehearsal and result | |
| Acceptance decision, approver and timestamp | |

Do not fill unknown values with assumptions. Mark them not measured, not configured or blocked.

## 14. Current acceptance decision

**Status: Prepared on paper; not Staging-verified.**

Known repository capabilities include separate database migration/runtime roles, hardened process templates, backup and restore tooling, read-only metrics export, Prometheus rule files and the Stage 52 read-only preflight. Their CI/fixture evidence does not prove host installation or staging operation.

Outstanding evidence includes a real staging host, operator-led installation, secret provisioning, service lifecycle rehearsal, encrypted off-host backup, staging restore drill, measured recovery objectives, monitoring deployment/alert ownership, security review and any separately approved source pilot.

Production source activation, real collection, external alert delivery and Telegram publishing remain disabled.

## 15. Repository-aligned staging unit inventory and safe rehearsal

The following unit templates currently exist under `ops/systemd/`:

| Unit | Function | Staging posture before source approval |
|---|---|---|
| `sam2-scheduler.service` | Database-backed scheduler | May be installed for an isolated idle/fixture rehearsal; keep stopped until database and network isolation are confirmed. |
| `sam2-worker.service` | Governed collection worker | Keep stopped for the no-source baseline. If a fixture-only staging test later requires it, use an isolated fixture endpoint and deny general egress. |
| `sam2-review-api.service` | Reviewer API | Loopback bind only (`127.0.0.1:8080)); do not expose directly to the internet. |
| `sam2-backup.service` / `.timer` | Logical backup | Install only after backup identity, local directory, protected credentials and off-host target are provisioned. Keep timer disabled until a manual backup/restore rehearsal succeeds. |
| `sam2-metrics.service` / `.timer` | Read-only metrics textfile writer | Optional. Install and validate for preflight; keep timer disabled until owner, cadence, textfile directory and Node Exporter boundary are approved. |

The preflight in Stage 52 checks only the optional metrics service/timer and its related host prerequisites. It does not validate that scheduler, worker, reviewer API, or backup units are installed, enabled, or healthy. A passing preflight therefore cannot be used as a general SAM-2 staging deployment health certificate.

### 15.1 Safe host-side validation commands

Run these only on the isolated staging host after the release has been installed and paths/identities have been reviewed. They are examples for operator execution, not commands executed by this documentation change.

Validate the repository templates before installation:

~~~bash
systemd-analyze verify \
  ops/systemd/sam2-scheduler.service \
  ops/systemd/sam2-worker.service \
  ops/systemd/sam2-review-api.service \
  ops/systemd/sam2-backup.service \
  ops/systemd/sam2-backup.timer \
  ops/systemd/sam2-metrics.service \
  ops/systemd/sam2-metrics.timer
~~~

After copying only the approved units into the host's systemd unit directory and reloading systemd, inspect effective configuration without starting units:

~~~bash
sudo systemctl daemon-reload
systemctl cat sam2-scheduler.service
systemctl cat sam2-worker.service
systemctl cat sam2-review-api.service
systemctl cat sam2-backup.service
systemctl cat sam2-metrics.service
systemctl cat sam2-metrics.timer
systemctl is-enabled sam2-scheduler.service sam2-worker.service sam2-review-api.service sam2-backup.timer sam2-metrics.timer
~~~

The expected pre-source-onboarding posture is that collection-capable worker and scheduler services are not enabled for unattended operation; backup and metrics timers are disabled until their separate operator gates pass. A unit being installed or syntax-valid does not mean it should be started.

Run the Stage 52 preflight only after its exact environment and host prerequisites are securely provisioned. Supply `SAM_DATABASE_URL` to the preflight process through the host's secret mechanism; do not put it in shell arguments or command history:

~~~bash
sam2-preflight-metrics
~~~

Capture only the fixed check identifiers and pass/fail states. Do not attach environment-file contents, database URLs, command traces containing secrets, or raw service logs to the evidence record.

### 15.2 Staging database rehearsal boundary

- Start with a fresh isolated database and run `ops/database_roles.sql` as the DBA before creating separately managed migration/runtime/backup LOGIN identities.
- Use the migration login only for migrations after `SET ROLE sam2_migration`; use the restricted runtime login for application services and the backup login for logical backup.
- Do not transfer ownership of an existing database by applying the fresh-database bootstrap script without a separately reviewed ownership plan.
- Confirm runtime has no superuser, database CREATE, schema CREATE, migration membership or object ownership.
- Keep the source registry empty for the baseline host rehearsal. A zero-source scheduler/worker test must not create synthetic external URLs or trigger network requests.
- Use separate disposable fixture databases/endpoints for parser and worker integration tests. The live staging database remains isolated from public source URLs until a source-specific pilot is approved.
- Rehearse backup and restore into a separate disposable database. Record row counts and content digests for the core tables covered by the CI workflow, and explicitly list any tables not covered.

### 15.3 Evidence gap identified by repository review

Repository inspection confirms the Stage 52 preflight's fixed check set and the presence of seven systemd templates (scheduler, worker, reviewer API, backup service/timer, metrics service/timer). The preflight is intentionally narrower than the complete unit inventory. The staging operator must therefore maintain a separate per-unit installation, enablement, start/stop, restart and log-review record. No host evidence has been supplied by this repository review.
