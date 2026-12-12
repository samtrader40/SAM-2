"""Field-scoped deterministic opportunity evidence assessment; no I/O."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime, timezone
import json
from typing import Any, Iterable, Mapping

POLICY_VERSION = "opportunity-evidence-v1"
REQUIRED_FIELDS = (
 "issuer","host_institution","cycle","eligibility.nationalities","eligibility.degree_levels",
 "opening_date","deadline","deadline_timezone","application_url",
 "funding.tuition","funding.living_stipend","funding.accommodation","funding.health_insurance",
 "funding.travel","funding.research_costs","funding.dependants_support","funding.other",
)
AUTHORITIES={"unknown","discovery_only","supporting_only","official_primary"}
ROLES={"discovery","primary","supporting","contradictory","update"}
RELATIONS={"supports","contradicts","context"}

@dataclass(frozen=True)
class FieldAssessment:
 field_key: str
 status: str
 value: Any=None
 evidence_ids: tuple[str,...]=()
 reason: str=""

@dataclass(frozen=True)
class OpportunityEvidenceAssessment:
 overall_status: str
 opportunity_cycle: str|None
 fields: dict[str,FieldAssessment]
 policy_version: str=POLICY_VERSION
 def as_dict(self):
  return {"overall_status":self.overall_status,"opportunity_cycle":self.opportunity_cycle,"policy_version":self.policy_version,
   "fields":{k:{"status":v.status,"value":v.value,"evidence_ids":list(v.evidence_ids),"reason":v.reason} for k,v in self.fields.items()}}

def _date(value):
 if value is None: return None
 if isinstance(value,datetime): return value.date()
 if isinstance(value,date): return value
 try: return date.fromisoformat(str(value)[:10])
 except (TypeError,ValueError): return None

def _same_value(a,b):
 return json.dumps(a,sort_keys=True,ensure_ascii=False,default=str)==json.dumps(b,sort_keys=True,ensure_ascii=False,default=str)

def assess_opportunity_evidence(evidence: Iterable[Mapping[str,Any]], *, opportunity_cycle: str|None,
 as_of: date|None=None, required_fields: Iterable[str]=REQUIRED_FIELDS) -> OpportunityEvidenceAssessment:
 """Verify only explicit field claims backed by cycle-matched official-primary evidence.

 Evidence rows require evidence_id, field_key, claim_relation, claim_value,
 source_authority, evidence_role and opportunity_cycle. Authority is never
 inferred from URL, domain, or a role label.
 """
 as_of=as_of or datetime.now(timezone.utc).date()
 rows=[dict(x) for x in evidence]
 results={}
 for key in required_fields:
  relevant=[r for r in rows if r.get("field_key")==key]
  if not relevant:
   results[key]=FieldAssessment(key,"unknown",reason="No field-scoped evidence.")
   continue
  usable=[]; stale=False; wrong_cycle=False
  for r in relevant:
   if r.get("source_authority") not in AUTHORITIES or r.get("evidence_role") not in ROLES or r.get("claim_relation") not in RELATIONS: continue
   if opportunity_cycle is None or r.get("opportunity_cycle") is None or str(r["opportunity_cycle"])!=str(opportunity_cycle):
    wrong_cycle=True; continue
   expiry=_date(r.get("valid_until"))
   if expiry is not None and expiry<as_of:
    stale=True; continue
   usable.append(r)
  official=[r for r in usable if r.get("source_authority")=="official_primary" and r.get("evidence_role") in {"primary","update"}]
  contradictions=[r for r in official if r.get("claim_relation")=="contradicts"]
  supported=[r for r in official if r.get("claim_relation")=="supports" and "claim_value" in r]
  if key=="cycle":
   cycle_matches=[r for r in supported if str(r["claim_value"])==str(opportunity_cycle)]
   if len(cycle_matches)!=len(supported): wrong_cycle=True
   supported=cycle_matches
  distinct=[]
  for r in supported:
   if not any(_same_value(r["claim_value"],p["claim_value"]) for p in distinct): distinct.append(r)
  ids=tuple(str(r["evidence_id"]) for r in usable if r.get("evidence_id"))
  if contradictions or len(distinct)>1:
   results[key]=FieldAssessment(key,"conflicted",evidence_ids=ids,reason="Official primary evidence contains a contradiction or incompatible values.")
  elif len(distinct)==1:
   results[key]=FieldAssessment(key,"verified",value=distinct[0]["claim_value"],
    evidence_ids=tuple(str(r["evidence_id"]) for r in official if r.get("evidence_id")),
    reason="Explicitly supported by cycle-matched official primary evidence.")
  elif stale:
   results[key]=FieldAssessment(key,"stale",evidence_ids=ids,reason="Only expired evidence is available.")
  elif wrong_cycle:
   results[key]=FieldAssessment(key,"review_required",evidence_ids=ids,reason="Evidence cycle is missing or does not match this opportunity cycle.")
  else:
   results[key]=FieldAssessment(key,"unknown",evidence_ids=ids,reason="No eligible official primary evidence supports this field.")
 statuses={x.status for x in results.values()}
 overall=("conflicted" if "conflicted" in statuses else "review_required" if "review_required" in statuses
  else "stale" if "stale" in statuses else "verified" if statuses=={"verified"} else "incomplete")
 return OpportunityEvidenceAssessment(overall,opportunity_cycle,results)
