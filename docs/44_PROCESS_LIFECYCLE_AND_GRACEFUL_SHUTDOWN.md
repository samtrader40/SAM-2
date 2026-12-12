# Process Lifecycle & Graceful Shutdown

## Scope and safety boundary

Stage 44 makes scheduler and worker shutdown cooperative, bounds the worker's network attempt duration, and supplies hardened systemd unit templates for an operator-controlled staging host.

This is a deployment *template*, not a deployment. No service is installed or started by CI; no internet listener, external reverse proxy, production source, notification destination, or Telegram publisher is enabled.

## Cooperative shutdown behavior

The scheduler and worker share `sam_runtime.lifecycle.ShutdownController`:

- SIGTERM and SIGINT set a one-way shutdown event.
- The scheduler completes its current bounded database cycle, then stops. Its idle wait is interruptible; it does not begin another cycle after shutdown.
- The worker stops claiming new work as soon as shutdown is requested.
- If shutdown arrives after a run is claimed but before collection completes, the worker finishes that attempt as a retryable `transient_network` failure with a fixed safe message. The immutable run history remains; the normal retry manager may create a new attempt.
- The worker passes the shutdown event into the bounded transport. The transport checks it before DNS resolution, connection attempts, response processing, and between body reads. A currently blocking socket operation is bounded by the configured fetch deadline.
- A completed persistence operation is finalized as succeeded; shutdown does not undo a committed observation.

## Bounded execution and timeout relationship

`SAM_WORKER_MAX_FETCH_SECONDS` defaults to 30 and is validated between 1 and 300 seconds. The actual request deadline is the minimum of:

1. The endpoint's configured timeout.
2. The worker lease minus ten seconds.
3. `SAM_WORKER_MAX_FETCH_SECONDS`.

The systemd worker template sets the maximum fetch deadline to 30 seconds and `TimeoutStopSec=60`. The extra stop budget allows bounded database finalization and process cleanup after a fetch is interrupted or its deadline expires. If an operator raises the fetch maximum, the systemd stop timeout must be raised accordingly and tested before rollout.

The transport's DNS, connection, response, and body limits remain in force. This stage does not add an unbounded background heartbeat or permit a run to persist after lease loss.

## systemd templates

Files:

- `ops/systemd/sam2-scheduler.service`
- `ops/systemd/sam2-worker.service`
- `ops/systemd/sam2-review-api.service`

The templates define separate Unix identities, restart-on-failure, SIGTERM shutdown, bounded stop windows, restrictive filesystem/kernel settings, private temporary/device namespaces, address-family restrictions, file-descriptor/task caps, and per-service CPU/memory ceilings.

The reviewer API template binds only to `127.0.0.1:8080`. A TLS reverse proxy is not provided or configured here. Do not change the bind address to a public interface. If a proxy is later approved, its TLS, host allowlist, trusted-proxy addresses, and firewall policy must be reviewed as a separate deployment change.

### Operator preparation (not executed by this stage)

1. Create a dedicated `sam2` Unix user and group.
2. Install the package into `/opt/sam2/venv` and deploy a reviewed release into `/opt/sam2/current`.
3. Create `/etc/sam2/runtime.env` owned by root and readable only by root and the `sam2` service group as required by the host's secret policy. It must contain the restricted runtime database URL, not the migration credential.
4. Confirm the database login is a member of `sam2_runtime`, has no schema ownership or DDL privilege, and has only required application access.
5. Review and adapt CPU/memory/task/file limits for the host's actual capacity.
6. Copy only the approved service templates into `/etc/systemd/system/`, run `systemd-analyze verify` against them, then inspect the effective unit with `systemctl cat` and `systemctl show`.
7. Start services manually only after a separate staging deployment approval. Confirm logs, process identity, database identity, restart behavior, and clean SIGTERM exit before any source onboarding.

Example validation commands:

~~~bash
systemd-analyze verify ops/systemd/sam2-scheduler.service ops/systemd/sam2-worker.service ops/systemd/sam2-review-api.service
systemd-analyze security ops/systemd/sam2-scheduler.service
systemd-analyze security ops/systemd/sam2-worker.service
systemd-analyze security ops/systemd/sam2-review-api.service
~~~

Do not copy production credentials into the repository, CI, or example files.

## CI acceptance

- Python 3.11 and 3.12 unit tests cover signal registration, interruptible waits, no new claims after shutdown, retryable handling of an interrupted claimed run, fetch deadline capping, and cancellation before DNS/network activity.
- PostgreSQL 16 integration tests continue to run as the least-privilege runtime role.
- Existing SQL smoke tests and backup/restore regression remain required.
- systemd templates are statically inspected and parsed in CI where systemd tooling is available; CI does not install or start them.

## Remaining production gates

- A real isolated staging host and service-account setup.
- Measured memory/CPU sizing and a load test for the selected host.
- A live operator-led SIGTERM/restart rehearsal with an in-flight synthetic run.
- A host-level backup retention policy and documented RPO/RTO plus a restore drill.
- Approved TLS proxy, DNS, firewall, and public exposure design if remote reviewer access is required.
- Approved source-by-source governance and operational ownership.

No live source collection, external alert delivery, or Telegram publishing is enabled by this stage.


Stage 45 adds a separately supervised one-shot backup service and daily timer template. The backup job uses a read-only database identity and stores a verified archive plus SHA-256 manifest; it is not installed or enabled automatically. See [Backup Operations and Recovery Evidence](45_BACKUP_OPERATIONS_AND_RECOVERY_EVIDENCE.md).
