"""Administrator-facing reviewer security telemetry and incident lifecycle."""
from __future__ import annotations

import hashlib
import ipaddress
import math
from typing import Any
from uuid import UUID

from sam_runtime.database import connection


_ALLOWED_CATEGORIES = {"login_account_threshold", "login_ip_threshold", "privilege_change"}


def _actor(value: str) -> str:
    try:
        return str(UUID(str(value)))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("Invalid administrator identity") from exc


def _reason(value: str) -> str:
    if not isinstance(value, str) or not 5 <= len(value.strip()) <= 500:
        raise ValueError("A reason of 5–500 characters is required")
    return value.strip()


def _lock_enabled_admin(cur, actor_id: str) -> None:
    # Match reviewer administration's lock order and revalidate privilege in the write transaction.
    cur.execute("SELECT pg_advisory_xact_lock(721904223)")
    cur.execute("SELECT role,enabled FROM reviewer_users WHERE id=%s FOR UPDATE", (actor_id,))
    actor = cur.fetchone()
    if actor is None or actor[0] != "admin" or not actor[1]:
        raise ValueError("An enabled administrator account is required")


def list_security_events(database_url: str, *, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")
    if not isinstance(offset, int) or not 0 <= offset <= 1_000_000:
        raise ValueError("Offset must be between 0 and 1000000")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT e.id,e.event_type,e.severity,e.actor_user_id,u.username,
                      e.username_key,e.client_ip,e.session_id,e.details,e.occurred_at
                 FROM reviewer_security_events e
                 LEFT JOIN reviewer_users u ON u.id=e.actor_user_id
                ORDER BY e.occurred_at DESC,e.id DESC LIMIT %s OFFSET %s""",
            (limit, offset),
        )
        return [
            {"id": r[0], "event_type": r[1], "severity": r[2],
             "actor_id": str(r[3]) if r[3] else None, "actor_username": r[4],
             "username": r[5], "client_ip": str(r[6]) if r[6] else None,
             "session_id": str(r[7]) if r[7] else None, "details": r[8],
             "occurred_at": r[9].isoformat()}
            for r in cur.fetchall()
        ]


def list_security_alerts(database_url: str) -> list[dict[str, Any]]:
    alerts: list[dict[str, Any]] = []
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT username_key,count(*),min(attempted_at),max(attempted_at)
                 FROM reviewer_login_attempts
                WHERE succeeded=false AND attempted_at>now()-interval '15 minutes'
                GROUP BY username_key HAVING count(*)>=5
                ORDER BY count(*) DESC, max(attempted_at) DESC LIMIT 100"""
        )
        for username, count, first_seen, last_seen in cur.fetchall():
            subject_hash = hashlib.sha256(username.encode("utf-8")).hexdigest()
            bucket = math.floor(last_seen.timestamp() / 900)
            fingerprint = hashlib.sha256(
                f"login_account_threshold:{subject_hash}:{bucket}".encode()
            ).hexdigest()
            alerts.append({
                "category": "login_account_threshold", "severity": "high",
                "subject": username, "subject_hash": subject_hash,
                "fingerprint": fingerprint, "count": count,
                "first_seen_at": first_seen.isoformat(), "last_seen_at": last_seen.isoformat(),
                "title": "Repeated failed logins for reviewer account",
            })
        cur.execute(
            """SELECT client_ip,count(*),min(attempted_at),max(attempted_at)
                 FROM reviewer_login_attempts
                WHERE succeeded=false AND client_ip IS NOT NULL
                  AND attempted_at>now()-interval '15 minutes'
                GROUP BY client_ip HAVING count(*)>=30
                ORDER BY count(*) DESC, max(attempted_at) DESC LIMIT 100"""
        )
        for peer_ip, count, first_seen, last_seen in cur.fetchall():
            subject = str(ipaddress.ip_address(str(peer_ip)))
            subject_hash = hashlib.sha256(subject.encode("ascii")).hexdigest()
            bucket = math.floor(last_seen.timestamp() / 900)
            fingerprint = hashlib.sha256(
                f"login_ip_threshold:{subject_hash}:{bucket}".encode()
            ).hexdigest()
            alerts.append({
                "category": "login_ip_threshold", "severity": "critical",
                "subject": subject, "subject_hash": subject_hash,
                "fingerprint": fingerprint, "count": count,
                "first_seen_at": first_seen.isoformat(), "last_seen_at": last_seen.isoformat(),
                "title": "Repeated failed logins from peer IP",
            })
        cur.execute(
            """SELECT username_key,count(*),min(occurred_at),max(occurred_at)
                 FROM reviewer_security_events
                WHERE event_type IN ('account.created','account.updated')
                  AND occurred_at>now()-interval '15 minutes'
                GROUP BY username_key
                ORDER BY count(*) DESC,max(occurred_at) DESC LIMIT 100"""
        )
        for username, count, first_seen, last_seen in cur.fetchall():
            subject_hash = hashlib.sha256(username.encode("utf-8")).hexdigest()
            bucket = math.floor(last_seen.timestamp() / 900)
            fingerprint = hashlib.sha256(
                f"privilege_change:{subject_hash}:{bucket}".encode()
            ).hexdigest()
            alerts.append({
                "category": "privilege_change", "severity": "high",
                "subject": username, "subject_hash": subject_hash,
                "fingerprint": fingerprint, "count": count,
                "first_seen_at": first_seen.isoformat(), "last_seen_at": last_seen.isoformat(),
                "title": "Reviewer account or privilege change",
            })
    return sorted(alerts, key=lambda x: (x["severity"] != "critical", -x["count"]))


def list_incidents(database_url: str, *, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")
    if not isinstance(offset, int) or not 0 <= offset <= 1_000_000:
        raise ValueError("Offset must be between 0 and 1000000")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT i.id,i.category,i.severity,i.status,i.title,i.subject_hash,
                      i.occurrence_count,i.first_seen_at,i.last_seen_at,i.created_at,
                      i.updated_at,i.resolution,creator.username,ack.username,resolver.username
                 FROM reviewer_security_incidents i
                 LEFT JOIN reviewer_users creator ON creator.id=i.created_by
                 LEFT JOIN reviewer_users ack ON ack.id=i.acknowledged_by
                 LEFT JOIN reviewer_users resolver ON resolver.id=i.resolved_by
                ORDER BY CASE i.status WHEN 'open' THEN 0 WHEN 'acknowledged' THEN 1 ELSE 2 END,
                         i.updated_at DESC
                LIMIT %s OFFSET %s""",
            (limit, offset),
        )
        return [
            {"id": str(r[0]), "category": r[1], "severity": r[2], "status": r[3],
             "title": r[4], "subject_hash": r[5], "occurrence_count": r[6],
             "first_seen_at": r[7].isoformat(), "last_seen_at": r[8].isoformat(),
             "created_at": r[9].isoformat(), "updated_at": r[10].isoformat(),
             "resolution": r[11], "created_by": r[12], "acknowledged_by": r[13],
             "resolved_by": r[14]}
            for r in cur.fetchall()
        ]


def create_incident(database_url: str, *, actor_id: str, category: str,
                    subject: str, reason: str) -> dict[str, Any]:
    actor_id = _actor(actor_id)
    why = _reason(reason)
    if category not in _ALLOWED_CATEGORIES or not isinstance(subject, str) or not subject.strip():
        raise ValueError("Unsupported alert category or subject")
    alert = next((a for a in list_security_alerts(database_url)
                  if a["category"] == category and a["subject"] == subject.strip()), None)
    if alert is None:
        raise ValueError("No active threshold alert matches this incident request")
    with connection(database_url) as conn, conn.cursor() as cur:
        _lock_enabled_admin(cur, actor_id)
        cur.execute(
            """INSERT INTO reviewer_security_incidents(
                   fingerprint,category,severity,status,title,subject_hash,occurrence_count,
                   first_seen_at,last_seen_at,created_by
               ) VALUES (%s,%s,%s,'open',%s,%s,%s,%s,%s,%s)
               ON CONFLICT(fingerprint) DO NOTHING RETURNING id,status""",
            (alert["fingerprint"], category, alert["severity"], alert["title"],
             alert["subject_hash"], alert["count"], alert["first_seen_at"],
             alert["last_seen_at"], actor_id),
        )
        row = cur.fetchone()
        if row is not None:
            incident_id, status = row
            event_type = "created"
        else:
            cur.execute(
                "SELECT id,status FROM reviewer_security_incidents WHERE fingerprint=%s FOR UPDATE",
                (alert["fingerprint"],),
            )
            incident_id, prior_status = cur.fetchone()
            if prior_status == "resolved":
                cur.execute(
                    """UPDATE reviewer_security_incidents
                          SET severity=%s,status='open',occurrence_count=%s,
                              first_seen_at=%s,last_seen_at=%s,acknowledged_by=NULL,
                              acknowledged_at=NULL,resolved_by=NULL,resolved_at=NULL,
                              resolution='',updated_at=now()
                        WHERE id=%s""",
                    (alert["severity"], alert["count"], alert["first_seen_at"],
                     alert["last_seen_at"], incident_id),
                )
                status, event_type = "open", "reopened"
            else:
                cur.execute(
                    """UPDATE reviewer_security_incidents
                          SET severity=%s,occurrence_count=%s,first_seen_at=%s,
                              last_seen_at=%s,updated_at=now()
                        WHERE id=%s RETURNING status""",
                    (alert["severity"], alert["count"], alert["first_seen_at"],
                     alert["last_seen_at"], incident_id),
                )
                status, = cur.fetchone()
                event_type = "refreshed"
        cur.execute(
            """INSERT INTO reviewer_security_incident_events(
                   incident_id,actor_user_id,event_type,details,reason
               ) VALUES (%s,%s,%s,%s::jsonb,%s)""",
            (incident_id, actor_id, event_type,
             __import__("json").dumps({"count": alert["count"], "severity": alert["severity"]}), why),
        )
        return {"id": str(incident_id), "status": status, "event_type": event_type}


def update_incident(database_url: str, *, actor_id: str, incident_id: str,
                    status: str, reason: str) -> dict[str, Any]:
    actor_id = _actor(actor_id)
    why = _reason(reason)
    try:
        incident_id = str(UUID(str(incident_id)))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("Invalid incident identifier") from exc
    if status not in {"acknowledged", "resolved"}:
        raise ValueError("Incident status must be acknowledged or resolved")
    with connection(database_url) as conn, conn.cursor() as cur:
        _lock_enabled_admin(cur, actor_id)
        cur.execute(
            "SELECT status FROM reviewer_security_incidents WHERE id=%s FOR UPDATE",
            (incident_id,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Incident not found")
        current = row[0]
        if current == "resolved":
            raise ValueError("Resolved incidents are immutable; create a new incident for a new alert window")
        if status == "acknowledged" and current != "open":
            raise ValueError("Only open incidents can be acknowledged")
        if status == "resolved":
            cur.execute(
                """UPDATE reviewer_security_incidents
                      SET status='resolved',resolved_by=%s,resolved_at=now(),
                          resolution=%s,updated_at=now()
                    WHERE id=%s""",
                (actor_id, why, incident_id),
            )
            event_type = "resolved"
        else:
            cur.execute(
                """UPDATE reviewer_security_incidents
                      SET status='acknowledged',acknowledged_by=%s,acknowledged_at=now(),
                          updated_at=now()
                    WHERE id=%s""",
                (actor_id, incident_id),
            )
            event_type = "acknowledged"
        cur.execute(
            """INSERT INTO reviewer_security_incident_events(
                   incident_id,actor_user_id,event_type,details,reason
               ) VALUES (%s,%s,%s,'{}'::jsonb,%s)""",
            (incident_id, actor_id, event_type, why),
        )
        return {"id": incident_id, "status": status, "event_type": event_type}


def incident_history(database_url: str, incident_id: str) -> list[dict[str, Any]]:
    try:
        incident_id = str(UUID(str(incident_id)))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("Invalid incident identifier") from exc
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT e.id,e.event_type,e.actor_user_id,u.username,e.details,e.reason,e.occurred_at
                 FROM reviewer_security_incident_events e
                 LEFT JOIN reviewer_users u ON u.id=e.actor_user_id
                WHERE e.incident_id=%s ORDER BY e.occurred_at DESC,e.id DESC""",
            (incident_id,),
        )
        return [
            {"id": r[0], "event_type": r[1],
             "actor_id": str(r[2]) if r[2] else None, "actor_username": r[3],
             "details": r[4], "reason": r[5], "occurred_at": r[6].isoformat()}
            for r in cur.fetchall()
        ]
