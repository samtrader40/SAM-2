import unittest
from datetime import date
from sam_runtime.opportunity_evidence import assess_opportunity_evidence, REQUIRED_FIELDS

class OpportunityEvidenceTests(unittest.TestCase):
 def row(self,**updates):
  v={"evidence_id":"e1","field_key":"deadline","claim_relation":"supports","claim_value":"2027-06-30",
   "source_authority":"official_primary","evidence_role":"primary","opportunity_cycle":"2027","observed_at":"2026-12-01"}
  v.update(updates); return v
 def test_official_primary_verifies_only_explicit_field(self):
  r=assess_opportunity_evidence([self.row()],opportunity_cycle="2027",as_of=date(2026,12,12),required_fields=["deadline","issuer"])
  self.assertEqual(r.fields["deadline"].status,"verified"); self.assertEqual(r.fields["deadline"].value,"2027-06-30")
  self.assertEqual(r.fields["issuer"].status,"unknown"); self.assertEqual(r.overall_status,"incomplete")
 def test_discovery_only_cannot_verify(self):
  r=assess_opportunity_evidence([self.row(source_authority="discovery_only",evidence_role="discovery")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"unknown")
 def test_evidence_for_other_field_has_no_effect(self):
  r=assess_opportunity_evidence([self.row(field_key="issuer",claim_value="University")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"unknown")
 def test_conflicting_official_primary_values_conflict(self):
  r=assess_opportunity_evidence([self.row(evidence_id="a"),self.row(evidence_id="b",claim_value="2027-07-15")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.overall_status,"conflicted")
 def test_explicit_contradiction_conflicts(self):
  r=assess_opportunity_evidence([self.row(),self.row(evidence_id="b",claim_relation="contradicts",claim_value="2027-07-15")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.overall_status,"conflicted")
 def test_stale_and_wrong_cycle_never_verify(self):
  r=assess_opportunity_evidence([self.row(valid_until="2026-12-01")],opportunity_cycle="2027",as_of=date(2026,12,12),required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"stale")
  r=assess_opportunity_evidence([self.row(opportunity_cycle="2026")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"review_required")
 def test_cycle_claim_must_match_target_cycle(self):
  r=assess_opportunity_evidence([self.row(field_key="cycle",claim_value="2026")],opportunity_cycle="2027",required_fields=["cycle"])
  self.assertEqual(r.fields["cycle"].status,"review_required")
 def test_supporting_source_does_not_verify(self):
  r=assess_opportunity_evidence([self.row(source_authority="supporting_only",evidence_role="supporting")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"unknown")
 def test_missing_cycle_never_verifies(self):
  r=assess_opportunity_evidence([self.row(opportunity_cycle=None)],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"review_required")
 def test_authority_is_not_inferred(self):
  r=assess_opportunity_evidence([self.row(source_authority="unknown")],opportunity_cycle="2027",required_fields=["deadline"])
  self.assertEqual(r.fields["deadline"].status,"unknown")
 def test_complete_required_field_set_only_can_verify_when_all_supported(self):
  rows=[self.row(field_key=k,evidence_id=k,claim_value=("2027" if k=="cycle" else "documented")) for k in REQUIRED_FIELDS]
  self.assertEqual(assess_opportunity_evidence(rows,opportunity_cycle="2027").overall_status,"verified")

if __name__=="__main__": unittest.main()
