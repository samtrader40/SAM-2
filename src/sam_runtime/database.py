"""PostgreSQL gateway. Transactional invariants live in SQL functions."""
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
