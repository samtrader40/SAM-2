# Atomic Prometheus Textfile Output

## Scope and safety boundary

Stage 50 adds `sam2-metrics-file`, an optional one-shot writer that collects the same read-only snapshot as `sam2-metrics` and atomically replaces a local Prometheus textfile.

This is intended for a host-managed Node Exporter textfile collector. It does not install Node Exporter, create a timer, change file ownership, open a network port, contact an external service, mutate operational alert state, or enable source collection/Telegram publishing.

## Usage

Set `SAM_METRICS_DATABASE_URL` to a dedicated login in the `sam2_metrics` read-only group role, plus the same health/backup environment variables used by `sam2-metrics`. Then run:

~~~bash
sam2-metrics-file --output /var/lib/node_exporter/textfile_collector/sam2.prom
~~~

Or set `SAM_METRICS_OUTPUT_FILE` and run `sam2-metrics-file` without an argument. The parent directory must already exist and be writable by the service account. The command does not create directories or choose a collector path automatically.

## Atomic write guarantees

- Render the complete metrics snapshot in memory before touching the destination.
- Create a unique temporary file in the destination directory, preventing cross-filesystem rename behavior.
- Write UTF-8 metrics, flush, and fsync the temporary file.
- Set file mode to `0640`.
- Reject an existing symbolic-link destination and non-regular target.
- Replace the destination with an atomic same-directory rename.
- Fsync the parent directory after replacement.
- Remove the temporary file on failure.

If rendering or writing fails before replacement, the previous complete metrics file remains intact. The writer never follows an output symlink. It caps output at 4 MiB and rejects empty or NUL-containing content.

The process runs with the invoking user's ownership; group ownership must be provisioned by the operator. Use a dedicated service account and a directory readable by the Node Exporter process. Do not make the metrics file world-writable.

## Scheduling and collector integration

Optional hardened systemd service and hourly timer templates are provided in `ops/systemd/sam2-metrics.service` and `ops/systemd/sam2-metrics.timer`; they are not installed or enabled. The operator must review their paths and service identity, choose a cadence based on database load and backup archive hashing cost, provision the output directory and group access, configure Node Exporter's textfile collector directory, and ensure the exporter can read the file. Avoid overlapping jobs; use a single timer or scheduler with a bounded runtime.

The existing `sam2-metrics` stdout command remains available for shell pipelines and manual checks. `sam2-metrics-file` is the safer option when the result is consumed as a persistent textfile.

## Verification

Unit tests cover atomic replacement, file mode, symlink rejection, non-regular destinations, missing directories, size/NUL validation, cleanup, and preservation of the previous complete file when a write fails. Runtime CI continues to validate Python 3.11/3.12, Prometheus rules, and PostgreSQL integration.

## Remaining operator gates

- Approve the Node Exporter textfile directory and ownership/group permissions.
- Configure and test a non-overlapping local schedule.
- Confirm the scrape target and textfile collector are restricted to the intended host/network boundary.
- Approve retention and rotation for any local metrics files.
- Configure Alertmanager separately only if external alert delivery is approved.

No timer is enabled, no network listener is added, and no external notification is sent.
