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

REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO sam2_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT EXECUTE ON FUNCTIONS TO sam2_runtime;

GRANT SELECT ON
  source_collection_active_endpoint_failure_counts,
  source_collection_failure_metrics,
  source_collection_queue_metrics
TO sam2_metrics;

COMMIT;
