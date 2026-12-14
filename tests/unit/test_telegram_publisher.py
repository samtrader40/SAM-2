import unittest
from sam_runtime.telegram_publisher import render_message

class TelegramPublisherTests(unittest.TestCase):
    def test_message_escapes_untrusted_html(self):
        msg=render_message({"title":"<script>","summary":"A & B","deadline":None,"application_url":"https://example.org/app"})
        self.assertNotIn("<script>",msg)
        self.assertIn("&lt;script&gt;",msg)
        self.assertIn("A &amp; B",msg)
        self.assertIn("https://example.org/app",msg)
    def test_unsafe_link_is_not_rendered(self):
        msg=render_message({"title":"Call","application_url":"javascript:alert(1)"})
        self.assertNotIn("javascript:",msg)
        self.assertIn("غير متاح",msg)
if __name__=="__main__":unittest.main()
