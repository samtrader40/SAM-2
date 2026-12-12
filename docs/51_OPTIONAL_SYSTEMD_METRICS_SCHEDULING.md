# Optional systemd Scheduling for Local Metrics

## Scope

Stage 51 provides two optional systemd templates:

- `ops/systemd/sam2-metrics.service`: hardened oneshot service that runs `sam2-metrics-file`.
- `ops/systemd/sam2-metrics.timer`: hourly schedule with persistent catch-up and up to five minutes of randomized delay.

Neither unit is installed, enabled, started, or activated by CI. The templates do not configure Node Exporter, Prometheus scrape jobs, Alertmanager, or external notification delivery.

## Runtime assumptions

The template assumes the operator provisions:

- A `sam2` service account and the `sam2` supplementary group.
- A `node-exporter` group shared with the local Node Exporter process.
- `/etc/sam2/runtime.env` readable by the service account, containing `SAM_DATABASE_URL` and any backup/health overrides.
- The application virtual environment at `/opt/sam2/venv` and release working directory `/opt/sam2/current`.
- The backup directory at `/var/lib/sam2/backups` or an adjusted `ReadOnlyPaths` matching `SAM_BACKUP_DIR`.
- The textfile collector directory `/var/lib/node_exporter/textfile_collector`.

Example directory provisioning (adapt ownership and paths to the host):

~~~bash
sudo install -d -o sam2 -g node-exporter -m 2770 /var/lib/node_exporter/textfile_collector
~~~

The service runs as `sam2:node-exporter` with supplementary group `sam2`, writes the metrics file with mode `0640`, and limits writable filesystem access to the textfile collector directory. The Node Exporter process must be able to read that file through the `node-exporter` group.

## Security controls

The oneshot service uses `NoNewPrivileges`, private temporary/devices, strict system/home/kernel protections, restricted address families, resource limits, a ten-minute start timeout, read-only backup access, and one explicit writable textfile directory. It does not restart continuously; the timer is responsible for the next attempt.

The timer runs hourly with `Persistent=true` and `RandomizedDelaySec=5m`. The interval is intentionally conservative because the health snapshot hashes the latest backup archive; increase the interval or timeout if measured archive size and storage throughput require it.

## Installation is an operator action

After reviewing paths, account/group ownership, environment file permissions, and the Node Exporter textfile collector configuration, an operator may copy the templates to `/etc/systemd/system/`, run `systemctl daemon-reload`, inspect the units, and enable the timer. This repository does not perform those actions.

Do not enable the timer until the target directory exists, the group relationship is verified, and a manual `sam2-metrics-file` write/read test succeeds. Check `systemctl status sam2-metrics.timer` and `journalctl -u sam2-metrics.service` after operator activation.

## Verification

CI parses both units and asserts the oneshot type, service identity, group permissions, output path, filesystem access boundaries, hardening directives, hourly cadence, persistence, and randomized delay. CI does not run systemd, install the units, or enable the timer.

No network listener, external notification, source collection, or Telegram publishing is enabled.


## Read-only deployment preflight (Stage 52)

Before enabling the timer, operators can run `sam2-preflight-metrics` to check service identities, environment-file permissions, backup and textfile directories, writer executable, installed systemd units, unit syntax, and read-only PostgreSQL connectivity. The command does not change systemd state or files. See [Read-only Metrics Deployment Preflight](52_READ_ONLY_METRICS_DEPLOYMENT_PREFLIGHT.md).
