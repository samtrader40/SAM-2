"""Operational health snapshot and durable alert-state synchronization."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from .backup import inspect_backup_storage, inspect_latest_backup
from .database import connection, sync_operational_alert_state


def collect_health(database_url: str, *, max_queue_age_seconds: int = 600,
                   failure_threshold: int = 3, backup_dir: Path | None = None,
                   max_backup_age_seconds: int = 129600,
                   min_backup_free_bytes: int = 5 * 1024**3,
                   min_backup_free_percent: float = 10.0,
                   min_backup_free_inodes_percent: float = 5.0) -> dict:
    if max_queue_age_seconds < 1 or failure_threshold < 1 or max_backup_age_seconds < 1:
        raise ValueError("health thresholds must be positive")
    if min_backup_free_bytes < 0 or not 0 <= min_backup_free_percent <= 100 or not 0 <= min_backup_free_inodes_percent <= 100:
        raise ValueError("backup storage thresholds are outside their valid range")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT queued_runs,
                      EXTRACT(EPOCH FROM oldest_queued_age)::double precision,
                      running_runs, expired_leases, failures_24h
               FROM source_collection_queue_metrics"""
        )
        queue_row = cur.fetchone()
        if queue_row is None:
            raise RuntimeError("queue metrics view returned no row")
        queue = {
            "queued_runs": int(queue_row[0]),
            "oldest_queued_age_seconds": float(queue_row[1] or 0),
            "running_runs": int(queue_row[2]),
            "expired_leases": int(queue_row[3]),
            "failures_24h": int(queue_row[4]),
        }

        cur.execute(
            """SELECT COALESCE(SUM(active_endpoint_count),0)
               FROM source_collection_active_endpoint_failure_counts
               WHERE consecutive_failures >= %s""",
            (failure_threshold,),
        )
        degraded_endpoints = int(cur.fetchone()[0])

        cur.execute(
            """SELECT failure_class, failures_24h
               FROM source_collection_failure_metrics
               ORDER BY failures_24h DESC, failure_class"""
        )
        failures = [
            {"failure_class": row[0], "failures_24h": int(row[1])}
            for row in cur.fetchall()
        ]

    security_failures = sum(
        item["failures_24h"] for item in failures
        if item["failure_class"] in {"unsafe_url", "unsafe_destination", "tls_validation", "unsafe_redirect"}
    )
    backup = (inspect_latest_backup(Path(backup_dir)) if backup_dir is not None
              else {"status": "not_configured", "age_seconds": 0, "size_bytes": 0})
    backup_storage = (
        inspect_backup_storage(
            Path(backup_dir), min_free_bytes=min_backup_free_bytes,
            min_free_percent=min_backup_free_percent,
            min_free_inodes_percent=min_backup_free_inodes_percent,
        ) if backup_dir is not None else {
            "status": "not_configured", "free_bytes": 0,
            "free_percent": 0.0, "free_inodes_percent": None,
        }
    )
    reasons = []
    if queue["expired_leases"] > 0:
        reasons.append("expired_leases")
    if queue["oldest_queued_age_seconds"] > max_queue_age_seconds:
        reasons.append("queue_age")
    if degraded_endpoints > 0:
        reasons.append("repeated_endpoint_failures")
    if security_failures > 0:
        reasons.append("collection_security_failures")
    if backup["status"] == "missing":
        reasons.append("backup_missing")
    elif backup["status"] == "invalid":
        reasons.append("backup_integrity_failure")
    elif backup["status"] == "ok" and backup["age_seconds"] > max_backup_age_seconds:
        reasons.append("backup_stale")
    if backup_storage["status"] in {"low_space", "low_space_and_inodes"}:
        reasons.append("backup_storage_low_space")
    if backup_storage["status"] in {"low_inodes", "low_space_and_inodes"}:
        reasons.append("backup_storage_low_inodes")
    if backup_storage["status"] == "unavailable":
        reasons.append("backup_storage_unavailable")
    elif backup_storage["status"] == "invalid":
        reasons.append("backup_storage_invalid")

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "degraded" if reasons else "ok",
        "degradation_reasons": reasons,
        "queue": queue,
        "degraded_active_endpoints": degraded_endpoints,
        "security_failures_24h": security_failures,
        "failure_classes_24h": failures,
        "backup": backup,
        "backup_storage": backup_storage,
    }


def build_operational_alerts(snapshot: dict) -> list[dict]:
    """Map fixed health reasons to safe, destination-neutral alert records."""
    severity_by_reason = {
        "expired_leases": "high",
        "queue_age": "warning",
        "repeated_endpoint_failures": "warning",
        "collection_security_failures": "critical",
        "backup_missing": "critical",
        "backup_stale": "warning",
        "backup_integrity_failure": "critical",
        "backup_storage_low_space": "warning",
        "backup_storage_low_inodes": "warning",
        "backup_storage_unavailable": "critical",
        "backup_storage_invalid": "critical",
    }
    queue = snapshot.get("queue", {})
    backup = snapshot.get("backup", {})
    storage = snapshot.get("backup_storage", {})
    payload = {
        "status": snapshot.get("status"),
        "expired_leases": int(queue.get("expired_leases", 0)),
        "oldest_queued_age_seconds": int(queue.get("oldest_queued_age_seconds", 0)),
        "degraded_active_endpoints": int(snapshot.get("degraded_active_endpoints", 0)),
        "security_failures_24h": int(snapshot.get("security_failures_24h", 0)),
        "backup_age_seconds": int(backup.get("age_seconds", 0)),
        "backup_missing": int(backup.get("status") == "missing"),
        "backup_integrity_failures": int(backup.get("status") == "invalid"),
    }
    if storage.get("status") in {"ok", "low_space", "low_inodes", "low_space_and_inodes"}:
        payload["backup_storage_free_bytes"] = int(storage["free_bytes"])
        payload["backup_storage_free_percent"] = float(storage["free_percent"])
        if storage.get("free_inodes_percent") is not None:
            payload["backup_storage_free_inodes_percent"] = float(storage["free_inodes_percent"])
    return [
        {"key": reason, "severity": severity_by_reason[reason], "payload": payload}
        for reason in sorted(set(snapshot.get("degradation_reasons", [])))
        if reason in severity_by_reason
    ]


def collect_health_from_environment(database_url: str | None = None) -> dict:
    """Collect the configured health snapshot without mutating alert state."""
    database_url = (database_url or os.environ.get("SAM_DATABASE_URL", "")).strip()
    if not database_url:
        raise ValueError("SAM_DATABASE_URL is required")
    max_age = int(os.getenv("SAM_HEALTH_MAX_QUEUE_AGE_SECONDS", "600"))
    failure_threshold = int(os.getenv("SAM_HEALTH_FAILURE_THRESHOLD", "3"))
    backup_max_age = int(os.getenv("SAM_HEALTH_MAX_BACKUP_AGE_SECONDS", "129600"))
    backup_min_free_bytes = int(os.getenv("SAM_HEALTH_MIN_BACKUP_FREE_BYTES", str(5 * 1024**3)))
    backup_min_free_percent = float(os.getenv("SAM_HEALTH_MIN_BACKUP_FREE_PERCENT", "10"))
    backup_min_free_inodes = float(os.getenv("SAM_HEALTH_MIN_BACKUP_FREE_INODES_PERCENT", "5"))
    backup_dir = Path(os.getenv("SAM_BACKUP_DIR", "/var/lib/sam2/backups"))
    return collect_health(
        database_url, max_queue_age_seconds=max_age,
        failure_threshold=failure_threshold, backup_dir=backup_dir,
        max_backup_age_seconds=backup_max_age,
        min_backup_free_bytes=backup_min_free_bytes,
        min_backup_free_percent=backup_min_free_percent,
        min_backup_free_inodes_percent=backup_min_free_inodes,
    )


def collect_metrics_health_from_environment() -> dict:
    """Collect metrics with the dedicated read-only metrics database identity."""
    database_url = os.environ.get("SAM_METRICS_DATABASE_URL", "").strip()
    if not database_url:
        raise ValueError("SAM_METRICS_DATABASE_URL is required")
    return collect_health_from_environment(database_url)


def main() -> None:
    database_url = os.environ.get("SAM_DATABASE_URL", "").strip()
    if not database_url:
        print(json.dumps({"status": "unavailable", "error": "SAM_DATABASE_URL_missing"}))
        raise SystemExit(2)
    try:
        payload = collect_health_from_environment(database_url)
        sync_operational_alert_state(database_url, build_operational_alerts(payload))
    except Exception:
        print(json.dumps({"status": "unavailable", "error": "health_query_failed"}))
        raise SystemExit(2)
    print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(1 if payload["status"] == "degraded" else 0)

if __name__ == "__main__":
    main()
