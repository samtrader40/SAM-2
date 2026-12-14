"""Deterministic rule-based assessment over the Gold read model.

Scores are independent dimensions, never a composite recommendation. Missing
facts lower confidence and are recorded as unknown rather than inferred.
"""
from __future__ import annotations
import hashlib
import json
from datetime import date
from typing import Any
from sam_runtime.database import connection

ENGINE="sam2-rules"
VERSION="assessment-rules-v1"


def assess_gold_record(record: dict[str, Any], today: date | None = None) -> dict[str, dict[str, Any]]:
    today=today or date.today()
    facts=record.get("facts") if isinstance(record.get("facts"),dict) else {}
    evidence=max(0,int(record.get("evidence_count") or 0))
    official=bool(record.get("has_official_primary_evidence"))
    title=(record.get("original_title") or "").strip()
    lifecycle=(record.get("lifecycle_state") or "unknown").lower()
    deadline=facts.get("deadline") or facts.get("closing_date")
    days=None
    if isinstance(deadline,str):
        try: days=(date.fromisoformat(deadline[:10])-today).days
        except ValueError: pass
    relevance=65.0 if title else 0.0
    if any(k in facts for k in ("eligibility","funding","application_url","opportunity_subtype")): relevance=min(100,relevance+15)
    confidence=20.0+min(evidence,5)*10+(25 if official else 0)
    importance=45.0
    subtype=str(facts.get("opportunity_subtype") or facts.get("subtype") or "").lower()
    if subtype in {"scholarship","grant","fellowship","research_position","funding_call"}: importance=70.0
    elif subtype in {"training","internship","award"}: importance=55.0
    urgency=20.0
    if lifecycle in {"closed","withdrawn","superseded","on_hold","archived","expired"}:
        urgency=0.0
    elif days is not None:
        urgency=100.0 if days<=0 else (90.0 if days<=7 else 70.0 if days<=30 else 45.0 if days<=90 else 20.0)
    elif lifecycle in {"closing_soon","open"}: urgency=55.0
    return {
      "relevance":{"score":relevance,"rationale":"Rule-based presence of a title and opportunity-defining facts; not a personalized eligibility judgment."},
      "source_confidence":{"score":min(100,confidence),"rationale":f"{evidence} linked observation(s); official primary evidence={'present' if official else 'absent'}. Authority is not inferred from URL."},
      "importance":{"score":importance,"rationale":f"Conservative subtype heuristic ({subtype or 'unknown'}); no composite score is calculated."},
      "urgency":{"score":urgency,"rationale":f"Lifecycle={lifecycle}; deadline_days={days if days is not None else 'unknown'}."},
    }


def assess_item(database_url: str, item_id: str) -> dict[str, Any]:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT to_jsonb(g) FROM gold_items_current g WHERE item_id=%s",(item_id,))
        row=cur.fetchone()
        if not row: raise ValueError("Gold item not found")
        record=row[0]
        output=assess_gold_record(record)
        fingerprint=hashlib.sha256(json.dumps(record,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
        cur.execute("""INSERT INTO analysis_runs(item_id,analysis_type,engine_name,engine_version,
                    input_fingerprint,status,output_payload,validation_status,finished_at)
                    VALUES (%s,'risk_review',%s,%s,%s,'succeeded',%s::jsonb,'valid',now())
                    RETURNING id""",
                    (item_id,ENGINE,VERSION,fingerprint,json.dumps(output,ensure_ascii=False)))
        run_id=cur.fetchone()[0]
        cur.execute("SELECT observation_id FROM item_observations WHERE item_id=%s", (item_id,))
        for evidence_row in cur.fetchall():
            cur.execute("""INSERT INTO analysis_evidence(analysis_run_id,observation_id,evidence_role,note)
                           VALUES (%s,%s,'input','Linked from the canonical Gold evidence set')
                           ON CONFLICT (analysis_run_id,observation_id,evidence_role) DO NOTHING""",
                        (run_id,evidence_row[0]))
        for dimension,result in output.items():
            cur.execute("""INSERT INTO item_assessments(item_id,assessment_dimension,score,
                        assessment_status,rationale,assessment_origin,analysis_run_id)
                        VALUES (%s,%s,%s,'proposed',%s,'rule',%s)""",
                        (item_id,dimension,result["score"],result["rationale"],run_id))
        return {"analysis_run_id":str(run_id),"item_id":str(item_id),"assessments":output}

def main() -> None:
    import argparse, os, json
    parser=argparse.ArgumentParser(description="Create rule-based assessments for one Gold item")
    parser.add_argument("--item-id",required=True)
    args=parser.parse_args()
    database_url=os.environ.get("SAM_DATABASE_URL","").strip()
    if not database_url: raise SystemExit("SAM_DATABASE_URL is required")
    print(json.dumps(assess_item(database_url,args.item_id),ensure_ascii=False,sort_keys=True))
if __name__=="__main__": main()
