"""PostgreSQL gateway. Transactional invariants live in SQL functions."""


class RunNotEligible(RuntimeError):
    """The worker no longer owns an eligible run or endpoint revision."""

from contextlib import contextmanager
from typing import Iterator, Any


@contextmanager
def connection(database_url: str) -> Iterator[Any]:
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError("Install the runtime with: pip install -e .") from exc
    with psycopg.connect(database_url, connect_timeout=10) as conn:
        yield conn


def _scalar(database_url: str, sql: str, params: tuple = ()) -> Any:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
        return row[0] if row else None


def enqueue_due(database_url: str, batch_size: int, jitter_seconds: int) -> int:
    return int(_scalar(database_url, "SELECT enqueue_due_source_runs(%s, %s)",
                       (batch_size, jitter_seconds)))


def recover_expired_leases(database_url: str, limit: int = 100) -> int:
    return int(_scalar(database_url, "SELECT recover_expired_source_run_leases(%s)",
                       (limit,)))


def process_retries(database_url: str, limit: int = 100, max_attempts: int = 5,
                    base_delay_seconds: int = 30, max_delay_seconds: int = 3600) -> int:
    return int(_scalar(
        database_url,
        "SELECT process_source_run_retries(%s, %s, %s, %s)",
        (limit, max_attempts, base_delay_seconds, max_delay_seconds),
    ))


def claim_one(database_url: str, worker_id: str, lease_seconds: int) -> dict | None:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM claim_source_run(%s, %s)", (worker_id, lease_seconds))
        row = cur.fetchone()
        if row is None:
            return None
        return dict(zip([d.name for d in cur.description], row))


def renew_lease(database_url: str, run_id: str, worker_id: str, lease_seconds: int) -> bool:
    return bool(_scalar(database_url, "SELECT renew_source_run_lease(%s, %s, %s)",
                        (run_id, worker_id, lease_seconds)))


def cancellation_requested(database_url: str, run_id: str, worker_id: str) -> bool:
    return bool(_scalar(database_url, "SELECT source_run_cancellation_requested(%s, %s)",
                        (run_id, worker_id)))


def finish_run(database_url: str, run_id: str, worker_id: str, outcome: str,
               failure_class: str | None = None, safe_error: str | None = None,
               discovered: int = 0, captured: int = 0, failed: int = 0,
               checkpoint: dict | None = None) -> bool:
    import json
    return bool(_scalar(
        database_url,
        "SELECT finish_source_run(%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
        (run_id, worker_id, outcome, failure_class, discovered, captured, failed,
         safe_error, json.dumps(checkpoint or {})),
    ))


def sync_operational_alert_state(database_url: str, alerts: list[dict]) -> int:
    """Persist safe alert lifecycle state; external notification delivery is separate."""
    import json
    return int(_scalar(
        database_url,
        "SELECT sync_operational_alerts(%s::jsonb)",
        (json.dumps(alerts, ensure_ascii=False),),
    ))

def get_endpoint_validators(database_url: str, endpoint_id: str, config_revision: int) -> tuple[str | None, str | None]:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT etag, last_modified FROM source_endpoints WHERE id=%s AND config_revision=%s",
            (endpoint_id, config_revision),
        )
        row = cur.fetchone()
        if row is None:
            raise RunNotEligible("Endpoint configuration revision is no longer current")
        return row[0], row[1]


def save_endpoint_validators(database_url: str, endpoint_id: str, config_revision: int,
                             run_id: str, worker_id: str,
                             etag: str | None, last_modified: str | None) -> bool:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT r.id FROM source_runs r
               JOIN source_endpoints e ON e.id=r.endpoint_id AND e.source_id=r.source_id
               JOIN sources s ON s.id=e.source_id
               WHERE r.id=%s AND r.endpoint_id=%s AND r.status='running'
                 AND r.lease_owner=%s AND r.lease_expires_at > clock_timestamp()
                 AND r.cancel_requested_at IS NULL
                 AND e.config_revision=%s AND e.lifecycle_state='active'
                 AND e.enabled=true AND e.operational_hold=false
                 AND s.status='active'
                 AND endpoint_has_clear_governance(e.source_id,e.id)
                 AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
               FOR UPDATE OF r,e,s""",
            (run_id, endpoint_id, worker_id, config_revision),
        )
        if cur.fetchone() is None:
            return False
        cur.execute(
            """UPDATE source_endpoints
               SET etag=COALESCE(%s,etag), last_modified=COALESCE(%s,last_modified),
                   updated_at=now()
               WHERE id=%s AND config_revision=%s""",
            (etag[:1024] if etag else None, last_modified[:256] if last_modified else None,
             endpoint_id, config_revision),
        )
        return cur.rowcount == 1


def persist_observation(database_url: str, *, source_id: str, run_id: str,
                        worker_id: str, endpoint_id: str, config_revision: int,
                        observed_url: str, http_status: int, content_type: str | None,
                        fingerprint: str, parser_version: str, payload: dict) -> tuple[str, bool] | None:
    """Persist only while this worker still owns a valid, currently eligible run."""
    import json
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT r.id FROM source_runs r
               JOIN source_endpoints e ON e.id=r.endpoint_id AND e.source_id=r.source_id
               JOIN sources s ON s.id=e.source_id
               WHERE r.id=%s AND r.source_id=%s AND r.endpoint_id=%s
                 AND r.status='running' AND r.lease_owner=%s
                 AND r.lease_expires_at > clock_timestamp()
                 AND r.cancel_requested_at IS NULL
                 AND e.config_revision=%s AND e.lifecycle_state='active'
                 AND e.enabled=true AND e.operational_hold=false
                 AND s.status='active'
                 AND endpoint_has_clear_governance(e.source_id,e.id)
                 AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
               FOR SHARE OF r,e,s""",
            (run_id, source_id, endpoint_id, worker_id, config_revision),
        )
        if cur.fetchone() is None:
            raise RunNotEligible("Run lease or endpoint eligibility changed before persistence")
        cur.execute(
            """INSERT INTO source_observations(
                   source_id, source_run_id, observed_url, canonical_url, retrieved_at,
                   http_status, content_type, content_fingerprint, parser_version,
                   extracted_payload, processing_status
               ) VALUES (%s,%s,%s,%s,now(),%s,%s,%s,%s,%s::jsonb,'captured')
               ON CONFLICT (source_id, content_fingerprint) DO NOTHING
               RETURNING id""",
            (source_id, run_id, observed_url, observed_url, http_status, content_type,
             fingerprint, parser_version, json.dumps(payload, ensure_ascii=False)),
        )
        row = cur.fetchone()
        if row:
            return str(row[0]), True
        cur.execute(
            "SELECT id FROM source_observations WHERE source_id=%s AND content_fingerprint=%s",
            (source_id, fingerprint),
        )
        existing = cur.fetchone()
        return (str(existing[0]), False) if existing else None
