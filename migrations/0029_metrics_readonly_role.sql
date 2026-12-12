-- SAM-2 migration 0029: restrict operational metrics access to approved views.
BEGIN;

GRANT SELECT ON
  source_collection_health,
  source_collection_failure_metrics,
  source_collection_queue_metrics
TO sam2_metrics;

COMMENT ON ROLE sam2_metrics IS
  'NOLOGIN read-only group role for SAM-2 operational metrics; SELECT on approved health views only.';

COMMIT;
