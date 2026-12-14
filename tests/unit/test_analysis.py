import unittest
from datetime import date
from sam_runtime.analysis import assess_gold_record

class AssessmentRuleTests(unittest.TestCase):
    def test_dimensions_are_independent(self):
        out=assess_gold_record({"original_title":"Research call","facts":{"subtype":"grant","deadline":"2027-01-10"},"evidence_count":2,"has_official_primary_evidence":True},date(2026,12,14))
        self.assertEqual(set(out),{"relevance","source_confidence","importance","urgency"})
        self.assertGreater(out["source_confidence"]["score"],50)
        self.assertEqual(out["urgency"]["score"],70)
    def test_closed_items_are_not_marked_urgent(self):
        out=assess_gold_record({"original_title":"Closed call","lifecycle_state":"closed","facts":{"deadline":"2026-12-13"}},date(2026,12,14))
        self.assertEqual(out["urgency"]["score"],0)
    def test_no_deadline_does_not_invent_one(self):
        out=assess_gold_record({"original_title":"Call","facts":{},"evidence_count":0},date(2026,12,14))
        self.assertIn("unknown",out["urgency"]["rationale"])
        self.assertEqual(out["source_confidence"]["score"],20)
    def test_no_title_reduces_relevance(self):
        self.assertEqual(assess_gold_record({"facts":{}},date(2026,12,14))["relevance"]["score"],0)

if __name__=="__main__": unittest.main()
