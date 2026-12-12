-- SAM-2 database smoke test 0021: dedicated metrics role permissions
BEGIN;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_roles
    WHERE rolname='sam2_metrics' AND rolcanlogin=false AND rolsuper=false
  ) THEN
    RAISE EXCEPTION 'sam2_metrics must be a NOLOGIN non-superuser role';
  END IF;
  IF NOT has_database_privilege('sam2_metrics',current_database(),'CONNECT')
     OR NOT has_schema_privilege('sam2_metrics','public','USAGE') THEN
    RAISE EXCEPTION 'sam2_metrics is missing database/schema access';
  END IF;
  IF has_database_privilege('sam2_metrics',current_database(),'CREATE')
     OR has_schema_privilege('sam2_metrics','public','CREATE') THEN
    RAISE EXCEPTION 'sam2_metrics must not create databases or schema objects';
  END IF;
  IF NOT has_table_privilege('sam2_metrics','public.source_collection_active_endpoint_failure_counts','SELECT')
     OR NOT has_table_privilege('sam2_metrics','public.source_collection_failure_metrics','SELECT')
     OR NOT has_table_privilege('sam2_metrics','public.source_collection_queue_metrics','SELECT') THEN
    RAISE EXCEPTION 'sam2_metrics is missing approved health-view SELECT';
  END IF;
  IF has_table_privilege('sam2_metrics','public.source_collection_health','SELECT')
     OR has_table_privilege('sam2_metrics','public.sources','SELECT')
     OR has_table_privilege('sam2_metrics','public.source_runs','SELECT')
     OR has_table_privilege('sam2_metrics','public.reviewer_users','SELECT') THEN
    RAISE EXCEPTION 'sam2_metrics must not read base/source/reviewer tables directly';
  END IF;
  IF has_table_privilege('sam2_metrics','public.source_runs','INSERT')
     OR has_table_privilege('sam2_metrics','public.source_runs','UPDATE')
     OR has_table_privilege('sam2_metrics','public.source_runs','DELETE') THEN
    RAISE EXCEPTION 'sam2_metrics must not perform application DML';
  END IF;
  IF has_function_privilege('sam2_metrics','public.sync_operational_alerts(jsonb)','EXECUTE') THEN
    RAISE EXCEPTION 'sam2_metrics must not execute application functions';
  END IF;
  IF pg_has_role('sam2_metrics','sam2_runtime','MEMBER')
     OR pg_has_role('sam2_metrics','sam2_backup','MEMBER') THEN
    RAISE EXCEPTION 'sam2_metrics must not inherit runtime or backup privileges';
  END IF;
END;
$$;

ROLLBACK;
