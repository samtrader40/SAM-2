"""Explicitly gated Telegram publisher for human-approved Gold records."""
from __future__ import annotations
import argparse, html, json, os
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from sam_runtime.database import connection


def approved_messages(database_url: str, limit: int=10) -> list[dict]:
    if not 1<=limit<=100: raise ValueError("limit must be 1..100")
    with connection(database_url) as conn, conn.cursor() as cur:
        cur.execute("""WITH latest_review AS (
             SELECT DISTINCT ON (t.item_id) t.item_id,d.decision,d.decided_at
               FROM opportunity_review_decisions d
               JOIN review_tasks t ON t.id=d.review_task_id
              ORDER BY t.item_id,d.decided_at DESC,d.id DESC
           ), latest_verification AS (
             SELECT DISTINCT ON (item_id) item_id,overall_status
               FROM opportunity_verification_assessments
              ORDER BY item_id,assessed_at DESC,id DESC
           )
           SELECT g.item_id,g.original_title,g.arabic_title,g.arabic_summary,
                  g.facts->>'application_url',g.facts->>'deadline'
             FROM gold_items_current g
             JOIN latest_review r ON r.item_id=g.item_id AND r.decision='approve_verified'
             JOIN latest_verification v ON v.item_id=g.item_id AND v.overall_status='verified'
            ORDER BY g.updated_at DESC NULLS LAST LIMIT %s""",(limit,))
        return [{"item_id":str(r[0]),"title":r[2] or r[1],"summary":r[3],
                 "application_url":r[4],"deadline":r[5]} for r in cur.fetchall()]


def render_message(item: dict) -> str:
    title=html.escape(str(item.get("title") or ""))
    summary=html.escape(str(item.get("summary") or ""))
    deadline=html.escape(str(item.get("deadline") or "غير محدد"))
    url=item.get("application_url")
    link=f'<a href="{html.escape(str(url),quote=True)}">رابط التقديم</a>' if isinstance(url,str) and url.startswith(("https://","http://")) else "رابط التقديم غير متاح"
    return f"<b>{title}</b>\n{summary}\nالموعد النهائي: {deadline}\n{link}"


def send_message(token: str, chat_id: str, text: str, timeout: int=15) -> dict:
    import urllib.parse
    url=f"https://api.telegram.org/bot{token}/sendMessage"
    body=urllib.parse.urlencode({"chat_id":chat_id,"text":text,"parse_mode":"HTML","disable_web_page_preview":"true"}).encode()
    req=Request(url,data=body,headers={"Content-Type":"application/x-www-form-urlencoded"},method="POST")
    with urlopen(req,timeout=timeout) as response:
        payload=json.loads(response.read(65536).decode("utf-8"))
    if not payload.get("ok"): raise RuntimeError("Telegram API rejected message")
    return {"message_id":payload.get("result",{}).get("message_id")}


def main():
    p=argparse.ArgumentParser(description="Publish only verified and human-approved Gold items")
    p.add_argument("--limit",type=int,default=10);p.add_argument("--dry-run",action="store_true")
    a=p.parse_args()
    db=os.getenv("SAM_DATABASE_URL","").strip()
    if not db: raise SystemExit("SAM_DATABASE_URL is required")
    items=approved_messages(db,a.limit)
    enabled=os.getenv("SAM_TELEGRAM_PUBLISH_ENABLED","false").lower()=="true"
    token=os.getenv("SAM_TELEGRAM_BOT_TOKEN","").strip()
    chat=os.getenv("SAM_TELEGRAM_CHAT_ID","").strip()
    if not a.dry_run and (not enabled or not token or not chat):
        raise SystemExit("Publishing is disabled; set explicit enable flag and credentials")
    for item in items:
        message=render_message(item)
        if a.dry_run: print(json.dumps({"item_id":item["item_id"],"message":message},ensure_ascii=False))
        else: print(json.dumps({"item_id":item["item_id"],**send_message(token,chat,message)}))
if __name__=="__main__": main()
