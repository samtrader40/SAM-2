import io
import unittest
from unittest.mock import patch

from sam_runtime.reviewer_server import ReviewerSecurityMiddleware


class ReviewerSecurityMiddlewareTests(unittest.TestCase):
    def request(self, method="GET", path="/api/me", headers=None, body=b"", app=None):
        captured = {}
        def start_response(status, response_headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = dict(response_headers)
        def downstream(environ, start_response):
            captured["called"] = True
            start_response("200 OK", [("Content-Type", "application/json")])
            return [b"{}"]
        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": path,
            "HTTP_HOST": "review.example.test",
            "CONTENT_LENGTH": str(len(body)),
            "CONTENT_TYPE": "application/json" if method in {"POST", "PATCH"} else "",
            "wsgi.input": io.BytesIO(body),
            "wsgi.url_scheme": "https",
            **(headers or {}),
        }
        with patch.dict("os.environ", {"SAM_REVIEW_ALLOWED_HOSTS": "review.example.test"}):
            response = b"".join(ReviewerSecurityMiddleware(app or downstream)(environ, start_response))
        return captured, response

    def test_rejects_unsupported_methods(self):
        response, body = self.request(method="DELETE")
        self.assertEqual(response["status"], "405 Method Not Allowed")
        self.assertNotIn("called", response)

    def test_rejects_missing_json_content_type(self):
        response, _ = self.request(method="POST", headers={"CONTENT_TYPE": "text/plain"}, body=b"{}")
        self.assertEqual(response["status"], "415 Unsupported Media Type")

    def test_rejects_oversized_request_before_application(self):
        response, _ = self.request(method="POST", body=b"x" * (256 * 1024 + 1))
        self.assertEqual(response["status"], "413 Payload Too Large")
        self.assertNotIn("called", response)

    def test_rejects_untrusted_host(self):
        response, _ = self.request(headers={"HTTP_HOST": "attacker.example"})
        self.assertEqual(response["status"], "400 Bad Request")

    def test_rejects_cross_origin_browser_request(self):
        response, _ = self.request(headers={"HTTP_ORIGIN": "https://attacker.example"})
        self.assertEqual(response["status"], "403 Forbidden")

    def test_adds_security_headers_and_hsts_only_on_https(self):
        response, _ = self.request()
        self.assertEqual(response["status"], "200 OK")
        self.assertEqual(response["headers"]["X-Frame-Options"], "DENY")
        self.assertEqual(response["headers"]["Referrer-Policy"], "no-referrer")
        self.assertIn("Strict-Transport-Security", response["headers"])

    def test_does_not_add_hsts_on_plain_http(self):
        response, _ = self.request(headers={"wsgi.url_scheme": "http"})
        self.assertNotIn("Strict-Transport-Security", response["headers"])

    def test_non_loopback_mode_requires_https(self):
        captured = {}
        def start(status, headers, exc_info=None):
            captured["status"] = status
        app = ReviewerSecurityMiddleware(lambda environ, start_response: [b"ok"], require_https=True)
        environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/", "HTTP_HOST": "review.example.test",
                   "wsgi.url_scheme": "http"}
        with patch.dict("os.environ", {"SAM_REVIEW_ALLOWED_HOSTS": "review.example.test"}):
            b"".join(app(environ, start))
        self.assertEqual(captured["status"], "400 Bad Request")


if __name__ == "__main__":
    unittest.main()
