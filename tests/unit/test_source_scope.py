import tempfile
import unittest
from pathlib import Path

from sam_runtime.source_scope import country_codes_by_region, is_excluded_data_family, load_scope


class SourceScopeTests(unittest.TestCase):
    def test_arab_league_scope_has_22_unique_members(self):
        scope = load_scope()
        self.assertEqual(len(scope["arab_league_members"]), 22)
        self.assertEqual(len({item["iso2"] for item in scope["arab_league_members"]}), 22)

    def test_all_approved_regions_have_country_definitions(self):
        regions = country_codes_by_region()
        self.assertEqual(set(regions), {"all_arab_league_members", "east_asia", "south_asia", "all_europe"})
        self.assertEqual(len(regions["east_asia"]), 5)
        self.assertEqual(len(regions["south_asia"]), 8)
        self.assertGreaterEqual(len(regions["all_europe"]), 44)
        self.assertIn("CN", regions["east_asia"])
        self.assertIn("IN", regions["south_asia"])
        self.assertIn("GB", regions["all_europe"])

    def test_source_family_and_domain_checklists_are_present(self):
        scope = load_scope()
        self.assertEqual(len(scope["source_domains"]), 3)
        self.assertGreaterEqual(len(scope["required_source_families"]), 7)
        self.assertIn("local_language", scope["collection_languages"])

    def test_out_of_scope_weather_data_is_excluded(self):
        self.assertTrue(is_excluded_data_family("weather_forecasts"))
        self.assertTrue(is_excluded_data_family("meteorological_observations"))
        self.assertFalse(is_excluded_data_family("education_and_opportunities"))


if __name__ == "__main__":
    unittest.main()
