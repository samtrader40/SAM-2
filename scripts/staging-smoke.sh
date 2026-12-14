#!/usr/bin/env bash
set -euo pipefail
: "${SAM_DATABASE_URL:?SAM_DATABASE_URL is required}"
sam2-ready
python -m compileall -q src/sam_runtime tests/unit
python -m unittest discover -s tests/unit -v
python - <<'PY'
import os
from sam_runtime.database import connection
with connection(os.environ["SAM_DATABASE_URL"]) as conn, conn.cursor() as cur:
    cur.execute("""SELECT
      to_regclass('public.silver_observation_records'),
      to_regclass('public.gold_item_snapshots'),
      to_regclass('public.gold_items_current'),
      to_regclass('public.opportunity_review_decisions')""")
    row=cur.fetchone()
    if any(value is None for value in row):
        raise SystemExit("Required schema contract missing")
    cur.execute("SELECT count(*) FROM public.sources WHERE status='active'")
    print({"schema":"ok","active_sources":cur.fetchone()[0]})
PY
sam2-preflight-staging
