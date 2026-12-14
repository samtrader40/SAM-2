"""Read-only Arabic-first reports over the Gold projection and its assessments."""
from __future__ import annotations
import argparse
import html
import json
import os
from pathlib import Path
from sam_runtime.database import connection


def fetch_gold(database_url: str, limit: int = 200) -> list[dict]:
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be 1..1000")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT to_jsonb(g) FROM gold_items_current g
               ORDER BY updated_at DESC NULLS LAST LIMIT %s""",
            (limit,),
        )
        return [row[0] for row in cur.fetchall()]


def render_html(records: list[dict]) -> str:
    rows = []
    for record in records:
        title = html.escape(str(record.get("arabic_title") or record.get("original_title") or "Untitled"))
        summary = html.escape(str(record.get("arabic_summary") or ""))
        state = html.escape(str(record.get("lifecycle_state") or "unknown"))
        evidence_count = int(record.get("evidence_count") or 0)
        assessments = record.get("assessments") if isinstance(record.get("assessments"), dict) else {}
        scores = []
        for dimension, assessment in assessments.items():
            if isinstance(assessment, dict) and assessment.get("score") is not None:
                label = html.escape(str(dimension))
                score = html.escape(str(assessment["score"]))
                scores.append(f"<span>{label}: {score}/100</span>")
        score_html = " · ".join(scores)
        rows.append(
            f"<article><h2>{title}</h2><p>{summary}</p>"
            f"<small>{state} · {evidence_count} evidence records</small>"
            f"<p>{score_html}</p></article>"
        )
    return (
        "<!doctype html><html lang='ar' dir='rtl'><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width'>"
        "<title>SAM-2 Intelligence</title>"
        "<style>body{font:16px system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;"
        "background:#f5f7fa;color:#14243a}article{background:white;padding:1rem;margin:1rem 0;"
        "border:1px solid #dce3eb;border-radius:8px}small{color:#52657a}</style>"
        "<h1>SAM-2 | موجز الفرص والمعرفة</h1>" + "".join(rows) + "</html>"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=("json", "html"), default="json")
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()
    database_url = os.environ.get("SAM_DATABASE_URL", "").strip()
    if not database_url:
        raise SystemExit("SAM_DATABASE_URL is required")
    records = fetch_gold(database_url, args.limit)
    output = json.dumps(records, ensure_ascii=False, indent=2) if args.format == "json" else render_html(records)
    if args.output == "-":
        print(output)
    else:
        Path(args.output).write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
