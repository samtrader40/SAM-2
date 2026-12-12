# Read-only Metrics Deployment Preflight

## Purpose

Stage 52 adds `sam2-preflight-metrics`, a read-only host readiness command for the optional local metrics textfile service and timer. It checks whether required files, identities, permissions, runtime executable, installed systemd units, and PostgreSQL connectivity are ready before an operator enables the timer.

The command never installs, enables, starts, stops, reloads, or modifies systemd units. It does not create directories, change permissions, write metrics, mutate alert state, or activate source collection/Telegram publishing.

## Checks performed

| Check | Requirement |
|---|---|
| Runtime environment file | Exists as a regular non-symlink file, owned by root or `sam2`, with no group/world permissions |
| Service identities | `sam2`, `sam2` group, and `node-exporter` group exist |
| Backup directory | Existing non-symlink directory with read/search access available to the `sam2` service identity |
| Metrics textfile directory | Existing non-symlink directory owned by `sam2:node-exporter`, with owner/group write and search permissions |
| Existing metrics file | If present, it is a regular non-symlink file, group-owned by `node-exporter`, with exact mode `0640` |
| Metrics writer executable | `sam2-metrics-file` exists and is executable in the configured virtual environment |
| systemd units | Both `sam2-metrics.service` and `sam2-metrics.timer` are installed in the configured unit directory |
| systemd validation | `systemd-analyze verify` succeeds for the installed units |
| PostgreSQL connectivity | A short-timeout connection using `SAM_DATABASE_URL` can execute read-only `SELECT 1` |

The report contains only fixed check names and pass/fail states. It never prints file paths, database URLs, usernames, group names, environment contents, or raw operating-system/systemd errors.

## Configuration

The command uses these environment settings:

- `SAM_PREFLIGHT_ENV_FILE` (default `/etc/sam2/runtime.env`)
- `SAM_BACKUP_DIR` (default `/var/lib/sam2/backups`)
- `SAM_METRICS_OUTPUT_FILE` (default `/var/lib/node_exporter/textfile_collector/sam2.prom`)
- `SAM2_VENV` (default `/opt/sam2/venv`)
- `SAM_PREFLIGHT_SYSTEMD_DIR` (default `/etc/systemd/system`)
- `SAM_PREFLIGHT_SYSTEMD_ANALYZE` (default `systemd-analyze`)
- `SAM_DATABASE_URL` must be present in the process environment for the read-only database connectivity check.

Run it from a restricted operator shell where `SAM_DATABASE_URL` is already securely available:

~~~bash
sam2-preflight-metrics
~~~

Do not put database credentials directly in shell command arguments or shell history.

## Exit behavior

- `0`: all readiness checks passed; the host is eligible for operator review.
- `1`: one or more checks failed; the report lists fixed check identifiers only.
- `2`: the preflight itself could not complete.

A `ready` result is not authorization to enable the timer. It only confirms the checks implemented here. The operator must still review the deployment paths, account/group relationships, Node Exporter configuration, scrape boundary, alert routing, and backup policy.

## Verification

Unit tests use temporary directories and synthetic identity/database/systemd results. They cover ready and blocked states, environment-file permission failures, symlink output rejection, safe report content, and exit codes. The command itself is not run against a production host in CI.

## Safety boundary

This is an advisory, read-only preflight. It does not install or enable the service/timer and does not check or alter their enabled/active state. No live source collection, Telegram publishing, Prometheus server, Alertmanager, or external notification route is enabled.
