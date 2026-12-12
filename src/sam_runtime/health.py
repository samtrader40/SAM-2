"""Operational health snapshot and durable alert-state synchronization."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from .backup import inspect_latest_backup
from .database import connection, sync_operational_alert_state


def collect_health(database_url: str, *, max_queue_age_seconds: int = 600,
                   failure_threshold: int = 3, backup_dir: Path | None = None,
                   max_backup_age_seconds: int = 129600) -> dict:
    if max_queue_age_seconds < 1 or failure_threshold < 1 or max_backup_age_seconds < 1:
        raise ValueError("health thresholds must be positive")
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
            """SELECT COUNT(*) FROM source_collection_health
               WHERE enabled=true AND lifecycle_state='active'
                 AND consecutive_failures >= %s""",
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

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "degraded" if reasons else "ok",
        "degradation_reasons": reasons,
        "queue": queue,
        "degraded_active_endpoints": degraded_endpoints,
        "security_failures_24h": security_failures,
        "failure_classes_24h": failures,
        "backup": backup,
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
    }
    queue = snapshot.get("queue", {})
    backup = snapshot.get("backup", {})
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
    return [
        {"key": reason, "severity": severity_by_reason[reason], "payload": payload}
        for reason in sorted(set(snapshot.get("degradation_reasons", [])))
        if reason in severity_by_reason
    ]


def main() -> None:
    database_url = os.environ.get("SAM_DATABASE_URL", "").strip()
    if not database_url:
        print(json.dumps({"status": "unavailable", "error": "SAM_DATABASE_URL_missing"}))
        raise SystemExit(2)
    try:
        max_age = int(os.getenv("SAM_HEALTH_MAX_QUEUE_AGE_SECONDS", "600"))
        failure_threshold = int(os.getenv("SAM_HEALTH_FAILURE_THRESHOLD", "3"))
        backup_max_age = int(os.getenv("SAM_HEALTH_MAX_BACKUP_AGE_SECONDS", "129600"))
        backup_dir = Path(os.getenv("SAM_BACKUP_DIR", "/var/lib/sam2/backups"))
        payload = collect_health(
            database_url, max_queue_age_seconds=max_age,
            failure_threshold=failure_threshold, backup_dir=backup_dir,
            max_backup_age_seconds=backup_max_age,
        )
        sync_operational_alert_state(database_url, build_operational_alerts(payload))
    except Exception:
        print(json.dumps({"status": "unavailable", "error": "health_query_failed"}))
        raise SystemExit(2)
    print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(1 if payload["status"] == "degraded" else 0)


if __name__ == "__main__":
    main()
