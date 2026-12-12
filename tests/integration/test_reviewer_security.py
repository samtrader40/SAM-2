"""PostgreSQL integration tests for reviewer security monitoring and incident response."""
import hashlib
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.reviewer_security import (
    list_security_events, list_security_alerts, list_incidents,
    create_incident, update_incident, incident_history,
)


class ReviewerSecurityIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def admin(self):
        username = f"security.admin.{uuid4().hex}"
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic Security Admin',%s,%s,310000,'admin') RETURNING id""",
                (username, b"0123456789abcdef", b"x" * 32),
            )
            return str(cur.fetchone()[0]), username

    def test_failed_login_events_alert_and_incident_lifecycle(self):
        actor, username = self.admin()
        peer_ip = "203.0.113.91"
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            for _ in range(5):
                cur.execute(
                    """INSERT INTO reviewer_login_attempts(username_key,client_ip,succeeded)
                       VALUES (%s,%s::inet,false)""",
                    (username, peer_ip),
                )
            for _ in range(30):
                cur.execute(
                    """INSERT INTO reviewer_login_attempts(username_key,client_ip,succeeded)
                       VALUES (%s,%s::inet,false)""",
                    (f"synthetic.peer.{uuid4().hex}", peer_ip),
                )

        events = list_security_events(self.dsn, limit=100)
        failed = [e for e in events if e["event_type"] == "auth.login_failure"]
        self.assertGreaterEqual(len(failed), 35)
        self.assertTrue(any(e["username"] == username and e["client_ip"] == peer_ip for e in failed))

        alerts = list_security_alerts(self.dsn)
        account_alert = next(a for a in alerts
                             if a["category"] == "login_account_threshold" and a["subject"] == username)
        peer_alert = next(a for a in alerts
                          if a["category"] == "login_ip_threshold" and a["subject"] == peer_ip)
        self.assertEqual(account_alert["count"], 5)
        self.assertGreaterEqual(peer_alert["count"], 30)

        created = create_incident(
            self.dsn, actor_id=actor, category=account_alert["category"],
            subject=username, reason="Investigate repeated synthetic login failures",
        )
        self.assertEqual(created["status"], "open")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic Reader',%s,%s,310000,'reader') RETURNING id""",
                (f"security.reader.{uuid4().hex}", b"0123456789abcdef", b"x" * 32),
            )
            reader_id = str(cur.fetchone()[0])
        with self.assertRaises(ValueError):
            update_incident(
                self.dsn, actor_id=reader_id, incident_id=created["id"], status="acknowledged",
                reason="Reader must not acknowledge security incidents",
            )
        acknowledged = update_incident(
            self.dsn, actor_id=actor, incident_id=created["id"], status="acknowledged",
            reason="Administrator accepted synthetic incident for investigation",
        )
        self.assertEqual(acknowledged["status"], "acknowledged")
        resolved = update_incident(
            self.dsn, actor_id=actor, incident_id=created["id"], status="resolved",
            reason="Synthetic test incident contained and resolved",
        )
        self.assertEqual(resolved["status"], "resolved")
        history = incident_history(self.dsn, created["id"])
        self.assertEqual({e["event_type"] for e in history},
                         {"created", "acknowledged", "resolved"})
        incident = next(i for i in list_incidents(self.dsn, limit=100)
                        if i["id"] == created["id"])
        self.assertEqual(incident["status"], "resolved")

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    "UPDATE reviewer_security_incident_events SET reason='tampered' WHERE incident_id=%s",
                    (created["id"],),
                )

    def test_administrator_session_revocation_records_the_actor_not_the_target(self):
        actor, _ = self.admin()
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic Session Target',%s,%s,310000,'reader') RETURNING id""",
                (f"security.target.{uuid4().hex}", b"0123456789abcdef", b"x" * 32),
            )
            target = str(cur.fetchone()[0])
            token_hash = hashlib.sha256(uuid4().hex.encode()).digest()
            cur.execute(
                """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
                   VALUES (%s,%s,now()+interval '1 hour') RETURNING id""",
                (target, token_hash),
            )
            session_id = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('sam.reviewer_actor_id',%s,true)", (actor,))
            cur.execute("SELECT set_config('sam.reviewer_action_reason','Synthetic admin revoke',true)")
            cur.execute("UPDATE reviewer_sessions SET revoked_at=now() WHERE id=%s", (session_id,))
        event = next(e for e in list_security_events(self.dsn, limit=100)
                     if e["session_id"] == session_id and e["event_type"] == "session.revoked")
        self.assertEqual(event["actor_id"], actor)
        self.assertEqual(event["severity"], "high")

    def test_account_and_session_lifecycle_are_security_events(self):
        actor, username = self.admin()
        token_hash = hashlib.sha256(uuid4().hex.encode()).digest()
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
                   VALUES (%s,%s,now()+interval '1 hour') RETURNING id""",
                (actor, token_hash),
            )
            session_id = str(cur.fetchone()[0])
            cur.execute("UPDATE reviewer_sessions SET revoked_at=now() WHERE id=%s", (session_id,))
        events = list_security_events(self.dsn, limit=100)
        types = {e["event_type"] for e in events if e["session_id"] == session_id}
        self.assertEqual(types, {"session.created", "session.revoked"})
        self.assertTrue(any(e["event_type"] == "account.created" and e["username"] == username
                            for e in events))
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            target_username = f"security.changed.{uuid4().hex}"
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic Role Target',%s,%s,310000,'reader') RETURNING id""",
                (target_username, b"0123456789abcdef", b"x" * 32),
            )
            target_id = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('sam.reviewer_actor_id',%s,true)", (actor,))
            cur.execute("UPDATE reviewer_users SET role='reviewer' WHERE id=%s", (target_id,))
        alerts = list_security_alerts(self.dsn)
        privilege_alert = next(a for a in alerts
                               if a["category"] == "privilege_change" and a["subject"] == target_username)
        self.assertEqual(privilege_alert["count"], 1)
        incident = create_incident(
            self.dsn, actor_id=actor, category="privilege_change", subject=target_username,
            reason="Review synthetic reviewer privilege modification",
        )
        self.assertEqual(incident["status"], "open")


if __name__ == "__main__":
    unittest.main()
