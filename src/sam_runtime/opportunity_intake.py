"""Explicit opportunity-candidate intake from immutable captured observations.

This stage never fetches sources and never assumes that a feed entry is an
opportunity. Only a parser-produced `opportunity_candidate` object is eligible.
All discovered-source evidence remains discovery-only and requires human review.
"""
from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from sam_runtime.database import connection
from sam_runtime.opportunity_engine import Evidence, normalize_opportunity, validate_opportunity
from sam_runtime.opportunity_repository import (
    OpportunityPersistenceError,
    persist_opportunity,
)


class OpportunityIntakeError(RuntimeError):
    """An observation could not be safely processed as an opportunity."""


def _record_rejection(database_url: str, observation_id: UUID, reason: dict[str, Any], *, mark_observation: bool = True) -> None:
    encoded = json.dumps(reason, ensure_ascii=False, sort_keys=True)
    with connection(database_url) as conn, conn.cursor() as cur:
        if mark_observation:
            cur.execute(
                """UPDATE source_observations SET processing_status='rejected'
                   WHERE id=%s AND processing_status IN ('captured','parsed')""",
                (observation_id,),
            )
        cur.execute(
            """SELECT id FROM review_tasks
               WHERE observation_id=%s AND task_type='opportunity_intake_rejection'
                 AND status IN ('pending','in_progress')
               LIMIT 1 FOR UPDATE""",
            (observation_id,),
        )
        if cur.fetchone() is None:
            cur.execute(
                """INSERT INTO review_tasks(
                       observation_id,task_type,reason,priority,status
                   ) VALUES (%s,'opportunity_intake_rejection',%s,'high','pending')""",
                (observation_id, encoded),
            )


def process_opportunity_observation(database_url: str, observation_id: str) -> dict[str, Any]:
    """Process one already-captured observation only when it carries an explicit candidate.

    A successful result means the candidate was normalized and persisted, not
    verified or approved for publication. Reprocessing is idempotent.
    """
    try:
        observation_uuid = UUID(observation_id)
    except (ValueError, TypeError, AttributeError) as exc:
        raise OpportunityIntakeError("Observation ID must be a UUID") from exc

    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT o.source_id,o.observed_url,o.canonical_url,o.retrieved_at,
                      o.extracted_payload,o.processing_status,s.source_key
               FROM source_observations o
               JOIN sources s ON s.id=o.source_id
               WHERE o.id=%s""",
            (observation_uuid,),
        )
        row = cur.fetchone()
    if row is None:
        raise OpportunityIntakeError("Captured observation was not found")

    source_id, observed_url, canonical_url, retrieved_at, payload, processing_status, source_key = row
    if processing_status == "rejected":
        return {"status": "already_rejected", "observation_id": str(observation_uuid)}
    if processing_status not in {"captured", "parsed", "normalized"}:
        return {
            "status": "not_eligible",
            "observation_id": str(observation_uuid),
            "processing_status": processing_status,
        }
    if not isinstance(payload, dict):
        return {"status": "not_an_opportunity_candidate", "observation_id": str(observation_uuid)}

    if "opportunity_candidates" in payload:
        candidates = payload.get("opportunity_candidates")
        if not isinstance(candidates, list) or len(candidates) > 100:
            _record_rejection(
                database_url, observation_uuid,
                {"code": "invalid_candidates_payload", "message": "opportunity_candidates must be a list of at most 100 objects"},
            )
            return {"status": "rejected", "reason": "invalid_candidates_payload"}
        multiple = True
    elif "opportunity_candidate" in payload:
        candidates = [payload.get("opportunity_candidate")]
        multiple = False
    else:
        return {"status": "not_an_opportunity_candidate", "observation_id": str(observation_uuid)}

    results = []
    for index, candidate in enumerate(candidates):
        if not isinstance(candidate, dict):
            _record_rejection(
                database_url, observation_uuid,
                {"code": "invalid_candidate_payload", "candidate_index": index,
                 "message": "Each opportunity candidate must be an object"},
                mark_observation=not multiple,
            )
            results.append({"status": "rejected", "reason": "invalid_candidate_payload", "index": index})
            continue

        raw = dict(candidate)
        candidate_url = raw.get("canonical_url") or raw.get("official_url") or raw.get("url")
        raw.setdefault("canonical_url", candidate_url or canonical_url or observed_url)
        evidence_url = candidate_url or canonical_url or observed_url
        evidence = Evidence(
            source_id=str(source_key),
            url=str(evidence_url),
            role="discovery",
            observed_at=retrieved_at.isoformat() if retrieved_at else None,
            official=False,
            evidence_ref=str(observation_uuid),
        )
        opportunity = normalize_opportunity(raw, [evidence])
        validation = validate_opportunity(opportunity)
        if not validation.valid:
            issue_codes = [issue.code for issue in validation.issues if issue.severity == "error"]
            _record_rejection(
                database_url, observation_uuid,
                {
                    "code": "candidate_validation_failed",
                    "candidate_index": index,
                    "issues": [
                        {"code": issue.code, "field": issue.field, "severity": issue.severity}
                        for issue in validation.issues
                    ],
                },
                mark_observation=not multiple,
            )
            results.append({
                "status": "rejected",
                "reason": "candidate_validation_failed",
                "issue_codes": issue_codes,
                "index": index,
            })
            continue

        persisted = persist_opportunity(database_url, opportunity, validation)
        results.append({
            "status": "persisted_for_review",
            "observation_id": str(observation_uuid),
            "source_key": str(source_key),
            "source_id": str(source_id),
            "official_primary_evidence": False,
            "human_review_required": True,
            "validation_deliverable": validation.deliverable,
            "persistence": persisted,
            "index": index,
        })

    if multiple:
        return {
            "status": "processed_candidates",
            "observation_id": str(observation_uuid),
            "candidate_count": len(candidates),
            "results": results,
        }
    return results[0] if results else {
        "status": "no_candidates",
        "observation_id": str(observation_uuid),
    }
