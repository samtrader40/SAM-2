-- SAM-2 migration 0015: collection health and operational metric views
BEGIN;

CREATE OR REPLACE VIEW source_collection_health
WITH (security_barrier=true) AS
SELECT
  e.id AS endpoint_id,
  e.source_id,
  e.endpoint_key,
  e.lifecycle_state,
  e.enabled,
  e.operational_hold,
  e.consecutive_failures,
  e.last_attempt_at,
  e.last_success_at,
  e.next_due_at,
  e.next_request_at,
  COUNT(r.id) FILTER (
    WHERE r.created_at >= now() - interval '24 hours'
  )::bigint AS runs_24h,
  COUNT(r.id) FILTER (
    WHERE r.status='succeeded' AND r.finished_at >= now() - interval '24 hours'
  )::bigint AS successes_24h,
  COUNT(r.id) FILTER (
    WHERE r.status='failed' AND r.finished_at >= now() - interval '24 hours'
  )::bigint AS failures_24h,
  MAX(r.finished_at) AS last_run_finished_at,
  AVG(EXTRACT(EPOCH FROM (r.finished_at-r.started_at))) FILTER (
    WHERE r.finished_at >= now() - interval '24 hours'
      AND r.started_at IS NOT NULL
      AND r.finished_at IS NOT NULL
  ) AS avg_run_duration_seconds_24h
FROM source_endpoints e
LEFT JOIN source_runs r ON r.endpoint_id=e.id
GROUP BY e.id;

CREATE OR REPLACE VIEW source_collection_failure_metrics
WITH (security_barrier=true) AS
SELECT
  failure_class,
  COUNT(*)::bigint AS failures_24h,
  MAX(finished_at) AS last_occurrence_at
FROM source_runs
WHERE status='failed'
  AND finished_at >= now() - interval '24 hours'
GROUP BY failure_class;

CREATE OR REPLACE VIEW source_collection_queue_metrics
WITH (security_barrier=true) AS
SELECT
  COUNT(*) FILTER (WHERE status='queued')::bigint AS queued_runs,
  COALESCE(MAX(now()-created_at) FILTER (WHERE status='queued'), interval '0') AS oldest_queued_age,
  COUNT(*) FILTER (WHERE status='running')::bigint AS running_runs,
  COUNT(*) FILTER (
    WHERE status='running' AND lease_expires_at < now()
  )::bigint AS expired_leases,
  COUNT(*) FILTER (
    WHERE status='failed' AND finished_at >= now() - interval '24 hours'
  )::bigint AS failures_24h
FROM source_runs;

COMMENT ON VIEW source_collection_health IS
  'Per-endpoint collection freshness, run counts, duration, and control state; contains no source URLs.';
COMMENT ON VIEW source_collection_failure_metrics IS
  'Twenty-four-hour failed-run counts grouped by safe failure class.';
COMMENT ON VIEW source_collection_queue_metrics IS
  'Queue depth, oldest queued age, active runs, expired leases, and recent failures.';

COMMIT;
