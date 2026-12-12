"""Leased human-review queue and immutable opportunity verification decisions.

This module performs no source retrieval, scoring, or publishing. Reviewer identity
must be supplied by a trusted authentication boundary outside this module.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence
from uuid import UUID

from sam_runtime.database import connection


class OpportunityReviewError(RuntimeError):
    """A review action failed a workflow or provenance invariant."""


_DECISIONS = {"approve_verified", "reject", "return_for_changes", "defer"}
_DISPOSITIONS = {"confirm", "challenge", "request_evidence"}


def _uuid(value: str, label: str) -> UUID:
    try:
        return UUID(str(value))
    except (ValueError, TypeError, AttributeError) as exc:
        raise OpportunityReviewError(f"{label} must be a UUID") from exc


def claim_next_opportunity_review_task(
    database_url: str, *, reviewer_ref: str, lease_seconds: int = 900, task_id: str | None = None
) -> dict[str, Any] | None:
    """Atomically claim one pending/expired opportunity task using SKIP LOCKED."""
    reviewer = reviewer_ref.strip() if isinstance(reviewer_ref, str) else ""
    if not reviewer:
        raise OpportunityReviewError("Reviewer identity is required")
    if not 30 <= lease_seconds <= 7200:
        raise OpportunityReviewError("Review lease must be between 30 and 7200 seconds")

    task_uuid = _uuid(task_id, "Task ID") if task_id is not None else None
    task_filter = "AND id=%s" if task_uuid is not None else ""
    params = (task_uuid, reviewer, lease_seconds) if task_uuid is not None else (reviewer, lease_seconds)
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            f"""WITH candidate AS (
                 SELECT id FROM review_tasks
                  WHERE task_type='opportunity_verification'
                    AND assessment_id IS NOT NULL
                    AND (
                      status='pending'
                      OR (status='in_progress' AND claim_expires_at <= clock_timestamp())
                    )
                    {task_filter}
                  ORDER BY CASE priority
                    WHEN 'critical' THEN 0 WHEN 'high' THEN 1
                    WHEN 'normal' THEN 2 ELSE 3 END, created_at, id
                  FOR UPDATE SKIP LOCKED LIMIT 1
               )
               UPDATE review_tasks t
                  SET status='in_progress', assignee_ref=%s, claim_token=gen_random_uuid(),
                      claim_expires_at=clock_timestamp() + make_interval(secs => %s),
                      updated_at=now()
                 FROM candidate c
                WHERE t.id=c.id
               RETURNING t.id,t.item_id,t.assessment_id,t.reason,t.priority,t.claim_expires_at,t.claim_token""",
            params,
        )
        task = cur.fetchone()
        if task is None:
            return None
        task_id, item_id, assessment_id, reason, priority, expires, claim_token = task
        cur.execute(
            """SELECT i.public_id,i.original_title,a.opportunity_cycle,
                      a.overall_status,a.field_results_json,a.assessed_at
                 FROM items i
                 JOIN opportunity_verification_assessments a ON a.id=%s AND a.item_id=i.id
                WHERE i.id=%s""",
            (assessment_id, item_id),
        )
        item = cur.fetchone()
        if item is None:
            raise OpportunityReviewError("Claimed task has no matching item assessment")
        cur.execute(
            """INSERT INTO audit_events(
                 actor_type,actor_ref,action,object_type,object_id,reason,after_snapshot
               ) VALUES ('user',%s,'claim','opportunity_review_task',%s,
                         'Reviewer claimed opportunity verification task',
                         %s::jsonb)""",
            (
                reviewer, str(task_id),
                json.dumps({"status": "in_progress", "assessment_id": str(assessment_id),
                            "lease_expires_at": expires.isoformat()}),
            ),
        )
        return {
            "task_id": str(task_id),
            "claim_token": str(claim_token),
            "item_id": str(item_id),
            "assessment_id": str(assessment_id),
            "public_id": item[0],
            "title": item[1],
            "opportunity_cycle": item[2],
            "automated_status": item[3],
            "field_results": item[4].get("fields", {}),
            "assessment": item[4],
            "assessment_at": item[5].isoformat() if item[5] else None,
            "reason": reason,
            "priority": priority,
            "lease_expires_at": expires.isoformat(),
        }


def record_opportunity_review_decision(
    database_url: str,
    *,
    task_id: str,
    reviewer_ref: str,
    claim_token: str | None = None,
    decision: str,
    rationale: str,
    field_decisions: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Record a reviewer decision; approval requires every assessed field and evidence."""
    task_uuid = _uuid(task_id, "Task ID")
    reviewer = reviewer_ref.strip() if isinstance(reviewer_ref, str) else ""
    if not reviewer:
        raise OpportunityReviewError("Reviewer identity is required")
    claim_uuid = _uuid(claim_token, "Claim token") if claim_token is not None else None
    if claim_uuid is None:
        raise OpportunityReviewError("A current claim token is required")
    if decision not in _DECISIONS:
        raise OpportunityReviewError("Unsupported review decision")
    if not isinstance(rationale, str) or not rationale.strip():
        raise OpportunityReviewError("A non-empty decision rationale is required")

    normalized_fields: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw in field_decisions:
        field_key = str(raw.get("field_key", "")).strip()
        disposition = raw.get("disposition")
        field_reason = raw.get("rationale")
        if not field_key or field_key in seen:
            raise OpportunityReviewError("Field decisions require unique, non-empty field keys")
        if disposition not in _DISPOSITIONS:
            raise OpportunityReviewError("Unsupported field disposition")
        if not isinstance(field_reason, str) or not field_reason.strip():
            raise OpportunityReviewError("Every field decision requires a rationale")
        evidence_ids = list(dict.fromkeys(str(x) for x in raw.get("evidence_ids", [])))
        evidence_uuids = [_uuid(x, "Evidence ID") for x in evidence_ids]
        if disposition == "confirm" and not evidence_uuids:
            raise OpportunityReviewError("Confirmed fields must cite at least one evidence record")
        if decision == "approve_verified" and disposition != "confirm":
            raise OpportunityReviewError("Approval cannot contain challenged or unresolved fields")
        seen.add(field_key)
        normalized_fields.append({
            "field_key": field_key,
            "disposition": disposition,
            "rationale": field_reason.strip(),
            "evidence_ids": evidence_uuids,
        })

    if decision == "return_for_changes" and not any(
        x["disposition"] in {"challenge", "request_evidence"} for x in normalized_fields
    ):
        raise OpportunityReviewError("Returning a task requires at least one challenged or evidence-needed field")

    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT item_id,assessment_id,status,assignee_ref,claim_expires_at,claim_token
                 FROM review_tasks WHERE id=%s AND task_type='opportunity_verification'
                 FOR UPDATE""",
            (task_uuid,),
        )
        task = cur.fetchone()
        if task is None:
            raise OpportunityReviewError("Opportunity review task does not exist")
        item_id, assessment_id, status, assignee, expires, current_claim_token = task
        if status != "in_progress" or assignee != reviewer or current_claim_token != claim_uuid:
            raise OpportunityReviewError("Reviewer does not own the active task claim")
        cur.execute("SELECT clock_timestamp()")
        now = cur.fetchone()[0]
        if expires is None or expires <= now:
            raise OpportunityReviewError("Reviewer task claim has expired")

        cur.execute(
            """SELECT overall_status,opportunity_cycle,field_results_json
                 FROM opportunity_verification_assessments
                WHERE id=%s AND item_id=%s FOR SHARE""",
            (assessment_id, item_id),
        )
        assessment = cur.fetchone()
        if assessment is None:
            raise OpportunityReviewError("Review task assessment does not match its item")
        automated_status, cycle, snapshot = assessment
        fields = snapshot.get("fields", {})
        if any(row["field_key"] not in fields for row in normalized_fields):
            raise OpportunityReviewError("A reviewer field is not present in the linked assessment")

        if decision == "approve_verified":
            if automated_status != "verified":
                raise OpportunityReviewError("Approval requires every mandatory field to be machine verified")
            if set(x["field_key"] for x in normalized_fields) != set(fields):
                raise OpportunityReviewError("Approval requires a decision for every assessed field")

        for row in normalized_fields:
            if row["disposition"] == "confirm":
                if fields[row["field_key"]].get("status") != "verified":
                    raise OpportunityReviewError("A reviewer cannot confirm a field that the evidence engine has not verified")
            if row["evidence_ids"]:
                cur.execute(
                    """SELECT id,fact_key,source_authority,opportunity_cycle
                         FROM opportunity_evidence_records
                        WHERE id=ANY(%s::uuid[]) AND item_id=%s""",
                    (row["evidence_ids"], item_id),
                )
                evidence_rows = cur.fetchall()
                if len(evidence_rows) != len(row["evidence_ids"]):
                    raise OpportunityReviewError("A cited evidence record is missing or belongs to another item")
                for evidence_id, fact_key, authority, evidence_cycle in evidence_rows:
                    if fact_key != row["field_key"] or evidence_cycle != cycle:
                        raise OpportunityReviewError("Cited evidence must match the exact field and opportunity cycle")
                    if row["disposition"] == "confirm" and authority != "official_primary":
                        raise OpportunityReviewError("Confirmed fields require official-primary evidence")

        cur.execute(
            """SELECT id FROM opportunity_review_decisions
                WHERE review_task_id=%s ORDER BY decided_at DESC,id DESC LIMIT 1""",
            (task_uuid,),
        )
        previous = cur.fetchone()
        cur.execute(
            """INSERT INTO opportunity_review_decisions(
                 review_task_id,assessment_id,reviewer_ref,claim_token,decision,rationale,supersedes_decision_id
               ) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id,decided_at""",
            (task_uuid, assessment_id, reviewer, claim_uuid, decision, rationale.strip(),
             previous[0] if previous else None),
        )
        decision_id, decided_at = cur.fetchone()

        for row in normalized_fields:
            cur.execute(
                """INSERT INTO opportunity_review_decision_fields(
                     decision_id,field_key,disposition,rationale
                   ) VALUES (%s,%s,%s,%s) RETURNING id""",
                (decision_id, row["field_key"], row["disposition"], row["rationale"]),
            )
            field_id = cur.fetchone()[0]
            for evidence_id in row["evidence_ids"]:
                cur.execute(
                    """INSERT INTO opportunity_review_decision_evidence(decision_field_id,evidence_id)
                       VALUES (%s,%s)""",
                    (field_id, evidence_id),
                )

        status_map = {
            "approve_verified": "approved",
            "reject": "rejected",
            "return_for_changes": "returned_for_changes",
            "defer": "deferred",
        }
        new_status = status_map[decision]
        cur.execute(
            """UPDATE review_tasks
                  SET status=%s,decision=%s,reviewer_notes=%s,completed_at=now(),
                      assignee_ref=NULL,claim_expires_at=NULL,claim_token=NULL,updated_at=now()
                WHERE id=%s""",
            (new_status, decision, rationale.strip(), task_uuid),
        )
        before = {"status": status, "assignee_ref": assignee, "assessment_id": str(assessment_id)}
        after = {"status": new_status, "decision_id": str(decision_id),
                 "assessment_id": str(assessment_id), "reviewer_ref": reviewer}
        cur.execute(
            """INSERT INTO audit_events(
                 actor_type,actor_ref,action,object_type,object_id,reason,
                 before_snapshot,after_snapshot
               ) VALUES ('user',%s,%s,'opportunity_review_task',%s,%s,%s::jsonb,%s::jsonb)""",
            (reviewer, decision, str(task_uuid), rationale.strip(),
             json.dumps(before), json.dumps(after)),
        )

    return {
        "decision_id": str(decision_id),
        "task_id": str(task_uuid),
        "assessment_id": str(assessment_id),
        "decision": decision,
        "task_status": new_status,
        "supersedes_decision_id": str(previous[0]) if previous else None,
        "decided_at": decided_at.isoformat(),
    }


def reopen_opportunity_review_task(
    database_url: str, *, task_id: str, reviewer_ref: str, rationale: str
) -> bool:
    """Explicitly return a terminal task to the queue without deleting prior decisions."""
    task_uuid = _uuid(task_id, "Task ID")
    reviewer = reviewer_ref.strip() if isinstance(reviewer_ref, str) else ""
    if not reviewer or not isinstance(rationale, str) or not rationale.strip():
        raise OpportunityReviewError("Reviewer identity and reopening rationale are required")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT status,decision,assignee_ref FROM review_tasks
                WHERE id=%s AND task_type='opportunity_verification' FOR UPDATE""",
            (task_uuid,),
        )
        row = cur.fetchone()
        if row is None:
            raise OpportunityReviewError("Opportunity review task does not exist")
        old_status, old_decision, assignee = row
        if old_status not in {"approved", "rejected", "returned_for_changes", "deferred"}:
            raise OpportunityReviewError("Only a completed review task can be reopened")
        cur.execute(
            """UPDATE review_tasks
                  SET status='pending',decision=NULL,reviewer_notes=NULL,completed_at=NULL,
                      assignee_ref=NULL,claim_expires_at=NULL,claim_token=NULL,updated_at=now()
                WHERE id=%s""",
            (task_uuid,),
        )
        cur.execute(
            """INSERT INTO audit_events(
                 actor_type,actor_ref,action,object_type,object_id,reason,
                 before_snapshot,after_snapshot
               ) VALUES ('user',%s,'reopen','opportunity_review_task',%s,%s,%s::jsonb,
                         '{"status":"pending"}'::jsonb)""",
            (reviewer, str(task_uuid), rationale.strip(),
             json.dumps({"status": old_status, "decision": old_decision, "assignee_ref": assignee})),
        )
    return True
