"""Password authentication and opaque, revocable reviewer sessions."""
from __future__ import annotations
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timezone
from typing import Any
from sam_runtime.database import connection

ITERATIONS = 310_000
SESSION_HOURS = 8

class AuthenticationError(RuntimeError):
    pass

def _password_hash(password: str, salt: bytes, iterations: int = ITERATIONS) -> bytes:
    if not isinstance(password, str) or not 12 <= len(password) <= 1024:
        raise AuthenticationError("Password must contain 12–1024 characters")
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)

def _token_hash(token: str) -> bytes:
    return hashlib.sha256(token.encode("ascii")).digest()

def create_first_admin(database_url: str, *, username: str, display_name: str, password: str) -> str:
    """Create the initial administrator exactly once; never resets or overwrites accounts."""
    normalized = username.strip().lower()
    if not normalized or not display_name.strip():
        raise AuthenticationError("Username and display name are required")
    salt = secrets.token_bytes(16)
    digest = _password_hash(password, salt)
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT EXISTS(SELECT 1 FROM reviewer_users)")
        if cur.fetchone()[0]:
            raise AuthenticationError("Bootstrap is disabled because a reviewer account already exists")
        cur.execute(
            """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                       password_iterations,role)
               VALUES (%s,%s,%s,%s,%s,'admin') RETURNING id""",
            (normalized, display_name.strip(), salt, digest, ITERATIONS),
        )
        return str(cur.fetchone()[0])

def authenticate(database_url: str, *, username: str, password: str) -> dict[str, Any]:
    normalized = username.strip().lower() if isinstance(username, str) else ""
    if not normalized or not isinstance(password, str):
        raise AuthenticationError("Invalid username or password")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT count(*) FROM reviewer_login_attempts
                WHERE username_key=%s AND attempted_at > now()-interval '15 minutes'
                  AND succeeded=false""", (normalized,))
        if cur.fetchone()[0] >= 5:
            raise AuthenticationError("Login temporarily unavailable; try again later")
        cur.execute(
            """SELECT id,username,display_name,password_salt,password_hash,
                      password_iterations,role,enabled
                 FROM reviewer_users WHERE username=%s""", (normalized,))
        row = cur.fetchone()
        valid = False
        if row and row[7]:
            try:
                valid = hmac.compare_digest(_password_hash(password, bytes(row[3]), row[5]), bytes(row[4]))
            except AuthenticationError:
                valid = False
        cur.execute("INSERT INTO reviewer_login_attempts(username_key,succeeded) VALUES (%s,%s)",
                    (normalized, valid))
        if valid:
            token = secrets.token_urlsafe(32)
            cur.execute(
                """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
                   VALUES (%s,%s,now()+interval '8 hours')""", (row[0], _token_hash(token)))
            cur.execute("UPDATE reviewer_users SET last_login_at=now() WHERE id=%s", (row[0],))
            result = {"access_token": token, "token_type": "Bearer", "expires_in": SESSION_HOURS*3600,
                      "user": {"id": str(row[0]), "username": row[1], "display_name": row[2], "role": row[6]}}
        else:
            result = None
    if result is None:
        raise AuthenticationError("Invalid username or password")
    return result

def resolve_session(database_url: str, token: str) -> dict[str, str] | None:
    if not isinstance(token, str) or not 32 <= len(token) <= 256:
        return None
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT u.id,u.username,u.display_name,u.role
                 FROM reviewer_sessions s JOIN reviewer_users u ON u.id=s.user_id
                WHERE s.token_hash=%s AND s.revoked_at IS NULL
                  AND s.expires_at>now() AND u.enabled=true""", (_token_hash(token),))
        row = cur.fetchone()
        if row is None:
            return None
        cur.execute("UPDATE reviewer_sessions SET last_seen_at=now() WHERE token_hash=%s",
                    (_token_hash(token),))
        return {"id": str(row[0]), "username": row[1], "display_name": row[2], "role": row[3]}

def revoke_session(database_url: str, token: str) -> None:
    if not isinstance(token, str) or not token:
        return
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("UPDATE reviewer_sessions SET revoked_at=now() WHERE token_hash=%s AND revoked_at IS NULL",
                    (_token_hash(token),))

        cur.execute(
            """INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
               VALUES (%s,%s,now()+interval '8 hours')""", (row[0], _token_hash(token)))
        cur.execute("UPDATE reviewer_users SET last_login_at=now() WHERE id=%s", (row[0],))
        return {"access_token": token, "token_type": "Bearer", "expires_in": SESSION_HOURS*3600,
                "user": {"id": str(row[0]), "username": row[1], "display_name": row[2], "role": row[6]}}

def resolve_session(database_url: str, token: str) -> dict[str, str] | None:
    if not isinstance(token, str) or not 32 <= len(token) <= 256:
        return None
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT u.id,u.username,u.display_name,u.role
                 FROM reviewer_sessions s JOIN reviewer_users u ON u.id=s.user_id
                WHERE s.token_hash=%s AND s.revoked_at IS NULL
                  AND s.expires_at>now() AND u.enabled=true""", (_token_hash(token),))
        row = cur.fetchone()
        if row is None:
            return None
        cur.execute("UPDATE reviewer_sessions SET last_seen_at=now() WHERE token_hash=%s",
                    (_token_hash(token),))
        return {"id": str(row[0]), "username": row[1], "display_name": row[2], "role": row[3]}

def revoke_session(database_url: str, token: str) -> None:
    if not isinstance(token, str) or not token:
        return
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("UPDATE reviewer_sessions SET revoked_at=now() WHERE token_hash=%s AND revoked_at IS NULL",
                    (_token_hash(token),))
