"""Independent, retryable orchestration for captured opportunity candidates.

This processor never collects sources or publishes content. It discovers only
already-captured observations, claims work with PostgreSQL SKIP LOCKED leases,
and delegates normalization/persistence to the explicit intake service.
"""
from __future__ import annotations

import logging
import os
import socket
from typing import Any
from uuid import uuid4

from sam_runtime.database import connection
from sam_runtime.opportunity_intake import process_opportunity_observation

log = logging.getLogger("sam_runtime.opportunity_processor")
MAX_ATTEMPTS = 5
LEASE_SECONDS = 180
MAX_BACKOFF_SECONDS = 3600


def _discover(database_url: str, limit: int) -> int:
    """Idempotently enqueue captured observations carrying explicit candidates."""
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO opportunity_intake_jobs(observation_id)
               SELECT o.id
               FROM source_observations o
               WHERE o.processing_status IN ('captured','parsed')
                 AND (o.extracted_payload ? 'opportunity_candidates'
                      OR o.extracted_payload ? 'opportunity_candidate')
               ORDER BY o.retrieved_at,o.id
               LIMIT %s
               ON CONFLICT (observation_id) DO NOTHING""",
            (limit,),
        )
        return cur.rowcount


def _recover_expired(database_url: str) -> int:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """UPDATE opportunity_intake_jobs
               SET status=CASE WHEN attempts >= %s THEN 'failed' ELSE 'retry' END,
                   available_at=now(),lease_owner=NULL,lease_expires_at=NULL,
                   last_error_code='lease_expired',updated_at=now()
               WHERE status='processing' AND lease_expires_at <= now()""",
            (MAX_ATTEMPTS,),
        )
        return cur.rowcount


def _claim(database_url: str, worker_id: str) -> dict[str, Any] | None:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """WITH candidate AS (
                 SELECT id FROM opportunity_intake_jobs
                 WHERE status IN ('pending','retry') AND available_at <= now()
                 ORDER BY available_at,created_at
                 FOR UPDATE SKIP LOCKED LIMIT 1
               )
               UPDATE opportunity_intake_jobs j
               SET status='processing',attempts=attempts+1,
                   lease_owner=%s,lease_expires_at=now()+(%s * interval '1 second'),
                   updated_at=now()
               FROM candidate c WHERE j.id=c.id
               RETURNING j.id,j.observation_id,j.attempts""",
            (worker_id, LEASE_SECONDS),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return {"job_id": str(row[0]), "observation_id": str(row[1]), "attempts": row[2]}


def _finish(database_url: str, job_id: str, worker_id: str,
            status: str, error_code: str | None = None,
            retry_delay: int = 0) -> bool:
    if status not in {"completed","partial","skipped","retry","failed"}:
        raise ValueError("Invalid intake job terminal state")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """UPDATE opportunity_intake_jobs
               SET status=%s,available_at=now()+(%s * interval '1 second'),
                   lease_owner=NULL,lease_expires_at=NULL,last_error_code=%s,
                   updated_at=now(),
                   completed_at=CASE WHEN %s IN ('completed','partial','skipped','failed')
                                     THEN now() ELSE NULL END
               WHERE id=%s AND status='processing' AND lease_owner=%s""",
            (status,retry_delay,error_code,status,job_id,worker_id),
        )
        return cur.rowcount == 1


def process_batch(database_url: str, batch_size: int = 25,
                  worker_id: str | None = None) -> dict[str, int]:
    """Discover, claim and process a bounded batch; each observation is isolated."""
    if not 1 <= batch_size <= 250:
        raise ValueError("batch_size must be between 1 and 250")
    owner = worker_id or f"opportunity-intake-{socket.gethostname()}-{uuid4().hex[:8]}"
    discovered = _discover(database_url, batch_size)
    recovered = _recover_expired(database_url)
    counts = {"discovered": discovered, "recovered": recovered,
              "completed": 0, "partial": 0, "skipped": 0, "retried": 0, "failed": 0}
    for _ in range(batch_size):
        job = _claim(database_url, owner)
        if job is None:
            break
        try:
            result = process_opportunity_observation(database_url, job["observation_id"])
            status = result.get("status")
            if status in {"persisted_for_review","processed_candidates"}:
                statuses = [x.get("status") for x in result.get("results", [])]
                if status == "processed_candidates" and not statuses:
                    outcome = "skipped"
                elif status == "persisted_for_review" or "persisted_for_review" in statuses:
                    outcome = "partial" if "rejected" in statuses else "completed"
                else:
                    outcome = "partial"
            elif status in {"not_an_opportunity_candidate","not_eligible","already_rejected"}:
                outcome = "skipped"
            elif status == "rejected":
                outcome = "partial"
            else:
                outcome = "partial"
            _finish(database_url, job["job_id"], owner, outcome)
            counts[outcome] += 1
        except Exception as exc:
            # Persist only a fixed error class, never untrusted exception text.
            attempts = int(job["attempts"])
            terminal = attempts >= MAX_ATTEMPTS
            delay = min(MAX_BACKOFF_SECONDS, 30 * (2 ** max(0, attempts - 1)))
            _finish(database_url, job["job_id"], owner,
                    "failed" if terminal else "retry",
                    error_code=type(exc).__name__[:80], retry_delay=0 if terminal else delay)
            counts["failed" if terminal else "retried"] += 1
            log.exception("opportunity intake job failed; job_id=%s terminal=%s",
                          job["job_id"], terminal)
    return counts


def main() -> None:
    import argparse
    from sam_runtime.config import Settings

    parser = argparse.ArgumentParser(description="Process already-captured opportunity candidates.")
    parser.add_argument("--batch-size", type=int, default=25)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    settings = Settings.from_env()
    print(process_batch(settings.database_url, args.batch_size))


if __name__ == "__main__":
    main()
