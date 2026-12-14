"""Read-only report export from the Gold projection."""
from __future__ import annotations
import argparse, html, json, os
from pathlib import Path
from sam_runtime.database import connection

def fetch_gold(database_url: str, limit: int=200) -> list[dict]:
    if not 1<=limit<=1000: raise ValueError("limit must be 1..1000")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("""SELECT to_jsonb(g) FROM gold_items_current g
                       ORDER BY updated_at DESC NULLS LAST LIMIT %s""",(limit,))
        return [r[0] for r in cur.fetchall()]

def render_html(records: list[dict]) -> str:
    rows=[]
    for r in records:
        title=html.escape(str(r.get("arabic_title") or r.get("original_title") or "Untitled"))
        summary=html.escape(str(r.get("arabic_summary") or ""))
        state=html.escape(str(r.get("lifecycle_state") or "unknown"))
        rows.append(f"<article><h2>{title}</h2><p>{summary}</p><small>{state} · {int(r.get('evidence_count') or 0)} evidence records</small></article>")
    return "<!doctype html><html lang='ar' dir='rtl'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>SAM-2 Intelligence</title><style>body{font:16px system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;background:#f5f7fa;color:#14243a}article{background:white;padding:1rem;margin:1rem 0;border:1px solid #dce3eb;border-radius:8px}small{color:#52657a}</style><h1>SAM-2 | موجز الفرص والمعرفة</h1>"+"".join(rows)+"</html>"

def main():
    p=argparse.ArgumentParser();p.add_argument("--format",choices=("json","html"),default="json");p.add_argument("--limit",type=int,default=200);p.add_argument("--output",default="-");a=p.parse_args()
    db=os.environ.get("SAM_DATABASE_URL","")
    if not db: raise SystemExit("SAM_DATABASE_URL is required")
    records=fetch_gold(db,a.limit)
    content=json.dumps(records,ensure_ascii=False,indent=2) if a.format=="json" else render_html(records)
    if a.output=="-": print(content)
    else: Path(a.output).write_text(content,encoding="utf-8")
if __name__=="__main__":main()
