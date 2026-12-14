import unittest
from sam_runtime.source_scope import load_scope,is_excluded_data_family
class SourceScopeTests(unittest.TestCase):
 def test_arab_league_scope_has_22_unique_members(self):
  self.assertEqual(len(load_scope()["arab_league_members"]),22)
 def test_out_of_scope_weather_data_is_excluded(self):
  self.assertTrue(is_excluded_data_family("weather_forecasts"))
  self.assertFalse(is_excluded_data_family("education_and_opportunities"))
if __name__=="__main__":unittest.main()
