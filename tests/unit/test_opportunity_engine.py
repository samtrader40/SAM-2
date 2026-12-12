import unittest
from datetime import date

from sam_runtime.opportunity_engine import (
    Evidence, duplicate_groups, funding_summary, material_changes,
    normalize_opportunity, validate_opportunity,
)


class OpportunityEngineTests(unittest.TestCase):
    def candidate(self, **updates):
        raw = {
            "title": "Global Molecular Biology Scholarship 2027",
            "issuer": "Example University",
            "host_institution": "Example University",
            "subtype": "scholarship",
            "cycle": "2027",
            "lifecycle_state": "open",
            "opening_date": "2026-10-01",
            "deadline": "2027-02-01",
            "deadline_timezone": "UTC",
            "application_url": "https://apply.example.edu/scholarship",
            "eligibility": {"nationalities": ["all"], "degree_levels": ["master"]},
            "funding": {
                "tuition": {"status": "provided", "amount": 10000, "currency": "USD"},
                "living_stipend": {"status": "provided", "amount": 800, "currency": "USD"},
                "accommodation": {"status": "not_provided"},
                "health_insurance": {"status": "unknown"},
            },
        }
        raw.update(updates)
        return normalize_opportunity(raw, [Evidence("univ", "https://example.edu/call", "primary", official=True)])

    def test_normalizes_and_preserves_unknown_funding(self):
        item = self.candidate()
        self.assertEqual(item.subtype, "scholarship")
        self.assertEqual(item.funding["health_insurance"]["status"], "unknown")
        summary = funding_summary(item)
        self.assertEqual(summary["label"], "not_established")
        self.assertEqual(summary["coverage_assessment"], "incomplete_or_conditional")

    def test_official_primary_and_complete_fields_can_pass_gate(self):
        raw = {
            "title": "Research Fellowship",
            "issuer": "Institute",
            "subtype": "fellowship",
            "lifecycle_state": "open",
            "opening_date": "2026-12-01",
            "deadline": "2027-01-30",
            "application_url": "https://institute.example/apply",
            "eligibility": {"degree_levels": ["master"]},
            "funding": {k: {"status": "provided"} for k in (
                "tuition", "living_stipend", "accommodation", "health_insurance",
                "travel", "research_costs", "dependants_support", "other")},
        }
        item = normalize_opportunity(raw, [Evidence("institute", "https://institute.example/call", "primary", official=True)])
        result = validate_opportunity(item, today=date(2026, 12, 12))
        self.assertTrue(result.valid)
        self.assertTrue(result.deliverable)
        self.assertEqual(item.verification_state, "eligible_for_verified_review")

    def test_third_party_only_is_not_deliverable(self):
        item = normalize_opportunity(
            {"title": "Call", "issuer": "University", "subtype": "grant", "application_url": "https://uni.example/apply"},
            [Evidence("directory", "https://directory.example/call", "discovery", official=False)],
        )
        result = validate_opportunity(item)
        self.assertTrue(result.valid)
        self.assertFalse(result.deliverable)
        self.assertIn("no_official_primary", {issue.code for issue in result.issues})

    def test_invalid_subtype_is_error(self):
        result = validate_opportunity(self.candidate(subtype="random_program"))
        self.assertFalse(result.valid)
        self.assertIn("invalid_subtype", {issue.code for issue in result.issues})

    def test_deadline_before_opening_is_error(self):
        item = self.candidate(opening_date="2027-03-01", deadline="2027-02-01")
        result = validate_opportunity(item)
        self.assertFalse(result.valid)
        self.assertIn("date_order", {issue.code for issue in result.issues})

    def test_expired_opportunity_becomes_closed(self):
        item = self.candidate(deadline="2026-12-01")
        validate_opportunity(item, today=date(2026, 12, 12))
        self.assertEqual(item.lifecycle_state, "closed")

    def test_same_cycle_canonical_url_groups_as_duplicate(self):
        a = self.candidate(canonical_url="https://example.edu/call?cycle=2027")
        b = self.candidate(canonical_url="https://example.edu/call?cycle=2027")
        c = self.candidate(canonical_url="https://example.edu/call?cycle=2028", cycle="2028")
        groups = duplicate_groups([a, b, c])
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(next(iter(groups.values()))), 2)

    def test_new_cycle_is_not_duplicate_when_url_is_same(self):
        a = self.candidate(canonical_url="https://example.edu/call", cycle="2027")
        b = self.candidate(canonical_url="https://example.edu/call", cycle="2028")
        self.assertNotEqual(a.canonical_key, b.canonical_key)

    def test_material_changes_ignore_non_material_copy_edits(self):
        changes = material_changes(
            {"title": "Old title", "deadline": "2027-01-01", "funding": {"tuition": "provided"}},
            {"title": "Corrected title wording", "deadline": "2027-02-01", "funding": {"tuition": "provided"}},
        )
        self.assertEqual(set(changes), {"deadline"})

    def test_bad_urls_are_not_accepted(self):
        item = self.candidate(application_url="javascript:alert(1)")
        self.assertIsNone(item.application_url)


if __name__ == "__main__":
    unittest.main()
