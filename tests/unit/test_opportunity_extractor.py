"""Conservative opportunity extraction regression tests."""
import unittest

from sam_runtime.adapters.rss import FeedEntry
from sam_runtime.opportunity_extractor import (
    classify_opportunity_title,
    extract_opportunity_candidate,
    extract_opportunity_candidates,
)


class OpportunityExtractorTests(unittest.TestCase):
    def test_recognizes_supported_explicit_opportunity_types(self):
        cases = {
            "2027 International Scholarship Programme": "scholarship",
            "Postdoctoral Research Fellowship": "fellowship",
            "Research Assistant Position": "research_position",
            "Summer Research Internship": "internship",
            "Summer School Training Programme": "training",
            "Global Biodiversity Award": "award",
            "University Research Grant": "grant",
            "Call for Papers: Molecular Microbiology": "call_for_papers",
            "Research Funding Call 2027": "funding_call",
            "Professional Development Programme": "professional_program",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(classify_opportunity_title(title), expected)

    def test_ordinary_news_is_not_classified(self):
        for title in (
            "University announces new campus",
            "Researchers publish a new paper",
            "Climate change report released",
            "Applications are now open for general membership",
        ):
            with self.subTest(title=title):
                self.assertIsNone(classify_opportunity_title(title))

    def test_extraction_does_not_invent_issuer_eligibility_funding_or_deadline(self):
        entry = FeedEntry(
            title="International Scholarship 2027",
            url="https://discovery.example/call",
            published_text="2026-12-01",
            updated_text=None,
            summary="Apply by 2027-02-01. Full details at issuer site.",
            external_id="x1",
        )
        candidate = extract_opportunity_candidate(entry)
        self.assertEqual(candidate["subtype"], "scholarship")
        self.assertEqual(candidate["canonical_url"], entry.url)
        self.assertNotIn("issuer", candidate)
        self.assertEqual(candidate["eligibility"], {})
        self.assertEqual(candidate["funding"], {})
        self.assertNotIn("deadline", candidate)
        self.assertEqual(candidate["facts"]["discovery.date_mentions"], ["2027-02-01"])

    def test_deduplicates_candidates_and_obeys_limit(self):
        entries = [
            {"title": "Scholarship A", "url": "https://example.test/a"},
            {"title": "Scholarship A", "url": "https://example.test/a"},
            {"title": "Grant B", "url": "https://example.test/b"},
        ]
        candidates = extract_opportunity_candidates(entries, limit=1)
        self.assertEqual(len(candidates), 1)
        with self.assertRaises(ValueError):
            extract_opportunity_candidates(entries, limit=0)


if __name__ == "__main__":
    unittest.main()
