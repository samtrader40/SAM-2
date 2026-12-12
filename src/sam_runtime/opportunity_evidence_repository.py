"""Append-only persistence for field-scoped opportunity evidence assessments."""
from __future__ import annotations

import json
from typing import Any, Iterable, Mapping
from uuid import UUID

from sam_runtime.database import connection
from sam_runtime.opportunity_evidence import OpportunityEvidenceAssessment


class OpportunityEvidencePersistenceError(RuntimeError):
    """Evidence could not be persisted without satisfying audit requirements."""


def persist_opportunity_assessment(
    database_url: str,
    *,
    item_id: str,
    evidence: Iterable[Mapping[str, Any]],
    assessment: OpportunityEvidenceAssessment,
    rationale: str,
    authority_reviewer_ref: str | None = None,
    authority_review_note: str | None = None,
) -> dict[str, Any]:
    """Append evidence and an immutable assessment snapshot for one item/cycle.

    Official-primary authority requires a reviewer identity and rationale,
    a captured timestamp, an explicit cycle, and a quote or locator. Authority
    is never inferred from URL or domain metadata.
    """
    try:
        item_uuid = UUID(item_id)
    except (ValueError, TypeError, AttributeError) as exc:
        raise OpportunityEvidencePersistenceError("Item ID must be a UUID") from exc

    if not rationale.strip():
        raise OpportunityEvidencePersistenceError("Assessment rationale is required")

    rows = [dict(row) for row in evidence]
    official_rows = [
        row for row in rows if row.get("source_authority") == "official_primary"
    ]
    if official_rows and (
        not authority_reviewer_ref
        or not authority_reviewer_ref.strip()
        or not authority_review_note
        or not authority_review_note.strip()
    ):
        raise OpportunityEvidencePersistenceError(
            "Official-primary authority requires reviewer identity and a review note"
        )

    for row in official_rows:
        if row.get("evidence_role") not in {"primary", "update"}:
            raise OpportunityEvidencePersistenceError(
                "Official-primary evidence must have primary or update role"
            )
        if not row.get("observed_at") or not row.get("opportunity_cycle"):
            raise OpportunityEvidencePersistenceError(
                "Official-primary evidence requires an observation timestamp and explicit cycle"
            )
        if not (row.get("quoted_text") or row.get("locator")):
            raise OpportunityEvidencePersistenceError(
                "Official-primary evidence requires a quote or evidence locator"
            )
        if str(row.get("opportunity_cycle")) != str(assessment.opportunity_cycle):
            raise OpportunityEvidencePersistenceError(
                "Official-primary evidence cycle must match the assessment cycle"
            )

    inserted_ids = []
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT id FROM items WHERE id=%s FOR SHARE", (item_uuid,))
        if cur.fetchone() is None:
            raise OpportunityEvidencePersistenceError("Opportunity item does not exist")

        for row in rows:
            try:
                observation_uuid = UUID(str(row["observation_id"]))
            except (KeyError, ValueError, TypeError, AttributeError) as exc:
                raise OpportunityEvidencePersistenceError(
                    "Each evidence record requires a valid observation UUID"
                ) from exc

            cur.execute(
                "SELECT id FROM source_observations WHERE id=%s FOR SHARE",
                (observation_uuid,),
            )
            if cur.fetchone() is None:
                raise OpportunityEvidencePersistenceError(
                    "Evidence source observation does not exist"
                )

            official = row.get("source_authority") == "official_primary"
            cur.execute(
                """INSERT INTO opportunity_evidence_records(
                     item_id, fact_key, observation_id, evidence_role,
                     source_authority, claim_relation, claim_value_json,
                     opportunity_cycle, quoted_text, locator, observed_at,
                     valid_until, authority_reviewed_by, authority_reviewed_at,
                     authority_review_note
                   ) VALUES (
                     %s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,
                     %s::timestamptz,%s::timestamptz,%s,
                     CASE WHEN %s::text IS NULL THEN NULL ELSE now() END,%s
                   )
                   ON CONFLICT (item_id,fact_key,observation_id,claim_relation)
                   DO NOTHING RETURNING id""",
                (
                    item_uuid,
                    row["field_key"],
                    observation_uuid,
                    row["evidence_role"],
                    row["source_authority"],
                    row["claim_relation"],
                    json.dumps(
                        row["claim_value"],
                        ensure_ascii=False,
                        sort_keys=True,
                        default=str,
                    ) if "claim_value" in row else None,
                    row.get("opportunity_cycle"),
                    row.get("quoted_text"),
                    row.get("locator"),
                    row.get("observed_at"),
                    row.get("valid_until"),
                    authority_reviewer_ref if official else None,
                    authority_reviewer_ref if official else None,
                    authority_review_note if official else None,
                ),
            )
            inserted = cur.fetchone()
            if inserted:
                evidence_id = inserted[0]
            else:
                cur.execute(
                    """SELECT id FROM opportunity_evidence_records
                       WHERE item_id=%s AND fact_key=%s AND observation_id=%s
                         AND claim_relation=%s""",
                    (
                        item_uuid,
                        row["field_key"],
                        observation_uuid,
                        row["claim_relation"],
                    ),
                )
                existing = cur.fetchone()
                if existing is None:
                    raise OpportunityEvidencePersistenceError(
                        "Idempotent evidence record could not be resolved"
                    )
                evidence_id = existing[0]
            inserted_ids.append(evidence_id)

        cur.execute(
            """SELECT id FROM opportunity_verification_assessments
               WHERE item_id=%s AND opportunity_cycle IS NOT DISTINCT FROM %s
               ORDER BY assessed_at DESC LIMIT 1 FOR UPDATE""",
            (item_uuid, assessment.opportunity_cycle),
        )
        previous = cur.fetchone()
        cur.execute(
            """INSERT INTO opportunity_verification_assessments(
                 item_id, opportunity_cycle, overall_status, field_results_json,
                 policy_version, supersedes_assessment_id, rationale
               ) VALUES (%s,%s,%s,%s::jsonb,%s,%s,%s) RETURNING id""",
            (
                item_uuid,
                assessment.opportunity_cycle,
                assessment.overall_status,
                json.dumps(
                    assessment.as_dict(),
                    ensure_ascii=False,
                    sort_keys=True,
                    default=str,
                ),
                assessment.policy_version,
                previous[0] if previous else None,
                rationale,
            ),
        )
        assessment_id = cur.fetchone()[0]
        for evidence_id in dict.fromkeys(inserted_ids):
            cur.execute(
                """INSERT INTO opportunity_assessment_evidence(assessment_id,evidence_id)
                   VALUES (%s,%s) ON CONFLICT DO NOTHING""",
                (assessment_id, evidence_id),
            )

        task_reason = json.dumps({
            "status": "pending",
            "automated_status": assessment.overall_status,
            "policy_version": assessment.policy_version,
            "rationale": rationale,
            "note": "Human review is required; automated verification does not constitute reviewer approval.",
        }, ensure_ascii=False, sort_keys=True)
        cur.execute(
            """WITH candidate AS (
                 SELECT id FROM review_tasks
                  WHERE item_id=%s AND task_type='opportunity_verification'
                    AND assessment_id IS NULL AND status='pending'
                  ORDER BY created_at,id FOR UPDATE SKIP LOCKED LIMIT 1
               )
               UPDATE review_tasks t
                  SET assessment_id=%s,reason=%s,updated_at=now()
                 FROM candidate c WHERE t.id=c.id
               RETURNING t.id""",
            (item_uuid, assessment_id, task_reason),
        )
        task_row = cur.fetchone()
        if task_row:
            review_task_id = task_row[0]
        else:
            cur.execute(
                """INSERT INTO review_tasks(
                     item_id,assessment_id,task_type,reason,priority,status
                   ) VALUES (%s,%s,'opportunity_verification',%s,
                     CASE WHEN %s IN ('conflicted','review_required','stale') THEN 'high' ELSE 'normal' END,
                     'pending')
                   RETURNING id""",
                (item_uuid, assessment_id, task_reason, assessment.overall_status),
            )
            review_task_id = cur.fetchone()[0]

    return {
        "assessment_id": str(assessment_id),
        "review_task_id": str(review_task_id),
        "evidence_ids": [str(value) for value in dict.fromkeys(inserted_ids)],
        "supersedes_assessment_id": str(previous[0]) if previous else None,
        "overall_status": assessment.overall_status,
    }
