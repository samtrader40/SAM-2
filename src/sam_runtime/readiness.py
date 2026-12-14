"""Read-only database/schema readiness probe for containers and staging."""
from __future__ import annotations
import json, os
from sam_runtime.database import connection

REQUIRED_RELATIONS=(
 "public.sources","public.source_observations","public.items",
 "public.silver_observation_records","public.gold_item_snapshots",
 "public.gold_items_current","public.opportunity_review_decisions",
 "public.publication_deliveries",
)

def collect_readiness(database_url: str) -> dict:
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("SELECT 1")
        database_ok=cur.fetchone()[0]==1
        cur.execute("SELECT name, to_regclass(name)::text FROM unnest(%s::text[]) AS rel(name)", (list(REQUIRED_RELATIONS),))
        rows=cur.fetchall()
    missing=[name for name,value in rows if value is None]
    return {"status":"ready" if database_ok and not missing else "blocked",
            "database":"ok" if database_ok else "failed","missing_relations":missing}

def main() -> None:
    database_url=os.environ.get("SAM_DATABASE_URL","").strip()
    if not database_url:
        print(json.dumps({"status":"unavailable","error":"SAM_DATABASE_URL_missing"}))
        raise SystemExit(2)
    try: result=collect_readiness(database_url)
    except Exception:
        print(json.dumps({"status":"unavailable","error":"readiness_probe_failed"}))
        raise SystemExit(2)
    print(json.dumps(result,separators=(",",":")))
    raise SystemExit(0 if result["status"]=="ready" else 1)

if __name__=="__main__": main()
