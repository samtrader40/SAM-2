import io
import unittest
from unittest.mock import patch
from sam_runtime.reviewer_api import ReviewAPI

class ReviewerAPITests(unittest.TestCase):
    def request(self, path, method="GET", headers=None, body=b""):
        captured={}
        def start(status, response_headers):
            captured["status"]=status
            captured["headers"]=dict(response_headers)
        environ={"PATH_INFO":path,"REQUEST_METHOD":method,"CONTENT_LENGTH":str(len(body)),
                 "wsgi.input":io.BytesIO(body),**(headers or {})}
        payload=b"".join(ReviewAPI("unused")(environ,start))
        return captured,payload

    def test_api_requires_bearer_session_before_database_access(self):
        response,payload=self.request("/api/reviews")
        self.assertEqual(response["status"],"401 Unauthorized")
        self.assertIn(b"Authentication required",payload)
        self.assertEqual(response["headers"]["Cache-Control"],"no-store")

    def test_console_is_served_without_database_access(self):
        response,payload=self.request("/")
        self.assertEqual(response["status"],"200 OK")
        self.assertIn(b"SAM-2 Reviewer Console",payload)
        self.assertIn(b"Field evidence",payload)
        self.assertIn("Content-Security-Policy",response["headers"])

    def test_security_console_does_not_embed_untrusted_subjects_in_inline_handlers(self):
        response,payload=self.request("/")
        self.assertEqual(response["status"],"200 OK")
        self.assertIn(b'data-subject=',payload)
        self.assertNotIn(b'onclick="openIncident(',payload)

    def test_reader_cannot_access_administration_api(self):
        with patch("sam_runtime.reviewer_api.resolve_session", return_value={
            "id":"00000000-0000-0000-0000-000000000001",
            "username":"read.only","display_name":"Read Only","role":"reader"
        }):
            response,payload=self.request("/api/admin/users",headers={"HTTP_AUTHORIZATION":"Bearer synthetic-valid-token"})
        self.assertEqual(response["status"],"403 Forbidden")
        self.assertIn(b"This action requires reviewer permissions",payload)


    def test_reader_cannot_access_security_monitoring_api(self):
        with patch("sam_runtime.reviewer_api.resolve_session", return_value={
            "id":"00000000-0000-0000-0000-000000000001",
            "username":"read.only","display_name":"Read Only","role":"reader"
        }):
            response,payload=self.request(
                "/api/admin/security/events",
                headers={"HTTP_AUTHORIZATION":"Bearer synthetic-valid-token"},
            )
        self.assertEqual(response["status"],"403 Forbidden")
        self.assertIn(b"This action requires reviewer permissions",payload)

    def test_admin_security_events_route_returns_event_feed(self):
        with patch("sam_runtime.reviewer_api.resolve_session", return_value={
            "id":"00000000-0000-0000-0000-000000000002",
            "username":"security.admin","display_name":"Security Admin","role":"admin"
        }), patch("sam_runtime.reviewer_api.list_security_events", return_value=[
            {"id":1,"event_type":"auth.login_failure","severity":"warning"}
        ]) as event_list:
            response,payload=self.request(
                "/api/admin/security/events",
                headers={"HTTP_AUTHORIZATION":"Bearer synthetic-admin-token"},
            )
        self.assertEqual(response["status"],"200 OK")
        self.assertIn(b"auth.login_failure",payload)
        event_list.assert_called_once()

    def test_login_route_rejects_bad_credentials_without_leaking_details(self):
        response,payload=self.request("/api/login","POST",body=b'{"username":"","password":""}')
        self.assertEqual(response["status"],"401 Unauthorized")
        self.assertIn(b"Invalid username or password",payload)

if __name__=="__main__": unittest.main()
