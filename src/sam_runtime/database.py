"""Small PostgreSQL gateway; SQL functions own transactional invariants."""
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

def enqueue_due(database_url: str, batch_size: int, jitter_seconds: int) -> int:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT enqueue_due_source_runs(%s, %s)", (batch_size, jitter_seconds))
        return int(cur.fetchone()[0])

def claim_one(database_url: str, worker_id: str, lease_seconds: int) -> dict | None:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM claim_source_run(%s, %s)", (worker_id, lease_seconds))
        row = cur.fetchone()
        if row is None:
            return None
        return dict(zip([d.name for d in cur.description], row))

def finish_run(database_url: str, run_id: str, worker_id: str, outcome: str,
               failure_class: str | None = None, safe_error: str | None = None) -> bool:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT finish_source_run(%s, %s, %s, %s, 0, 0, 1, %s, '{}'::jsonb)",
            (run_id, worker_id, outcome, failure_class, safe_error),
        )
        return bool(cur.fetchone()[0])
