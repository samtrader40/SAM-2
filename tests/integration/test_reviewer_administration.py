"""PostgreSQL integration tests for administrator-managed reviewer access."""
import hashlib
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.reviewer_admin import (
    ReviewerAdminError, create_reviewer, update_reviewer,
    revoke_reviewer_sessions, list_admin_events,
)


class ReviewerAdministrationIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def admin(self):
        suffix = uuid4().hex
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic CI Admin',%s,%s,310000,'admin') RETURNING id""",
                (f"admin.{suffix}", b"0123456789abcdef", b"x" * 32),
            )
            return str(cur.fetchone()[0])

    def test_create_update_disable_and_audit_account_lifecycle(self):
        actor = self.admin()
        suffix = uuid4().hex
        account = create_reviewer(
            self.dsn, actor_id=actor, username=f"reviewer.{suffix}",
            display_name="Synthetic Reviewer", password="SyntheticPassword#2026",
            role="reader", reason="Create test reviewer account",
        )
        self.assertEqual(account["role"], "reader")
        target = account["id"]
        token_hash = hashlib.sha256(f"synthetic-session-{suffix}".encode()).digest()
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
                   VALUES (%s,%s,now()+interval '1 hour')""", (target, token_hash)
            )
        updated = update_reviewer(
            self.dsn, actor_id=actor, target_id=target, role="reviewer",
            enabled=False, reason="Grant reviewer role then disable account",
        )
        self.assertEqual(updated["role"], "reviewer")
        self.assertFalse(updated["enabled"])
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT revoked_at FROM reviewer_sessions WHERE token_hash=%s", (token_hash,))
            self.assertIsNotNone(cur.fetchone()[0])
            cur.execute(
                "SELECT count(*) FROM reviewer_admin_events WHERE target_user_id=%s",
                (target,),
            )
            self.assertGreaterEqual(cur.fetchone()[0], 2)
        events = list_admin_events(self.dsn, limit=100)
        self.assertTrue(any(e["target_id"] == target and e["event_type"] == "account_updated" for e in events))

    def test_self_demotion_and_last_admin_lockout_are_rejected(self):
        actor = self.admin()
        with self.assertRaises(ReviewerAdminError):
            update_reviewer(
                self.dsn, actor_id=actor, target_id=actor, role="reader",
                reason="Attempt self demotion",
            )
        with self.assertRaises(ReviewerAdminError):
            update_reviewer(
                self.dsn, actor_id=actor, target_id=actor, enabled=False,
                reason="Attempt self disable",
            )
        with self.assertRaises(ReviewerAdminError):
            update_reviewer(
                self.dsn, actor_id=actor, target_id=actor, role="reviewer",
                reason="Attempt to demote last administrator",
            )

    def test_second_admin_can_demote_old_admin_without_locking_out_system(self):
        first = self.admin()
        second = create_reviewer(
            self.dsn, actor_id=first, username=f"admin2.{uuid4().hex}",
            display_name="Second Administrator", password="SyntheticPassword#2026",
            role="admin", reason="Create second synthetic administrator",
        )["id"]
        changed = update_reviewer(
            self.dsn, actor_id=second, target_id=first, role="reviewer",
            reason="Rotate administrative responsibility",
        )
        self.assertEqual(changed["role"], "reviewer")

    def test_admin_session_revocation_is_audited(self):
        actor = self.admin()
        target = create_reviewer(
            self.dsn, actor_id=actor, username=f"reader.{uuid4().hex}",
            display_name="Synthetic Reader", password="SyntheticPassword#2026",
            role="reader", reason="Create reader for session revocation test",
        )["id"]
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
                   VALUES (%s,%s,now()+interval '1 hour')""",
                (target, hashlib.sha256(uuid4().hex.encode()).digest()),
            )
        revoked = revoke_reviewer_sessions(
            self.dsn, actor_id=actor, target_id=target,
            reason="Revoke sessions after access review",
        )
        self.assertEqual(revoked, 1)
        self.assertTrue(any(e["target_id"] == target and e["event_type"] == "session_revoked"
                            for e in list_admin_events(self.dsn, limit=100)))


if __name__ == "__main__":
    unittest.main()
