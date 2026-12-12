"""PostgreSQL integration tests for append-only opportunity evidence."""
import os
import unittest
from uuid import uuid4
import psycopg
from sam_runtime.opportunity_evidence import assess_opportunity_evidence
from sam_runtime.opportunity_evidence_repository import persist_opportunity_assessment, OpportunityEvidencePersistenceError

class OpportunityEvidencePersistenceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.dsn=os.environ["SAM_DATABASE_URL"]
 def fixtures(self):
  suffix=uuid4().hex
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   cur.execute("""INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
    VALUES (%s,'Evidence CI Fixture',%s,'test','A','manual','pending','proposed','SAM CI') RETURNING id""",
    (f"evidence-ci-{suffix}",f"{suffix}.evidence.test"))
   source_id=cur.fetchone()[0]
   cur.execute("""INSERT INTO source_observations(source_id,observed_url,canonical_url,content_fingerprint,parser_version,extracted_payload)
    VALUES (%s,%s,%s,%s,'fixture-v1','{}'::jsonb) RETURNING id""",
    (source_id,f"https://{suffix}.evidence.test/call",f"https://{suffix}.evidence.test/call",uuid4().hex*2))
   observation_id=str(cur.fetchone()[0])
   cur.execute("""INSERT INTO items(public_id,original_title,normalized_title)
    VALUES (%s,'Evidence fixture opportunity','evidence fixture opportunity') RETURNING id""",(f"SAM2-EVID-{suffix}",))
   item_id=str(cur.fetchone()[0])
  return item_id,observation_id
 def evidence(self,obs):
  return [{"evidence_id":"fixture-deadline","field_key":"deadline","observation_id":obs,
   "claim_relation":"supports","claim_value":"2027-06-30","source_authority":"official_primary",
   "evidence_role":"primary","opportunity_cycle":"2027","quoted_text":"Applications close 30 June 2027",
   "locator":"fixture paragraph 3","observed_at":"2026-12-01T00:00:00Z"}]
 def test_append_only_assessments_and_evidence_idempotency(self):
  item,obs=self.fixtures(); rows=self.evidence(obs)
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  first=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Synthetic CI evidence review.",authority_reviewed=True)
  second=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Repeat synthetic CI assessment.",authority_reviewed=True)
  self.assertEqual(len(first["evidence_ids"]),1); self.assertEqual(first["evidence_ids"],second["evidence_ids"])
  self.assertEqual(second["supersedes_assessment_id"],first["assessment_id"])
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   cur.execute("SELECT count(*) FROM opportunity_evidence_records WHERE item_id=%s",(item,)); self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM opportunity_verification_assessments WHERE item_id=%s",(item,)); self.assertEqual(cur.fetchone()[0],2)
   cur.execute("SELECT count(*) FROM opportunity_assessment_evidence WHERE assessment_id=%s",(second["assessment_id"],)); self.assertEqual(cur.fetchone()[0],1)
 def test_official_primary_requires_explicit_review_attestation(self):
  item,obs=self.fixtures(); rows=self.evidence(obs)
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  with self.assertRaises(OpportunityEvidencePersistenceError):
   persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="No attestation.")
 def test_immutable_evidence_rejects_mutation(self):
  item,obs=self.fixtures(); rows=self.evidence(obs)
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  result=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Synthetic CI evidence review.",authority_reviewed=True)
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   with self.assertRaises(psycopg.errors.RaiseException):
    cur.execute("UPDATE opportunity_evidence_records SET quoted_text='changed' WHERE id=%s",(result["evidence_ids"][0],))

if __name__=="__main__": unittest.main()
