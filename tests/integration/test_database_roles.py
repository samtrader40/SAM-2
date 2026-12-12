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
                "SELECT rolname,rolcanlogin,rolsuper FROM pg_roles WHERE rolname IN ('sam2_migration','sam2_runtime')"
            )
            roles = {name: (can_login, is_superuser) for name, can_login, is_superuser in cur.fetchall()}
        self.assertEqual(roles, {
            "sam2_migration": (False, False),
            "sam2_runtime": (False, False),
        })


if __name__ == "__main__":
    unittest.main()
