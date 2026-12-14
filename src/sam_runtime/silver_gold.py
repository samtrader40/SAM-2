"""Deterministic Silver normalization and Gold snapshot projection.

Consumes only persisted source observations. It never fetches, activates,
classifies with an LLM, verifies claims, or publishes records.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any
from uuid import UUID

from sam_runtime.database import connection

NORMALIZATION_VERSION = "silver-normalizer-v1"
PROJECTION_VERSION = "gold-item-projection-v1"


def _clean(value: Any, limit: int = 12000) -> str | None:
    if value is None or isinstance(value, (dict, list, bool)):
        return None
    text = unicodedata.normalize("NFKC", str(value))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] or None


def normalize_payload(payload: dict[str, Any]) -> tuple[dict[str, Any], str, list[str]]:
    """Return a stable, loss-aware normalized envelope and quality decision."""
    title = _clean(payload.get("title") or payload.get("original_title"), 1000)
    canonical_url = _clean(payload.get("canonical_url") or payload.get("url"), 2048)
    summary = _clean(payload.get("summary") or payload.get("description"), 12000)
    publisher = _clean(payload.get("publisher") or payload.get("issuer"), 500)
    language = _clean(payload.get("language") or payload.get("language_code"), 16)
    published = _clean(payload.get("published_at") or payload.get("published"), 128)
    issues: list[str] = []
    if not title:
        issues.append("missing_title")
    if not canonical_url:
        issues.append("missing_canonical_url")
    if not summary:
        issues.append("missing_summary")
    normalized = {
        "original": payload,
        "normalized": {
            "title": title,
            "canonical_url": canonical_url,
            "summary": summary,
            "publisher": publisher,
            "language": language,
            "published_at": published,
        },
    }
    state = "rejected" if not title else ("needs_review" if issues else "accepted")
    return normalized, state, issues


def process_observation(database_url: str, observation_id: str) -> dict[str, Any]:
    """Idempotently write one persisted observation to Silver."""
    observation_uuid = UUID(observation_id)
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT source_id,content_fingerprint,extracted_payload,processing_status
                 FROM source_observations WHERE id=%s FOR SHARE""",
            (observation_uuid,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Source observation does not exist")
        source_id, fingerprint, payload, status = row
        if status not in {"captured", "parsed", "normalized"}:
            raise ValueError("Observation is not eligible for Silver normalization")
        if not isinstance(payload, dict):
            raise ValueError("Observation payload must be a JSON object")
        normalized, quality_state, issues = normalize_payload(payload)
        cur.execute(
            """INSERT INTO silver_observation_records(
                 observation_id,source_id,schema_version,normalization_version,
                 normalized_payload,quality_state,quality_issues,content_fingerprint)
               VALUES (%s,%s,'silver-observation-v1',%s,%s::jsonb,%s,%s::jsonb,%s)
               ON CONFLICT (observation_id) DO UPDATE SET
                 source_id=EXCLUDED.source_id,
                 schema_version=EXCLUDED.schema_version,
                 normalization_version=EXCLUDED.normalization_version,
                 normalized_payload=EXCLUDED.normalized_payload,
                 quality_state=EXCLUDED.quality_state,
                 quality_issues=EXCLUDED.quality_issues,
                 content_fingerprint=EXCLUDED.content_fingerprint,
                 normalized_at=now()
               RETURNING id,quality_state""",
            (observation_uuid, source_id, NORMALIZATION_VERSION,
             json.dumps(normalized, ensure_ascii=False, sort_keys=True),
             quality_state, json.dumps(issues), fingerprint),
        )
        silver_id, saved_state = cur.fetchone()
        cur.execute(
            """UPDATE source_observations SET processing_status=%s
                 WHERE id=%s AND processing_status IN ('captured','parsed')""",
            ("rejected" if quality_state == "rejected" else "normalized", observation_uuid),
        )
        return {"silver_id": str(silver_id), "quality_state": saved_state,
                "quality_issues": issues}


def snapshot_gold_item(database_url: str, item_id: str) -> dict[str, Any]:
    """Append a versioned Gold snapshot from the canonical read model."""
    item_uuid = UUID(item_id)
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT to_jsonb(g) FROM gold_items_current g WHERE item_id=%s",
                    (item_uuid,))
        row = cur.fetchone()
        if row is None:
            raise ValueError("Canonical item does not exist")
        payload = row[0]
        cur.execute("SELECT id FROM items WHERE id=%s FOR UPDATE", (item_uuid,))
        if cur.fetchone() is None:
            raise ValueError("Canonical item disappeared before snapshot")
        evidence_count = int(payload.get("evidence_count", 0))
        official = bool(payload.get("has_official_primary_evidence", False))
        cur.execute(
            """INSERT INTO gold_item_snapshots(
                 item_id,snapshot_version,projection_version,record_payload,
                 evidence_count,has_official_primary_evidence,review_state)
               SELECT %s,COALESCE(max(snapshot_version),0)+1,%s,%s::jsonb,%s,%s,'unknown'
                 FROM gold_item_snapshots WHERE item_id=%s
               RETURNING id,snapshot_version""",
            (item_uuid, PROJECTION_VERSION,
             json.dumps(payload, ensure_ascii=False, sort_keys=True),
             evidence_count, official, item_uuid),
        )
        snapshot_id, version = cur.fetchone()
        return {"snapshot_id": str(snapshot_id), "snapshot_version": version,
                "evidence_count": evidence_count, "has_official_primary_evidence": official}


def main() -> None:
    import argparse
    from sam_runtime.config import Settings

    parser = argparse.ArgumentParser(description="Run bounded Silver normalization or Gold projection.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--observation-id", help="Persisted source observation UUID to normalize into Silver")
    group.add_argument("--snapshot-item-id", help="Canonical item UUID to snapshot into Gold")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.observation_id:
        result = process_observation(settings.database_url, args.observation_id)
    else:
        result = snapshot_gold_item(settings.database_url, args.snapshot_item_id)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
