import unittest

from sam_runtime.silver_gold import normalize_payload


class SilverNormalizationTests(unittest.TestCase):
    def test_complete_payload_is_accepted(self):
        normalized, state, issues = normalize_payload({
            "title": "  Official   Research Call ",
            "url": "https://example.org/call",
            "summary": "Details",
            "publisher": "Agency",
        })
        self.assertEqual(state, "accepted")
        self.assertEqual(issues, [])
        self.assertEqual(normalized["normalized"]["title"], "Official Research Call")

    def test_missing_noncritical_fields_require_review(self):
        _, state, issues = normalize_payload({"title": "Call"})
        self.assertEqual(state, "needs_review")
        self.assertEqual(set(issues), {"missing_canonical_url", "missing_summary"})

    def test_missing_title_is_rejected(self):
        _, state, issues = normalize_payload({"url": "https://example.org"})
        self.assertEqual(state, "rejected")
        self.assertIn("missing_title", issues)

    def test_original_payload_is_preserved(self):
        raw = {"title": "Call", "url": "https://example.org", "custom": {"x": 1}}
        normalized, _, _ = normalize_payload(raw)
        self.assertEqual(normalized["original"], raw)


if __name__ == "__main__":
    unittest.main()
