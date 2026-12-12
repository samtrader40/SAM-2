"""Transactional persistence for normalized opportunities.

The repository consumes already-captured source observations only. It performs
no network requests, source activation, verification promotion, or publishing.
All item, taxonomy, fact, evidence, and review writes share one transaction.
"""
from __future__ import annotations

from datetime import date
import json
from typing import Any
from uuid import UUID

from sam_runtime.database import connection
from sam_runtime.opportunity_engine import (
    FUNDING_COMPONENTS,
    Opportunity,
    ValidationResult,
    funding_summary,
    validate_opportunity,
)


class OpportunityPersistenceError(RuntimeError):
    """Candidate could not be safely persisted without violating provenance."""


_ITEM_LIFECYCLE = {
    "discovered": "active",
    "verification_pending": "active",
    "upcoming": "active",
    "open": "active",
    "closing_soon": "active",
    "closed": "expired",
    "withdrawn": "withdrawn",
    "on_hold": "active",
    "superseded": "superseded",
}


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def _evidence_refs(opportunity: Opportunity) -> list[tuple[UUID, str]]:
    refs: list[tuple[UUID, str]] = []
    for evidence in opportunity.evidence:
        if not evidence.evidence_ref:
            continue
        try:
            observation_id = UUID(evidence.evidence_ref)
        except (ValueError, TypeError, AttributeError) as exc:
            raise OpportunityPersistenceError(
                "Evidence reference must be an existing source-observation UUID"
            ) from exc
        role = evidence.role if evidence.role in {
            "discovery", "primary", "supporting", "contradictory", "update"
        } else "supporting"
        refs.append((observation_id, role))
    # At least one persisted observation is required to preserve provenance.
    unique = list(dict.fromkeys(refs))
    if not unique:
        raise OpportunityPersistenceError(
            "At least one persisted source-observation reference is required"
        )
    return unique


def _fact_payload(opportunity: Opportunity) -> dict[str, Any]:
    facts: dict[str, Any] = {
        "opportunity.issuer": opportunity.issuer,
        "opportunity.host_institution": opportunity.host_institution,
        "opportunity.subtype": opportunity.subtype,
        "opportunity.cycle": opportunity.cycle,
        "opportunity.lifecycle_state": opportunity.lifecycle_state,
        "opportunity.verification_state": opportunity.verification_state,
        "opportunity.opening_date": opportunity.opening_date,
        "opportunity.deadline": opportunity.deadline,
        "opportunity.deadline_timezone": opportunity.deadline_timezone,
        "opportunity.application_url": opportunity.application_url,
        "opportunity.eligibility": opportunity.eligibility,
        "opportunity.funding_summary": funding_summary(opportunity),
        "opportunity.location": opportunity.location,
        "opportunity.duration": opportunity.duration,
        "opportunity.language": opportunity.language,
        "opportunity.canonical_key": opportunity.canonical_key,
        "opportunity.warnings": opportunity.warnings,
    }
    for component in FUNDING_COMPONENTS:
        facts[f"opportunity.funding.{component}"] = opportunity.funding[component]
    if opportunity.facts:
        for key, value in opportunity.facts.items():
            safe_key = str(key).strip()
            if safe_key and not safe_key.startswith("opportunity."):
                facts[f"opportunity.source_fact.{safe_key}"] = value
    return {key: value for key, value in facts.items() if value is not None}


def _item_lifecycle(opportunity: Opportunity) -> str:
    return _ITEM_LIFECYCLE.get(opportunity.lifecycle_state, "active")


def persist_opportunity(
    database_url: str,
    opportunity: Opportunity,
    validation: ValidationResult | None = None,
) -> dict[str, Any]:
    """Persist one candidate idempotently and return its canonical item identity.

    The function intentionally creates a pending human-review task for new
    opportunities. A passing automated gate is not a human verification.
    """
    result = validation or validate_opportunity(opportunity)
    if not result.valid:
        codes = ", ".join(issue.code for issue in result.issues if issue.severity == "error")
        raise OpportunityPersistenceError(f"Opportunity failed structural validation: {codes}")

    evidence_refs = _evidence_refs(opportunity)
    observation_ids = [row[0] for row in evidence_refs]
    public_id = f"SAM2-OPP-{opportunity.canonical_key[:32]}"
    if not opportunity.title or not opportunity.normalized_title:
        raise OpportunityPersistenceError("Opportunity title is required")
    lifecycle = _item_lifecycle(opportunity)

    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM source_observations WHERE id = ANY(%s::uuid[]) FOR SHARE",
            (observation_ids,),
        )
        existing_observations = {row[0] for row in cur.fetchall()}
        missing = set(observation_ids) - existing_observations
        if missing:
            raise OpportunityPersistenceError(
                f"{len(missing)} evidence observation reference(s) do not exist"
            )

        cur.execute(
            """INSERT INTO items(
                   public_id, original_title, original_language, normalized_title,
                   publisher_name, lifecycle_state
               ) VALUES (%s,%s,%s,%s,%s,%s)
               ON CONFLICT (public_id) DO NOTHING
               RETURNING id""",
            (
                public_id, opportunity.title, opportunity.language,
                opportunity.normalized_title, opportunity.issuer, lifecycle,
            ),
        )
        inserted = cur.fetchone()
        created = inserted is not None
        if created:
            item_id = inserted[0]
        else:
            cur.execute(
                "SELECT id FROM items WHERE public_id=%s FOR UPDATE",
                (public_id,),
            )
            row = cur.fetchone()
            if row is None:
                raise OpportunityPersistenceError("Canonical item disappeared during upsert")
            item_id = row[0]
            cur.execute(
                """UPDATE items SET original_title=%s, original_language=%s,
                       normalized_title=%s, publisher_name=%s,
                       lifecycle_state=%s, last_seen_at=now(), updated_at=now()
                   WHERE id=%s""",
                (
                    opportunity.title, opportunity.language,
                    opportunity.normalized_title, opportunity.issuer,
                    lifecycle, item_id,
                ),
            )

        cur.execute(
            "SELECT id FROM taxonomy_versions WHERE status='active'"
        )
        version_row = cur.fetchone()
        if version_row is None:
            raise OpportunityPersistenceError("No active taxonomy version exists")
        taxonomy_version_id = version_row[0]
        required_keys = ["opportunity", opportunity.subtype]
        cur.execute(
            """SELECT stable_key,id,node_type FROM taxonomy_nodes
               WHERE taxonomy_version_id=%s AND stable_key=ANY(%s)
                 AND lifecycle_state='active'""",
            (taxonomy_version_id, required_keys),
        )
        nodes = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
        if "opportunity" not in nodes or opportunity.subtype not in nodes:
            raise OpportunityPersistenceError(
                "Active taxonomy is missing the opportunity item type or subtype"
            )

        cur.execute(
            """SELECT n.stable_key,a.assignment_role
               FROM item_taxonomy_assignments a
               JOIN taxonomy_nodes n ON n.id=a.node_id
               WHERE a.item_id=%s AND a.taxonomy_version_id=%s
                 AND a.assignment_role IN ('item_type','opportunity_subtype')""",
            (item_id, taxonomy_version_id),
        )
        current_assignments = {role: key for key, role in cur.fetchall()}
        expected_assignments = {
            "item_type": "opportunity",
            "opportunity_subtype": opportunity.subtype,
        }
        for role, stable_key in expected_assignments.items():
            current = current_assignments.get(role)
            if current is not None and current != stable_key:
                raise OpportunityPersistenceError(
                    f"Existing {role} assignment conflicts with normalized candidate"
                )
            if current is None:
                node_id, _node_type = nodes[stable_key]
                cur.execute(
                    """INSERT INTO item_taxonomy_assignments(
                           item_id,taxonomy_version_id,node_id,assignment_role,
                           origin,confidence,rationale
                       ) VALUES (%s,%s,%s,%s,'rule',100,%s)
                       ON CONFLICT DO NOTHING""",
                    (
                        item_id, taxonomy_version_id, node_id, role,
                        "Deterministic mapping from the approved opportunity taxonomy.",
                    ),
                )

        observation_role = {
            "discovery": "discovery",
            "primary": "primary",
            "supporting": "supporting",
            "contradictory": "contradictory",
            "update": "update",
        }
        for observation_id, role in evidence_refs:
            cur.execute(
                """INSERT INTO item_observations(item_id,observation_id,evidence_role,link_method)
                   VALUES (%s,%s,%s,'rule')
                   ON CONFLICT (item_id,observation_id) DO NOTHING""",
                (item_id, observation_id, observation_role[role]),
            )

        for fact_key, value in _fact_payload(opportunity).items():
            encoded = _json(value)
            cur.execute(
                """SELECT id,value_json FROM item_facts
                   WHERE item_id=%s AND fact_key=%s AND valid_until IS NULL
                   ORDER BY created_at DESC LIMIT 1 FOR UPDATE""",
                (item_id, fact_key),
            )
            current_fact = cur.fetchone()
            if current_fact is not None and current_fact[1] == json.loads(encoded):
                fact_id = current_fact[0]
            else:
                if current_fact is not None:
                    cur.execute(
                        "UPDATE item_facts SET valid_until=now(),updated_at=now() WHERE id=%s",
                        (current_fact[0],),
                    )
                cur.execute(
                    """INSERT INTO item_facts(
                           item_id,fact_key,value_type,value_json,valid_from
                       ) VALUES (%s,%s,'json',%s::jsonb,now())
                       RETURNING id""",
                    (item_id, fact_key, encoded),
                )
                fact_id = cur.fetchone()[0]

            for observation_id, role in evidence_refs:
                fact_role = {
                    "primary": "primary",
                    "contradictory": "contradictory",
                    "discovery": "contextual",
                    "supporting": "supporting",
                    "update": "supporting",
                }[role]
                cur.execute(
                    """INSERT INTO fact_evidence(
                           fact_id,observation_id,evidence_role,locator
                       ) VALUES (%s,%s,%s,%s)
                       ON CONFLICT (fact_id,observation_id,evidence_role) DO NOTHING""",
                    (fact_id, observation_id, fact_role, str(observation_id)),
                )

        if created:
            reason = {
                "status": "pending",
                "automated_gate": "passed" if result.deliverable else "needs_review",
                "issues": [
                    {"code": issue.code, "field": issue.field, "severity": issue.severity}
                    for issue in result.issues
                ],
                "warnings": opportunity.warnings,
                "note": "Automated processing never constitutes human verification.",
            }
            cur.execute(
                """INSERT INTO review_tasks(item_id,task_type,reason,priority,status)
                   VALUES (%s,'opportunity_verification',%s,'normal','pending')""",
                (item_id, _json(reason)),
            )

        cur.execute(
            """UPDATE source_observations SET processing_status='normalized'
               WHERE id=ANY(%s::uuid[]) AND processing_status IN ('captured','parsed','normalized')""",
            (observation_ids,),
        )
        return {
            "item_id": str(item_id),
            "public_id": public_id,
            "created": created,
            "evidence_linked": len(evidence_refs),
            "facts_written": len(_fact_payload(opportunity)),
            "review_required": True,
            "verification_state": opportunity.verification_state,
            "deliverable": result.deliverable,
        }
