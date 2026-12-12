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
  first=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Synthetic CI evidence review.",authority_reviewer_ref="ci-reviewer",authority_review_note="Fixture represents the official issuer domain.")
  second=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Repeat synthetic CI assessment.",authority_reviewer_ref="ci-reviewer",authority_review_note="Fixture represents the official issuer domain.")
  self.assertEqual(len(first["evidence_ids"]),1); self.assertEqual(first["evidence_ids"],second["evidence_ids"])
  self.assertEqual(second["supersedes_assessment_id"],first["assessment_id"])
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   cur.execute("SELECT count(*) FROM opportunity_evidence_records WHERE item_id=%s",(item,)); self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM opportunity_verification_assessments WHERE item_id=%s",(item,)); self.assertEqual(cur.fetchone()[0],2)
   cur.execute("SELECT count(*) FROM opportunity_assessment_evidence WHERE assessment_id=%s",(second["assessment_id"],)); self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT authority_reviewed_by,authority_reviewed_at,authority_review_note FROM opportunity_evidence_records WHERE id=%s",(first["evidence_ids"][0],))
   reviewer,reviewed_at,note=cur.fetchone()
   self.assertEqual(reviewer,"ci-reviewer"); self.assertIsNotNone(reviewed_at); self.assertIn("official issuer",note)
 def test_official_primary_requires_explicit_review_attestation(self):
  item,obs=self.fixtures(); rows=self.evidence(obs)
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  with self.assertRaises(OpportunityEvidencePersistenceError):
   persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="No attestation.",authority_review_note="Missing reviewer.")
 def test_official_primary_requires_quote_timestamp_cycle_and_reviewer(self):
  item,obs=self.fixtures(); rows=self.evidence(obs); rows[0]["quoted_text"]=None; rows[0]["locator"]=None
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  with self.assertRaises(OpportunityEvidencePersistenceError):
   persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Missing source locator.",authority_reviewer_ref="ci-reviewer",authority_review_note="Reviewed fixture.")
 def test_database_rejects_unattested_official_primary_evidence(self):
  item,obs=self.fixtures()
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   with self.assertRaises(psycopg.errors.CheckViolation):
    cur.execute("""INSERT INTO opportunity_evidence_records(
      item_id,fact_key,observation_id,evidence_role,source_authority,claim_relation,
      claim_value_json,opportunity_cycle,quoted_text,observed_at
     ) VALUES (%s,'deadline',%s,'primary','official_primary','supports',
      '"2027-06-30"'::jsonb,'2027','Deadline is 30 June 2027','2026-12-01T00:00:00Z')""",(item,obs))
 def test_immutable_evidence_rejects_mutation(self):
  item,obs=self.fixtures(); rows=self.evidence(obs)
  assessment=assess_opportunity_evidence(rows,opportunity_cycle="2027",required_fields=["deadline"])
  result=persist_opportunity_assessment(self.dsn,item_id=item,evidence=rows,assessment=assessment,rationale="Synthetic CI evidence review.",authority_reviewer_ref="ci-reviewer",authority_review_note="Fixture represents the official issuer domain.")
  with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
   with self.assertRaises(psycopg.errors.RaiseException):
    cur.execute("UPDATE opportunity_evidence_records SET quoted_text='changed' WHERE id=%s",(result["evidence_ids"][0],))

if __name__=="__main__": unittest.main()
