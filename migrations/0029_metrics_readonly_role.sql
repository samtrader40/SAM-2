-- SAM-2 migration 0029: restrict operational metrics access to narrow aggregate views.
BEGIN;

CREATE OR REPLACE VIEW source_collection_active_endpoint_failure_counts
WITH (security_barrier=true) AS
SELECT consecutive_failures, COUNT(*)::bigint AS active_endpoint_count
FROM source_endpoints
WHERE enabled=true AND lifecycle_state='active'
GROUP BY consecutive_failures;

COMMENT ON VIEW source_collection_active_endpoint_failure_counts IS
  'Aggregate counts of active endpoints by consecutive failure count; exposes no endpoint identifiers or source metadata.';

GRANT SELECT ON
  source_collection_active_endpoint_failure_counts,
  source_collection_failure_metrics,
  source_collection_queue_metrics
TO sam2_metrics;

COMMENT ON ROLE sam2_metrics IS
  'NOLOGIN read-only group role for SAM-2 operational metrics; SELECT on approved aggregate health views only.';

COMMIT;
