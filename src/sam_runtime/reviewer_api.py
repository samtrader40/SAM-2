"""Small authenticated JSON API and browser reviewer console; no publishing routes."""
from __future__ import annotations
import json
import os
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server
from typing import Any
from sam_runtime.config import Settings
from sam_runtime.database import connection
from sam_runtime.opportunity_review import (
    claim_next_opportunity_review_task, record_opportunity_review_decision,
)
from sam_runtime.reviewer_auth import AuthenticationError, authenticate, resolve_session, revoke_session
from sam_runtime.reviewer_admin import (
    ReviewerAdminError, create_reviewer, update_reviewer,
    revoke_reviewer_sessions, list_reviewers, list_admin_events,
)
from sam_runtime.reviewer_security import (
    list_security_events, list_security_alerts, list_incidents,
    create_incident, update_incident, incident_history,
)

_MAX_BODY = 256 * 1024
_CONSOLE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SAM-2 Reviewer Console</title>
<style>body{font:15px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#172b45}input,textarea,select,button{font:inherit;padding:.55rem;margin:.25rem}button{cursor:pointer}section{border:1px solid #ccd6e0;border-radius:10px;padding:1rem;margin:1rem 0}.muted{color:#536579}.field{border-top:1px solid #ddd;padding:.6rem 0}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>
<h1>SAM-2 · Opportunity Review</h1><p class="muted">Authenticated review workspace. Decisions are auditable and do not publish content.</p>
<section id="login"><h2>Sign in</h2><input id="username" autocomplete="username" placeholder="Username"><input id="password" type="password" autocomplete="current-password" placeholder="Password"><button onclick="login()">Sign in</button><p id="loginmsg"></p></section>
<section id="workspace" hidden><p id="who"></p><button onclick="logout()">Sign out</button> <button onclick="loadQueue()">Refresh queue</button><div id="queue"></div><div id="detail"></div><section id="admin" hidden><h2>Reviewer administration</h2><h3>Create account</h3><input id="newusername" placeholder="Username"><input id="newdisplay" placeholder="Display name"><input id="newpassword" type="password" placeholder="Temporary password (12+ characters)"><select id="newrole"><option value="reader">Reader</option><option value="reviewer">Reviewer</option><option value="admin">Administrator</option></select><input id="newreason" placeholder="Reason (5–500 characters)"><button onclick="createUser()">Create account</button><p id="adminmsg"></p><h3>Accounts</h3><div id="users"></div><h3>Administrative audit</h3><button onclick="loadAudit()">Refresh audit</button><div id="audit"></div><h3>Security monitoring</h3><button onclick="loadSecurity()">Refresh security status</button><div id="securityalerts"></div><div id="securityincidents"></div><h3>Recent security events</h3><div id="securityevents"></div></section></section>
<script>
let token=null,active=null;
async function api(path,method='GET',body){const r=await fetch('/api'+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:'Bearer '+token}:{})},...(body?{body:JSON.stringify(body)}:{})});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d}
async function login(){try{const d=await api('/login','POST',{username:username.value,password:password.value});token=d.access_token;loginbox(false);who.textContent=d.user.display_name+' · '+d.user.role;document.getElementById('admin').hidden=d.user.role!=='admin';await loadQueue();if(d.user.role==='admin'){await loadAdminUsers();await loadAudit();await loadSecurity()}}catch(e){loginmsg.textContent=e.message}}
function loginbox(on){document.getElementById('login').hidden=!on;document.getElementById('workspace').hidden=on}
async function logout(){try{await api('/logout','POST',{})}catch(e){}token=null;active=null;loginbox(true);queue.innerHTML='';detail.innerHTML=''}
async function loadQueue(){try{const d=await api('/reviews');queue.innerHTML='<h2>Review queue</h2>'+d.tasks.map(t=>'<section><b>'+esc(t.title)+'</b><p>'+esc(t.public_id)+' · '+esc(t.status)+' · '+esc(t.priority)+'</p><button onclick="claim(\''+t.id+'\')">Claim and review</button> <button onclick="historyView(&quot;'+t.id+'&quot;)">Review history</button></section>').join('')||'<p>No pending reviews.</p>'}catch(e){queue.textContent=e.message}}
async function claim(id){try{active=await api('/reviews/'+id+'/claim','POST',{});render()}catch(e){alert(e.message)}}
function render(){const a=active;let h='<h2>'+esc(a.title)+'</h2><p>'+esc(a.public_id)+' · cycle '+esc(a.opportunity_cycle||'unknown')+' · '+esc(a.automated_status)+'</p><h3>Field evidence</h3>';for(const [k,v] of Object.entries(a.field_results||{})){const ev=(a.evidence[k]||[]).map(x=>'<li>'+esc(x.source_authority)+' · '+esc(x.evidence_role)+' · '+esc(x.quoted_text||x.locator||'No excerpt')+'</li>').join('');h+='<div class="field"><b>'+esc(k)+'</b> — '+esc(v.status||'unknown')+'<ul>'+ev+'</ul><label>Disposition <select id="d_'+esc(k)+'"><option value="">Select disposition</option><option value="confirm">Confirm</option><option value="challenge">Challenge</option><option value="request_evidence">Request evidence</option></select></label><input id="r_'+esc(k)+'" placeholder="Field rationale"></div>'}h+='<h3>Decision</h3><select id="decision"><option value="defer">Defer</option><option value="return_for_changes">Return for changes</option><option value="reject">Reject</option><option value="approve_verified">Approve verified</option></select><textarea id="rationale" placeholder="Decision rationale"></textarea><button onclick="decide()">Submit decision</button><p id="decisionmsg"></p>';detail.innerHTML=h}
async function decide(){try{const field_decisions=Object.entries(active.field_results||{}).filter(([field_key,v])=>document.getElementById('d_'+field_key).value!=='').map(([field_key,v])=>({field_key,disposition:document.getElementById('d_'+field_key).value,rationale:document.getElementById('r_'+field_key).value,evidence_ids:(active.evidence[field_key]||[]).filter(x=>x.source_authority==='official_primary').map(x=>x.id)}));const d=await api('/reviews/'+active.task_id+'/decision','POST',{claim_token:active.claim_token,decision:document.getElementById('decision').value,rationale:document.getElementById('rationale').value,field_decisions});decisionmsg.textContent='Recorded: '+d.decision;active=null;detail.innerHTML='';await loadQueue()}catch(e){decisionmsg.textContent=e.message}}

async function loadAdminUsers(){try{const d=await api('/admin/users');users.innerHTML=d.users.map(u=>'<section><b>'+esc(u.display_name)+'</b> · '+esc(u.username)+'<p>Role: '+esc(u.role)+' · Enabled: '+u.enabled+' · Active sessions: '+u.active_sessions+'</p><input id="name_'+u.id+'" value="'+esc(u.display_name)+'" placeholder="Display name"><select id="role_'+u.id+'"><option value="reader" '+(u.role==='reader'?'selected':'')+'>Reader</option><option value="reviewer" '+(u.role==='reviewer'?'selected':'')+'>Reviewer</option><option value="admin" '+(u.role==='admin'?'selected':'')+'>Administrator</option></select><label><input type="checkbox" id="enabled_'+u.id+'" '+(u.enabled?'checked':'')+'> Enabled</label><input id="password_'+u.id+'" type="password" placeholder="New password (optional)"><input id="reason_'+u.id+'" placeholder="Reason (required)"><button onclick="saveUser(\''+u.id+'\')">Save account</button><button onclick="revokeUserSessions(\''+u.id+'\')">Revoke sessions</button></section>').join('')||'<p>No accounts.</p>'}catch(e){adminmsg.textContent=e.message}}
async function createUser(){try{await api('/admin/users','POST',{username:newusername.value,display_name:newdisplay.value,password:newpassword.value,role:newrole.value,reason:newreason.value});adminmsg.textContent='Account created';newusername.value='';newdisplay.value='';newpassword.value='';newreason.value='';await loadAdminUsers();await loadAudit()}catch(e){adminmsg.textContent=e.message}}
async function saveUser(id){try{await api('/admin/users/'+id,'PATCH',{display_name:document.getElementById('name_'+id).value,role:document.getElementById('role_'+id).value,enabled:document.getElementById('enabled_'+id).checked,password:document.getElementById('password_'+id).value||null,reason:document.getElementById('reason_'+id).value});adminmsg.textContent='Account updated; existing sessions revoked where required';await loadAdminUsers();await loadAudit()}catch(e){adminmsg.textContent=e.message}}
async function revokeUserSessions(id){try{const reason=prompt('Reason for revoking all sessions (minimum 5 characters):');if(!reason)return;const d=await api('/admin/users/'+id+'/revoke-sessions','POST',{reason});adminmsg.textContent='Revoked sessions: '+d.revoked_sessions;await loadAdminUsers();await loadAudit()}catch(e){adminmsg.textContent=e.message}}
async function loadAudit(){try{const d=await api('/admin/audit');audit.innerHTML=d.events.map(e=>'<section><b>'+esc(e.event_type)+'</b><p>Actor: '+esc(e.actor_username||'bootstrap')+' · Target: '+esc(e.target_username||'unknown')+' · '+esc(e.occurred_at)+'</p><p>'+esc(e.reason)+'</p><pre>'+esc(JSON.stringify(e.details,null,2))+'</pre></section>').join('')||'<p>No audit events.</p>'}catch(e){audit.textContent=e.message}}
async function loadSecurity(){try{const [a,i,e]=await Promise.all([api('/admin/security/alerts'),api('/admin/security/incidents'),api('/admin/security/events?limit=50')]);securityalerts.innerHTML='<h4>Active threshold alerts (15-minute window)</h4>'+a.alerts.map(x=>'<section><b>'+esc(x.title)+'</b><p>'+esc(x.subject)+' · '+x.count+' failed attempts · '+esc(x.severity)+'</p><button class="open-incident" data-category="'+esc(x.category)+'" data-subject="'+esc(x.subject)+'">Create incident</button></section>').join('')||'<p>No active threshold alerts.</p>';document.getElementById('securityalerts').querySelectorAll('.open-incident').forEach(button=>button.addEventListener('click',()=>openIncident(button.dataset.category,button.dataset.subject)));securityincidents.innerHTML='<h4>Incident register</h4>'+i.incidents.map(x=>'<section><b>'+esc(x.title)+'</b><p>'+esc(x.status)+' · '+esc(x.severity)+' · occurrences '+x.occurrence_count+'</p><p>Subject fingerprint: '+esc(x.subject_hash)+'</p><p>'+esc(x.resolution)+'</p>'+(x.status==='open'?'<button class="incident-ack" data-id="'+x.id+'">Acknowledge</button>':'')+(x.status!=='resolved'?'<button class="incident-resolve" data-id="'+x.id+'">Resolve</button>':'')+' <button class="incident-history" data-id="'+x.id+'">History</button></section>').join('')||'<p>No incidents recorded.</p>';document.getElementById('securityincidents').querySelectorAll('.incident-ack').forEach(button=>button.addEventListener('click',()=>incidentAction(button.dataset.id,'acknowledged')));document.getElementById('securityincidents').querySelectorAll('.incident-resolve').forEach(button=>button.addEventListener('click',()=>incidentAction(button.dataset.id,'resolved')));document.getElementById('securityincidents').querySelectorAll('.incident-history').forEach(button=>button.addEventListener('click',()=>incidentHistory(button.dataset.id)));securityevents.innerHTML=e.events.map(x=>'<section><b>'+esc(x.event_type)+'</b> · '+esc(x.severity)+'<p>'+esc(x.occurred_at)+' · '+esc(x.username||x.actor_username||'system')+' · '+esc(x.client_ip||'IP not recorded')+'</p></section>').join('')||'<p>No security events.</p>'}catch(e){securityevents.textContent=e.message}}\nasync function openIncident(category,subject){try{const reason=prompt('Reason for opening this incident (minimum 5 characters):');if(!reason)return;await api('/admin/security/incidents','POST',{category,subject,reason});await loadSecurity()}catch(e){alert(e.message)}}
async function incidentAction(id,status){try{const reason=prompt('Reason for '+status+' this incident (minimum 5 characters):');if(!reason)return;await api('/admin/security/incidents/'+id,'PATCH',{status,reason});await loadSecurity()}catch(e){alert(e.message)}}
async function incidentHistory(id){try{const d=await api('/admin/security/incidents/'+id+'/history');detail.innerHTML='<h2>Incident history</h2>'+d.history.map(x=>'<section><b>'+esc(x.event_type)+'</b><p>'+esc(x.actor_username||'system')+' · '+esc(x.occurred_at)+'</p><p>'+esc(x.reason)+'</p></section>').join('')||'<p>No incident events.</p>'}catch(e){detail.textContent=e.message}}
async function historyView(id){try{const d=await api('/reviews/'+id+'/history');detail.innerHTML='<h2>Review history</h2>'+d.history.map(x=>'<section><b>'+esc(x.decision)+'</b><p>'+esc(x.reviewer_ref)+' · '+esc(x.decided_at)+'</p><p>'+esc(x.rationale)+'</p></section>').join('')||'<p>No decisions recorded.</p>'}catch(e){detail.textContent=e.message}}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
</script></html>"""

class ReviewAPI:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def __call__(self, environ: dict[str, Any], start_response):
        method, path = environ.get("REQUEST_METHOD","GET"), environ.get("PATH_INFO","/")
        try:
            if method == "GET" and path == "/":
                return self._respond(start_response, "200 OK", _CONSOLE, "text/html; charset=utf-8")
            body = self._body(environ)
            if method == "POST" and path == "/api/login":
                result = authenticate(self.database_url, username=body.get("username",""), password=body.get("password",""), client_ip=environ.get("REMOTE_ADDR"))
                return self._json(start_response, "200 OK", result)
            token = self._bearer(environ)
            user = resolve_session(self.database_url, token) if token else None
            if not user:
                return self._json(start_response, "401 Unauthorized", {"error":"Authentication required"})
            if method == "POST" and path == "/api/logout":
                revoke_session(self.database_url, token)
                return self._json(start_response, "200 OK", {"revoked":True})
            if method == "GET" and path == "/api/me":
                return self._json(start_response, "200 OK", {"user":user})
            if path.startswith("/api/admin/"):
                self._require_role(user, {"admin"})
                admin_parts = path.strip("/").split("/")
                if method == "GET" and path == "/api/admin/users":
                    return self._json(start_response, "200 OK",
                        {"users": list_reviewers(self.database_url)})
                if method == "POST" and path == "/api/admin/users":
                    account = create_reviewer(
                        self.database_url, actor_id=user["id"],
                        username=body.get("username",""),
                        display_name=body.get("display_name",""),
                        password=body.get("password",""),
                        role=body.get("role","reader"),
                        reason=body.get("reason",""),
                    )
                    return self._json(start_response, "201 Created", {"user":account})
                if len(admin_parts) == 4 and admin_parts[:3] == ["api","admin","users"] and method == "PATCH":
                    account = update_reviewer(
                        self.database_url, actor_id=user["id"], target_id=admin_parts[3],
                        display_name=body.get("display_name"),
                        role=body.get("role"), enabled=body.get("enabled"),
                        password=body.get("password"), reason=body.get("reason",""),
                    )
                    return self._json(start_response, "200 OK", {"user":account})
                if len(admin_parts) == 5 and admin_parts[:3] == ["api","admin","users"] and admin_parts[4] == "revoke-sessions" and method == "POST":
                    count = revoke_reviewer_sessions(
                        self.database_url, actor_id=user["id"], target_id=admin_parts[3],
                        reason=body.get("reason",""),
                    )
                    return self._json(start_response, "200 OK", {"revoked_sessions":count})
                if method == "GET" and path == "/api/admin/audit":
                    query = parse_qs(environ.get("QUERY_STRING", ""))
                    limit = int(query.get("limit", ["50"])[0])
                    offset = int(query.get("offset", ["0"])[0])
                    return self._json(start_response, "200 OK",
                        {"events": list_admin_events(self.database_url, limit=limit, offset=offset)})
                if method == "GET" and path == "/api/admin/security/events":
                    query = parse_qs(environ.get("QUERY_STRING", ""))
                    limit = int(query.get("limit", ["50"])[0])
                    offset = int(query.get("offset", ["0"])[0])
                    return self._json(start_response, "200 OK",
                        {"events": list_security_events(self.database_url, limit=limit, offset=offset)})
                if method == "GET" and path == "/api/admin/security/alerts":
                    return self._json(start_response, "200 OK",
                        {"alerts": list_security_alerts(self.database_url)})
                if method == "GET" and path == "/api/admin/security/incidents":
                    query = parse_qs(environ.get("QUERY_STRING", ""))
                    limit = int(query.get("limit", ["50"])[0])
                    offset = int(query.get("offset", ["0"])[0])
                    return self._json(start_response, "200 OK",
                        {"incidents": list_incidents(self.database_url, limit=limit, offset=offset)})
                if method == "POST" and path == "/api/admin/security/incidents":
                    incident = create_incident(
                        self.database_url, actor_id=user["id"],
                        category=body.get("category", ""), subject=body.get("subject", ""),
                        reason=body.get("reason", ""),
                    )
                    return self._json(start_response, "201 Created", {"incident": incident})
                if len(admin_parts) == 5 and admin_parts[:4] == ["api","admin","security","incidents"] and method == "PATCH":
                    incident = update_incident(
                        self.database_url, actor_id=user["id"], incident_id=admin_parts[4],
                        status=body.get("status", ""), reason=body.get("reason", ""),
                    )
                    return self._json(start_response, "200 OK", {"incident": incident})
                if len(admin_parts) == 6 and admin_parts[:4] == ["api","admin","security","incidents"] and admin_parts[5] == "history" and method == "GET":
                    return self._json(start_response, "200 OK",
                        {"history": incident_history(self.database_url, admin_parts[4])})
                return self._json(start_response, "404 Not Found", {"error":"Not found"})
            if method == "GET" and path == "/api/reviews":
                if user["role"] not in {"admin","reviewer","reader"}:
                    return self._json(start_response, "403 Forbidden", {"error":"Insufficient permission"})
                with connection(self.database_url) as conn, conn.cursor() as cur:
                    cur.execute("""SELECT t.id,t.status,t.priority,t.reason,i.public_id,i.original_title
                        FROM review_tasks t JOIN items i ON i.id=t.item_id
                        WHERE t.task_type='opportunity_verification' AND t.assessment_id IS NOT NULL
                          AND t.status IN ('pending','in_progress')
                        ORDER BY CASE t.priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'normal' THEN 2 ELSE 3 END,t.created_at
                        LIMIT 100""")
                    tasks=[{"id":str(r[0]),"status":r[1],"priority":r[2],"reason":r[3],"public_id":r[4],"title":r[5]} for r in cur.fetchall()]
                return self._json(start_response,"200 OK",{"tasks":tasks})
            parts=path.strip("/").split("/")
            if len(parts)==4 and parts[:2]==["api","reviews"] and parts[3]=="claim" and method=="POST":
                self._require_role(user,{"admin","reviewer"})
                task=claim_next_opportunity_review_task(self.database_url,reviewer_ref=user["id"],task_id=parts[2])
                if task is None: return self._json(start_response,"409 Conflict",{"error":"Task is not available"})
                task["evidence"]=self._evidence(task["assessment_id"])
                return self._json(start_response,"200 OK",task)
            if len(parts)==4 and parts[:2]==["api","reviews"] and parts[3]=="decision" and method=="POST":
                self._require_role(user,{"admin","reviewer"})
                result=record_opportunity_review_decision(self.database_url,task_id=parts[2],
                    reviewer_ref=user["id"],claim_token=body.get("claim_token"),
                    decision=body.get("decision",""),rationale=body.get("rationale",""),
                    field_decisions=body.get("field_decisions",[]))
                return self._json(start_response,"201 Created",result)
            if len(parts)==4 and parts[:2]==["api","reviews"] and parts[3]=="history" and method=="GET":
                with connection(self.database_url) as conn, conn.cursor() as cur:
                    cur.execute("""SELECT d.id,d.reviewer_ref,d.decision,d.rationale,d.decided_at,d.supersedes_decision_id
                        FROM opportunity_review_decisions d WHERE d.review_task_id=%s ORDER BY d.decided_at DESC""",(parts[2],))
                    history=[{"id":str(r[0]),"reviewer_ref":r[1],"decision":r[2],"rationale":r[3],
                              "decided_at":r[4].isoformat(),"supersedes_decision_id":str(r[5]) if r[5] else None} for r in cur.fetchall()]
                return self._json(start_response,"200 OK",{"history":history})
            return self._json(start_response,"404 Not Found",{"error":"Not found"})
        except AuthenticationError as exc:
            return self._json(start_response,"401 Unauthorized",{"error":str(exc)})
        except PermissionError as exc:
            return self._json(start_response,"403 Forbidden",{"error":str(exc)})
        except (ValueError,TypeError,json.JSONDecodeError):
            return self._json(start_response,"400 Bad Request",{"error":"Invalid request"})
        except Exception:
            return self._json(start_response,"400 Bad Request",{"error":"Request could not be completed"})

    def _evidence(self, assessment_id: str) -> dict[str,list[dict[str,Any]]]:
        with connection(self.database_url) as conn, conn.cursor() as cur:
            cur.execute("""SELECT e.id,e.fact_key,e.evidence_role,e.source_authority,e.quoted_text,e.locator,
                                  e.observed_at,e.opportunity_cycle
                FROM opportunity_assessment_evidence ae JOIN opportunity_evidence_records e ON e.id=ae.evidence_id
                WHERE ae.assessment_id=%s ORDER BY e.fact_key,e.recorded_at DESC""",(assessment_id,))
            out={}
            for r in cur.fetchall():
                out.setdefault(r[1],[]).append({"id":str(r[0]),"source_authority":r[3],"evidence_role":r[2],
                    "quoted_text":r[4],"locator":r[5],"observed_at":r[6].isoformat() if r[6] else None,
                    "opportunity_cycle":r[7]})
            return out

    @staticmethod
    def _require_role(user, allowed):
        if user["role"] not in allowed: raise PermissionError("This action requires reviewer permissions")

    @staticmethod
    def _bearer(environ):
        value=environ.get("HTTP_AUTHORIZATION","")
        scheme,_,token=value.partition(" ")
        return token.strip() if scheme.lower()=="bearer" and token.strip() else None

    @staticmethod
    def _body(environ):
        length=int(environ.get("CONTENT_LENGTH") or 0)
        if length<0 or length>_MAX_BODY: raise ValueError("Request too large")
        raw=environ["wsgi.input"].read(length) if length else b"{}"
        value=json.loads(raw or b"{}")
        if not isinstance(value,dict): raise ValueError("JSON object required")
        return value

    @staticmethod
    def _respond(start_response,status,body,content_type):
        data=body.encode("utf-8")
        start_response(status,[("Content-Type",content_type),("Content-Length",str(len(data))),
            ("X-Content-Type-Options","nosniff"),("Cache-Control","no-store"),
            ("Content-Security-Policy","default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'")])
        return [data]

    @classmethod
    def _json(cls,start_response,status,data):
        return cls._respond(start_response,status,json.dumps(data,ensure_ascii=False),"application/json; charset=utf-8")

def dev_main():
    """Loopback-only development server; never use this for production."""
    settings=Settings.from_env()
    host=os.getenv("SAM_REVIEW_HOST","127.0.0.1")
    port=int(os.getenv("SAM_REVIEW_PORT","8080"))
    if host not in {"127.0.0.1","::1","localhost"}:
        raise SystemExit("Development server is loopback-only; use sam2-review-api with a trusted TLS proxy")
    with make_server(host,port,ReviewAPI(settings.database_url)) as server:
        print(f"SAM-2 reviewer API DEVELOPMENT server listening on {host}:{port}")
        server.serve_forever()

if __name__=="__main__": dev_main()
