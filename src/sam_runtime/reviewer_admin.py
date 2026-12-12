"""Role-guarded reviewer account administration with database-backed audit history."""
from __future__ import annotations

import re
from typing import Any
from uuid import UUID

from sam_runtime.database import connection
from sam_runtime.reviewer_auth import AuthenticationError, _password_hash

_ALLOWED_ROLES = {"admin", "reviewer", "reader"}
_USERNAME = re.compile(r"^[a-z0-9_.@-]{3,120}$")


class ReviewerAdminError(RuntimeError):
    """A reviewer administration request could not be completed."""


def _uuid(value: str) -> str:
    try:
        return str(UUID(str(value)))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ReviewerAdminError("Invalid reviewer identifier") from exc


def _set_audit_context(cur, actor_id: str, reason: str) -> None:
    cur.execute("SELECT set_config('sam.reviewer_actor_id', %s, true)", (actor_id,))
    cur.execute("SELECT set_config('sam.reviewer_action_reason', %s, true)", (reason,))


def _reason(value: str) -> str:
    if not isinstance(value, str) or not 5 <= len(value.strip()) <= 500:
        raise ReviewerAdminError("A reason of 5–500 characters is required")
    return value.strip()


def _lock_admin_actor(cur, actor_id: str) -> None:
    cur.execute("SELECT pg_advisory_xact_lock(721904223)")
    cur.execute("SELECT role,enabled FROM reviewer_users WHERE id=%s FOR UPDATE", (actor_id,))
    actor = cur.fetchone()
    if actor is None or actor[0] != "admin" or not actor[1]:
        raise ReviewerAdminError("An enabled administrator account is required")


def list_reviewers(database_url: str) -> list[dict[str, Any]]:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT u.id,u.username,u.display_name,u.role,u.enabled,u.created_at,
                      u.updated_at,u.last_login_at,
                      count(s.id) FILTER (WHERE s.revoked_at IS NULL AND s.expires_at>now()) AS active_sessions
                 FROM reviewer_users u
                 LEFT JOIN reviewer_sessions s ON s.user_id=u.id
                GROUP BY u.id
                ORDER BY u.created_at,u.username"""
        )
        return [
            {"id": str(r[0]), "username": r[1], "display_name": r[2], "role": r[3],
             "enabled": r[4], "created_at": r[5].isoformat(), "updated_at": r[6].isoformat(),
             "last_login_at": r[7].isoformat() if r[7] else None, "active_sessions": r[8]}
            for r in cur.fetchall()
        ]


def create_reviewer(database_url: str, *, actor_id: str, username: str,
                    display_name: str, password: str, role: str, reason: str) -> dict[str, Any]:
    actor_id = _uuid(actor_id)
    normalized = username.strip().lower() if isinstance(username, str) else ""
    name = display_name.strip() if isinstance(display_name, str) else ""
    if not _USERNAME.fullmatch(normalized):
        raise ReviewerAdminError("Username must be 3–120 lowercase letters, digits, dot, underscore, @ or hyphen")
    if not 1 <= len(name) <= 160:
        raise ReviewerAdminError("Display name must contain 1–160 characters")
    if role not in _ALLOWED_ROLES:
        raise ReviewerAdminError("Unsupported reviewer role")
    why = _reason(reason)
    salt = __import__("secrets").token_bytes(16)
    try:
        digest = _password_hash(password, salt)
    except AuthenticationError as exc:
        raise ReviewerAdminError(str(exc)) from exc
    with connection(database_url) as conn, conn.cursor() as cur:
        _lock_admin_actor(cur, actor_id)
        _set_audit_context(cur, actor_id, why)
        cur.execute(
            """INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,
                       password_iterations,role)
               VALUES (%s,%s,%s,%s,310000,%s)
               RETURNING id,username,display_name,role,enabled,created_at,updated_at,last_login_at""",
            (normalized, name, salt, digest, role),
        )
        row = cur.fetchone()
        return _account_row(row)


def update_reviewer(database_url: str, *, actor_id: str, target_id: str,
                    display_name: str | None = None, role: str | None = None,
                    enabled: bool | None = None, password: str | None = None,
                    reason: str) -> dict[str, Any]:
    actor_id, target_id = _uuid(actor_id), _uuid(target_id)
    if display_name is None and role is None and enabled is None and password is None:
        raise ReviewerAdminError("At least one account field must change")
    if display_name is not None and (not isinstance(display_name, str) or not 1 <= len(display_name.strip()) <= 160):
        raise ReviewerAdminError("Display name must contain 1–160 characters")
    if role is not None and role not in _ALLOWED_ROLES:
        raise ReviewerAdminError("Unsupported reviewer role")
    if enabled is not None and not isinstance(enabled, bool):
        raise ReviewerAdminError("Enabled must be a boolean")
    why = _reason(reason)
    salt = digest = None
    if password is not None:
        import secrets
        salt = secrets.token_bytes(16)
        try:
            digest = _password_hash(password, salt)
        except AuthenticationError as exc:
            raise ReviewerAdminError(str(exc)) from exc

    with connection(database_url) as conn, conn.cursor() as cur:
        # Serialize privilege-sensitive changes and last-admin checks.
        _lock_admin_actor(cur, actor_id)
        cur.execute(
            """SELECT id,role,enabled FROM reviewer_users WHERE id=%s FOR UPDATE""",
            (target_id,),
        )
        current = cur.fetchone()
        if current is None:
            raise ReviewerAdminError("Reviewer account not found")
        if actor_id == target_id and (
            (role is not None and role != current[1]) or
            (enabled is not None and enabled is not True)
        ):
            raise ReviewerAdminError("You cannot change your own role or disable your own account")
        next_role = role if role is not None else current[1]
        next_enabled = enabled if enabled is not None else current[2]
        if current[1] == "admin" and current[2] and (next_role != "admin" or not next_enabled):
            cur.execute("SELECT count(*) FROM reviewer_users WHERE role='admin' AND enabled=true")
            if cur.fetchone()[0] <= 1:
                raise ReviewerAdminError("The last enabled administrator cannot be demoted or disabled")
        _set_audit_context(cur, actor_id, why)
        cur.execute(
            """UPDATE reviewer_users
                  SET display_name=COALESCE(%s,display_name),
                      role=COALESCE(%s,role),
                      enabled=COALESCE(%s,enabled),
                      password_salt=COALESCE(%s,password_salt),
                      password_hash=COALESCE(%s,password_hash),
                      updated_at=now()
                WHERE id=%s
                RETURNING id,username,display_name,role,enabled,created_at,updated_at,last_login_at""",
            (display_name.strip() if display_name is not None else None,
             role, enabled, salt, digest, target_id),
        )
        row = cur.fetchone()
        security_change = (next_role != current[1] or next_enabled != current[2] or password is not None)
        if security_change:
            cur.execute(
                """UPDATE reviewer_sessions SET revoked_at=now()
                    WHERE user_id=%s AND revoked_at IS NULL""", (target_id,)
            )
        return _account_row(row)


def revoke_reviewer_sessions(database_url: str, *, actor_id: str, target_id: str,
                             reason: str) -> int:
    actor_id, target_id = _uuid(actor_id), _uuid(target_id)
    why = _reason(reason)
    with connection(database_url) as conn, conn.cursor() as cur:
        _lock_admin_actor(cur, actor_id)
        cur.execute("SELECT id FROM reviewer_users WHERE id=%s", (target_id,))
        if cur.fetchone() is None:
            raise ReviewerAdminError("Reviewer account not found")
        _set_audit_context(cur, actor_id, why)
        cur.execute(
            """UPDATE reviewer_sessions SET revoked_at=now()
                WHERE user_id=%s AND revoked_at IS NULL AND expires_at>now()""",
            (target_id,),
        )
        return cur.rowcount


def list_admin_events(database_url: str, *, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ReviewerAdminError("Limit must be between 1 and 100")
    if not isinstance(offset, int) or not 0 <= offset <= 1000000:
        raise ReviewerAdminError("Offset must be between 0 and 1000000")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT e.id,e.event_type,e.actor_user_id,actor.username,
                      e.target_user_id,target.username,e.details,e.reason,e.occurred_at
                 FROM reviewer_admin_events e
                 LEFT JOIN reviewer_users actor ON actor.id=e.actor_user_id
                 LEFT JOIN reviewer_users target ON target.id=e.target_user_id
                ORDER BY e.occurred_at DESC,e.id DESC LIMIT %s OFFSET %s""",
            (limit, offset),
        )
        return [
            {"id": r[0], "event_type": r[1], "actor_id": str(r[2]) if r[2] else None,
             "actor_username": r[3], "target_id": str(r[4]) if r[4] else None,
             "target_username": r[5], "details": r[6], "reason": r[7],
             "occurred_at": r[8].isoformat()}
            for r in cur.fetchall()
        ]


def _account_row(row) -> dict[str, Any]:
    return {"id": str(row[0]), "username": row[1], "display_name": row[2],
            "role": row[3], "enabled": row[4], "created_at": row[5].isoformat(),
            "updated_at": row[6].isoformat(),
            "last_login_at": row[7].isoformat() if row[7] else None}
