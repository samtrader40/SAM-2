"""Verify integration tests run under the least-privilege SAM-2 runtime role."""
import os
import unittest

import psycopg


class DatabaseRoleSeparationTests(unittest.TestCase):
    def test_runtime_identity_has_dml_but_no_ddl_or_superuser_privileges(self):
        dsn = os.environ["SAM_DATABASE_URL"]
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT current_user, r.rolsuper,
                          has_database_privilege(current_user,current_database(),'CREATE'),
                          has_schema_privilege(current_user,'public','USAGE'),
                          has_schema_privilege(current_user,'public','CREATE'),
                          has_table_privilege(current_user,'public.reviewer_users','SELECT'),
                          has_table_privilege(current_user,'public.reviewer_users','INSERT'),
                          has_table_privilege(current_user,'public.reviewer_sessions','INSERT'),
                          has_table_privilege(current_user,'public.reviewer_security_events','INSERT'),
                          has_function_privilege(current_user,'public.sync_operational_alerts(jsonb)','EXECUTE')
                     FROM pg_roles r WHERE r.rolname=current_user"""
            )
            row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "sam2_runtime_ci")
        self.assertFalse(row[1], "Runtime identity must not be a PostgreSQL superuser")
        self.assertFalse(row[2], "Runtime identity must not create database objects")
        self.assertTrue(row[3], "Runtime identity requires public schema usage")
        self.assertFalse(row[4], "Runtime identity must not create schema objects")
        self.assertTrue(row[5], "Runtime identity requires reviewer account reads")
        self.assertTrue(row[6], "Runtime identity requires reviewer account provisioning operations")
        self.assertTrue(row[7], "Runtime identity requires session lifecycle writes")
        self.assertTrue(row[8], "Runtime identity requires trigger-backed security event writes")
        self.assertTrue(row[9], "Runtime identity requires the health alert synchronization function")
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT tableowner FROM pg_tables WHERE schemaname='public' AND tablename='reviewer_users'"
            )
            self.assertEqual(cur.fetchone()[0], "sam2_migration",
                             "Schema objects must be owned by the migration role")
            cur.execute(
                "SELECT rolname,rolcanlogin,rolsuper FROM pg_roles WHERE rolname IN ('sam2_migration','sam2_runtime','sam2_backup','sam2_metrics')"
            )
            roles = {name: (can_login, is_superuser) for name, can_login, is_superuser in cur.fetchall()}
        self.assertEqual(roles, {
            "sam2_migration": (False, False),
            "sam2_runtime": (False, False),
            "sam2_backup": (False, False),
            "sam2_metrics": (False, False),
        })


    def test_metrics_identity_can_read_only_approved_health_views(self):
        dsn = os.environ["SAM_METRICS_DATABASE_URL"]
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT current_user, r.rolsuper,
                          has_database_privilege(current_user,current_database(),'CREATE'),
                          has_schema_privilege(current_user,'public','USAGE'),
                          has_schema_privilege(current_user,'public','CREATE'),
                          has_table_privilege(current_user,'public.source_collection_active_endpoint_failure_counts','SELECT'),
                          has_table_privilege(current_user,'public.source_collection_health','SELECT'),
                          has_table_privilege(current_user,'public.source_collection_failure_metrics','SELECT'),
                          has_table_privilege(current_user,'public.source_collection_queue_metrics','SELECT'),
                          has_table_privilege(current_user,'public.source_runs','SELECT'),
                          has_table_privilege(current_user,'public.reviewer_users','SELECT'),
                          has_table_privilege(current_user,'public.source_runs','INSERT'),
                          pg_has_role(current_user,'sam2_runtime','MEMBER'),
                          pg_has_role(current_user,'sam2_backup','MEMBER'),
                          has_function_privilege(current_user,'public.sync_operational_alerts(jsonb)','EXECUTE')
                     FROM pg_roles r WHERE r.rolname=current_user"""
            )
            row = cur.fetchone()
            cur.execute("SELECT COUNT(*) FROM source_collection_queue_metrics")
            self.assertIsNotNone(cur.fetchone())
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "sam2_metrics_ci")
        self.assertFalse(row[1], "Metrics identity must not be a PostgreSQL superuser")
        self.assertFalse(row[2], "Metrics identity must not create databases")
        self.assertTrue(row[3], "Metrics identity requires public schema usage")
        self.assertFalse(row[4], "Metrics identity must not create schema objects")
        self.assertTrue(row[5], "Metrics identity requires the aggregate endpoint-failure view")
        self.assertFalse(row[6], "Metrics identity must not read the detailed per-endpoint health view")
        self.assertEqual(row[7:9], (True, True),
                         "Metrics identity requires aggregate failure and queue views")
        self.assertEqual(row[9:12], (False, False, False),
                         "Metrics identity must not read source/reviewer tables or write data")
        self.assertFalse(row[12], "Metrics identity must not inherit application runtime privileges")
        self.assertFalse(row[13], "Metrics identity must not inherit backup privileges")
        self.assertFalse(row[14], "Metrics identity must not execute application/alert functions")
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT rolcanlogin,rolsuper FROM pg_roles WHERE rolname='sam2_metrics'"
            )
            self.assertEqual(cur.fetchone(), (False, False))

    def test_backup_identity_is_read_only_and_not_a_schema_owner(self):
        dsn = os.environ["SAM_BACKUP_DATABASE_URL"]
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT current_user, r.rolsuper,
                          has_database_privilege(current_user,current_database(),'CREATE'),
                          has_schema_privilege(current_user,'public','USAGE'),
                          has_schema_privilege(current_user,'public','CREATE'),
                          has_table_privilege(current_user,'public.reviewer_users','SELECT'),
                          has_table_privilege(current_user,'public.reviewer_users','INSERT'),
                          has_table_privilege(current_user,'public.reviewer_users','UPDATE'),
                          has_table_privilege(current_user,'public.reviewer_users','DELETE'),
                          has_sequence_privilege(current_user,'public.reviewer_login_attempts_id_seq','SELECT'),
                          has_sequence_privilege(current_user,'public.reviewer_login_attempts_id_seq','UPDATE')
                     FROM pg_roles r WHERE r.rolname=current_user"""
            )
            row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "sam2_backup_ci")
        self.assertFalse(row[1], "Backup identity must not be a PostgreSQL superuser")
        self.assertFalse(row[2], "Backup identity must not create database objects")
        self.assertTrue(row[3], "Backup identity requires schema usage")
        self.assertFalse(row[4], "Backup identity must not create schema objects")
        self.assertTrue(row[5], "Backup identity requires table reads")
        self.assertEqual(row[6:9], (False, False, False),
                         "Backup identity must not have application DML rights")
        self.assertTrue(row[9], "Backup identity requires sequence reads for pg_dump")
        self.assertFalse(row[10], "Backup identity must not modify sequence values")


if __name__ == "__main__":
    unittest.main()
