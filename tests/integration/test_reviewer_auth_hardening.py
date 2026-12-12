"""PostgreSQL integration tests for reviewer authentication hardening."""
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.reviewer_auth import (
    ITERATIONS, _password_hash, authenticate, resolve_session,
    AuthenticationError,
)


class ReviewerAuthenticationHardeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def create_user(self):
        suffix = uuid4().hex
        salt = b"reviewer-auth-salt"
        password = "SyntheticReviewerPassword#2040"
        digest = _password_hash(password, salt)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                           password_iterations,role)
                   VALUES (%s,'Synthetic Auth Reviewer',%s,%s,%s,'reviewer') RETURNING id""",
                (f"auth.{suffix}", salt, digest, ITERATIONS),
            )
            return str(cur.fetchone()[0]), f"auth.{suffix}", password

    def test_login_persists_observed_peer_and_idle_expiry_is_enforced(self):
        user_id, username, password = self.create_user()
        client_ip = "203.0.113.27"
        session = authenticate(
            self.dsn, username=username, password=password, client_ip=client_ip,
        )
        self.assertEqual(session["user"]["id"], user_id)
        self.assertEqual(session["expires_in"], 8 * 60 * 60)
        token = session["access_token"]
        self.assertEqual(resolve_session(self.dsn, token)["id"], user_id)

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT a.client_ip
                     FROM reviewer_login_attempts a
                    WHERE a.username_key=%s AND a.succeeded=true
                    ORDER BY a.attempted_at DESC LIMIT 1""",
                (username,),
            )
            self.assertEqual(str(cur.fetchone()[0]), client_ip)
            cur.execute(
                """UPDATE reviewer_sessions SET last_seen_at=now()-interval '31 minutes'
                    WHERE user_id=%s AND revoked_at IS NULL""",
                (user_id,),
            )
        self.assertIsNone(resolve_session(self.dsn, token))

    def test_failed_logins_are_persisted_and_account_throttle_applies(self):
        _, username, password = self.create_user()
        for _ in range(5):
            with self.assertRaises(AuthenticationError):
                authenticate(
                    self.dsn, username=username, password="WrongSyntheticPassword#2040",
                    client_ip="198.51.100.44",
                )
        with self.assertRaises(AuthenticationError):
            authenticate(
                self.dsn, username=username, password=password,
                client_ip="198.51.100.44",
            )
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT count(*) FROM reviewer_login_attempts
                    WHERE username_key=%s AND succeeded=false""",
                (username,),
            )
            self.assertEqual(cur.fetchone()[0], 5)


if __name__ == "__main__":
    unittest.main()
