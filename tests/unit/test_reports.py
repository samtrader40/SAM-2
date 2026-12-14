import unittest
from sam_runtime.reports import render_html,fetch_gold

class ReportTests(unittest.TestCase):
 def test_html_escapes_source_controlled_text(self):
  output=render_html([{"original_title":"<img src=x>","arabic_summary":"A & B","lifecycle_state":"open","evidence_count":2}])
  self.assertNotIn("<img src=x>",output)
  self.assertIn("&lt;img",output)
  self.assertIn("A &amp; B",output)
 def test_html_is_arabic_first(self):
  output=render_html([])
  self.assertIn("lang='ar' dir='rtl'",output)
if __name__=="__main__":unittest.main()
