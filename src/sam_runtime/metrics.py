"""Read-only Prometheus text exposition for SAM-2 operational health."""
from __future__ import annotations

import math
import os
import sys

from .health import collect_metrics_health_from_environment


_HEALTH_STATES = {"ok", "degraded"}
_BACKUP_STATES = {"ok", "missing", "invalid", "not_configured"}
_STORAGE_STATES = {
    "ok", "low_space", "low_inodes", "low_space_and_inodes",
    "unavailable", "invalid", "missing", "not_configured",
}
_DEGRADATION_REASONS = {
    "expired_leases", "queue_age", "repeated_endpoint_failures",
    "collection_security_failures", "backup_missing", "backup_stale",
    "backup_integrity_failure", "backup_storage_low_space",
    "backup_storage_low_inodes", "backup_storage_unavailable",
    "backup_storage_invalid",
}


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0.0
    numeric = float(value)
    if not math.isfinite(numeric):
        return 0.0
    return max(0.0, numeric)


def _format_number(value: object) -> str:
    numeric = _number(value)
    if numeric.is_integer():
        return str(int(numeric))
    return format(numeric, ".6g")


def render_prometheus(snapshot: dict) -> str:
    """Render bounded-cardinality metrics; never include user-controlled labels."""
    lines: list[str] = []

    def gauge(name: str, help_text: str, value: object) -> None:
        lines.append(f"# HELP {name} {help_text}")
        lines.append(f"# TYPE {name} gauge")
        lines.append(f"{name} {_format_number(value)}")

    def state_metric(name: str, help_text: str, state: str, allowed: set[str]) -> None:
        if state not in allowed:
            state = "invalid"
        lines.append(f"# HELP {name} {help_text}")
        lines.append(f"# TYPE {name} gauge")
        lines.append(f'{name}{{state="{state}"}} 1')

    status = snapshot.get("status", "degraded")
    if status not in _HEALTH_STATES:
        status = "degraded"
    gauge("sam2_health_healthy", "Whether the SAM-2 operational snapshot is healthy.", int(status == "ok"))
    state_metric("sam2_health_state", "Current SAM-2 health state.", status, _HEALTH_STATES)

    queue = snapshot.get("queue", {})
    for key, help_text in (
        ("queued_runs", "Number of source runs waiting in the collection queue."),
        ("oldest_queued_age_seconds", "Age in seconds of the oldest queued source run."),
        ("running_runs", "Number of source runs currently executing."),
        ("expired_leases", "Number of source run leases that have expired."),
        ("failures_24h", "Number of source collection failures in the last 24 hours."),
    ):
        gauge(f"sam2_collection_{key}", help_text, queue.get(key, 0))

    gauge(
        "sam2_collection_degraded_active_endpoints",
        "Number of active source endpoints over the repeated-failure threshold.",
        snapshot.get("degraded_active_endpoints", 0),
    )
    gauge(
        "sam2_collection_security_failures_24h",
        "Count of security-classified collection failures in the last 24 hours.",
        snapshot.get("security_failures_24h", 0),
    )

    backup = snapshot.get("backup", {})
    backup_state = backup.get("status", "not_configured")
    state_metric("sam2_backup_state", "Latest managed backup verification state.", backup_state, _BACKUP_STATES)
    gauge("sam2_backup_present", "Whether a managed backup archive is present.", int(backup_state in {"ok", "invalid"}))
    gauge("sam2_backup_integrity_valid", "Whether the latest backup manifest and archive integrity checks pass.", int(backup_state == "ok"))
    gauge("sam2_backup_age_seconds", "Age in seconds of the latest verified backup.", backup.get("age_seconds", 0))
    gauge("sam2_backup_size_bytes", "Size in bytes of the latest verified backup archive.", backup.get("size_bytes", 0))

    storage = snapshot.get("backup_storage", {})
    storage_state = storage.get("status", "not_configured")
    state_metric("sam2_backup_storage_state", "Backup filesystem capacity inspection state.", storage_state, _STORAGE_STATES)
    if storage_state in {"ok", "low_space", "low_inodes", "low_space_and_inodes"}:
        gauge("sam2_backup_storage_free_bytes", "Available bytes on the backup filesystem.", storage.get("free_bytes", 0))
        gauge("sam2_backup_storage_free_percent", "Available percentage on the backup filesystem.", storage.get("free_percent", 0))
        if storage.get("free_inodes_percent") is not None:
            gauge("sam2_backup_storage_free_inodes_percent", "Available inode percentage on the backup filesystem.", storage["free_inodes_percent"])

    reasons = sorted(set(snapshot.get("degradation_reasons", [])) & _DEGRADATION_REASONS)
    lines.append("# HELP sam2_health_degradation_reason Whether a fixed operational degradation reason is active.")
    lines.append("# TYPE sam2_health_degradation_reason gauge")
    for reason in reasons:
        lines.append(f'sam2_health_degradation_reason{{reason="{reason}"}} 1')
    return "\n".join(lines) + "\n"


def main() -> None:
    if not os.environ.get("SAM_METRICS_DATABASE_URL", "").strip():
        print("sam2-metrics: SAM_METRICS_DATABASE_URL is required", file=sys.stderr)
        raise SystemExit(2)
    try:
        snapshot = collect_metrics_health_from_environment()
        output = render_prometheus(snapshot)
    except Exception:
        print("sam2-metrics: operational metrics are unavailable", file=sys.stderr)
        raise SystemExit(2)
    sys.stdout.write(output)


if __name__ == "__main__":
    main()
