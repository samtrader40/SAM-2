"""Security boundary and RSS/Atom parser regression tests."""
import os
import socket
import unittest
from unittest.mock import patch

from sam_runtime.security import UnsafeDestination, resolve_public_target
from sam_runtime.adapters.rss import FeedParseError, parse_feed
from sam_runtime.transport import FetchError, _PinnedHTTP


def dns_answer(ip):
    return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))]


class URLPolicyTests(unittest.TestCase):
    def test_accepts_public_https_and_preserves_query(self):
        target = resolve_public_target("https://example.org/feed?a=1",
                                       resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(target.host, "example.org")
        self.assertEqual(target.path_and_query, "/feed?a=1")
        self.assertEqual(target.addresses, ("93.184.216.34",))

    def test_rejects_private_dns_answer_even_if_another_answer_is_public(self):
        def mixed(*args, **kwargs):
            return dns_answer("93.184.216.34") + dns_answer("127.0.0.1")
        with self.assertRaises(UnsafeDestination):
            resolve_public_target("https://example.org", resolver=mixed)

    def test_rejects_ip_literals_credentials_http_and_nonstandard_ports(self):
        for url in ("https://127.0.0.1/", "https://user:pass@example.org/",
                    "http://example.org/", "https://example.org:8443/"):
            with self.subTest(url=url), self.assertRaises(UnsafeDestination):
                resolve_public_target(url, resolver=lambda *a, **k: dns_answer("93.184.216.34"))

    def test_rejects_localhost_and_control_characters(self):
        for url in ("https://localhost/", "https://x.local/", "https://example.org/\n"):
            with self.subTest(url=url), self.assertRaises(UnsafeDestination):
                resolve_public_target(url, resolver=lambda *a, **k: dns_answer("93.184.216.34"))

    def test_validates_all_ipv6_dns_answers(self):
        def answers(*args, **kwargs):
            return [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:4700:4700::1111", 443, 0, 0))]
        target = resolve_public_target("https://example.org", resolver=answers)
        self.assertEqual(target.addresses, ("2606:4700:4700::1111",))


    def test_rejects_private_ipv4_mapped_ipv6(self):
        def mapped(*args, **kwargs):
            return [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::ffff:127.0.0.1", 443, 0, 0))]
        with self.assertRaises(UnsafeDestination):
            resolve_public_target("https://example.org", resolver=mapped)

    def test_dns_failure_fails_closed(self):
        def broken(*args, **kwargs):
            raise socket.gaierror("private resolver detail")
        with self.assertRaises(UnsafeDestination):
            resolve_public_target("https://example.org", resolver=broken)

    @patch("sam_runtime.transport.socket.create_connection")
    def test_transport_connects_to_pinned_ip_not_hostname(self, create_connection):
        class Peer:
            def getpeername(self):
                return ("93.184.216.34", 443)
            def close(self):
                pass
        create_connection.return_value = Peer()
        conn = _PinnedHTTP("example.org", 443, "93.184.216.34", 5)
        conn.connect()
        create_connection.assert_called_once()
        self.assertEqual(create_connection.call_args.args[0], ("93.184.216.34", 443))
        conn.close()

    @patch("sam_runtime.transport.socket.create_connection")
    def test_transport_rejects_peer_address_mismatch(self, create_connection):
        class Peer:
            def getpeername(self):
                return ("127.0.0.1", 443)
            def close(self):
                pass
        create_connection.return_value = Peer()
        conn = _PinnedHTTP("example.org", 443, "93.184.216.34", 5)
        with self.assertRaises(FetchError):
            conn.connect()

class FeedParserTests(unittest.TestCase):
    def test_parses_rss_and_atom(self):
        rss = b'<rss><channel><item><title>Grant</title><link>https://example.org/g</link><pubDate>2026-01-01</pubDate><description>Open call</description><guid>g1</guid></item></channel></rss>'
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Paper</title><link href="https://example.org/p"/><published>2026-02-01</published><id>p1</id></entry></feed>'
        self.assertEqual(parse_feed(rss)[0].title, "Grant")
        self.assertEqual(parse_feed(atom)[0].url, "https://example.org/p")
        unsafe = b"<rss><channel><item><title>X</title><link>javascript:alert(1)</link></item></channel></rss>"
        self.assertIsNone(parse_feed(unsafe)[0].url)
        with self.assertRaises(FeedParseError):
            parse_feed(b"<rss><channel>")
        with self.assertRaises(FeedParseError):
            parse_feed(atom, expected_format="rss")
        with self.assertRaises(FeedParseError):
            parse_feed(rss, expected_format="atom")

    def test_rejects_entity_expansion_payload(self):
        malicious = b'<!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;">]><rss><channel><item><title>&lol2;</title></item></channel></rss>'
        with self.assertRaises(FeedParseError):
            parse_feed(malicious)

    def test_caps_entries_and_ignores_entries_without_titles(self):
        feed = b'<rss><channel><item><title>A</title></item><item><description>no title</description></item><item><title>B</title></item></channel></rss>'
        self.assertEqual([x.title for x in parse_feed(feed, max_entries=1)], ["A"])




    def test_rejects_oversized_and_excessive_node_feeds(self):
        with self.assertRaises(FeedParseError):
            parse_feed(b"x" * (10 * 1024 * 1024 + 1))
        many_nodes = b"<rss><channel>" + (b"<item/>" * 100001) + b"</channel></rss>"
        with self.assertRaises(FeedParseError):
            parse_feed(many_nodes)

class TransportTests(unittest.TestCase):
    def _response(self, status, headers, body=b""):
        class Response:
            def __init__(self):
                self.status = status
                self._body = body
            def getheaders(self):
                return list(headers.items())
            def read(self, amount=-1):
                if not self._body:
                    return b""
                value = self._body[:amount] if amount >= 0 else self._body
                self._body = self._body[len(value):]
                return value
        return Response()

    def test_redirect_is_followed_only_after_resolving_new_host(self):
        from sam_runtime.transport import fetch_bounded
        responses = [
            self._response(302, {"Location": "https://other.example/feed"}),
            self._response(200, {"Content-Type": "application/rss+xml"}, b"<rss/>"),
        ]
        class Connection:
            def __init__(self, host, port, address, timeout):
                self.host = host
                self.response = responses.pop(0)
            def request(self, method, path, headers):
                captured_headers.append((self.host, dict(headers)))
            def getresponse(self):
                return self.response
            def close(self):
                pass
        hosts = []
        captured_headers = []
        def resolver(host, port, **kwargs):
            hosts.append(host)
            return dns_answer("93.184.216.34")
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            result = fetch_bounded("https://example.org/feed", max_bytes=1024,
                                  timeout_seconds=5, etag='"source-etag"', resolver=resolver)
        self.assertEqual(result.status, 200)
        self.assertEqual(hosts, ["example.org", "other.example"])
        self.assertIn("If-None-Match", captured_headers[0][1])
        self.assertNotIn("If-None-Match", captured_headers[1][1])

    def test_https_downgrade_redirect_is_rejected(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(302, {"Location": "http://example.org/plain"})
        class Connection:
            def __init__(self, *args):
                pass
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "unsafe_redirect")

    def test_declared_oversized_response_is_rejected_before_read(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(200, {"Content-Type": "application/rss+xml", "Content-Length": "2048"})
        class Connection:
            def __init__(self, *args):
                pass
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "response_too_large")

    def test_conditional_headers_are_sent(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(200, {"Content-Type": "application/rss+xml"}, b"<rss/>")
        captured = {}
        class Connection:
            def __init__(self, *args):
                pass
            def request(self, method, path, headers):
                captured.update(headers)
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            fetch_bounded("https://example.org/feed", max_bytes=1024, timeout_seconds=5,
                          etag='"v2"', last_modified="Wed, 21 Oct 2015 07:28:00 GMT",
                          resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(captured["If-None-Match"], '"v2"')
        self.assertIn("If-Modified-Since", captured)



    def test_tls_connection_preserves_hostname_for_sni(self):
        from sam_runtime.transport import _PinnedHTTPS
        class RawSocket:
            def getpeername(self):
                return ("93.184.216.34", 443)
            def close(self):
                pass
        class Context:
            def wrap_socket(self, raw, server_hostname):
                self.server_hostname = server_hostname
                return raw
        context = Context()
        with patch.dict(os.environ, {"HTTPS_PROXY": "http://127.0.0.1:8080", "HTTP_PROXY": "http://127.0.0.1:8080"}), \
             patch("sam_runtime.transport.socket.create_connection", return_value=RawSocket()) as create_connection, \
             patch("sam_runtime.transport.ssl.create_default_context", return_value=context):
            conn = _PinnedHTTPS("example.org", 443, "93.184.216.34", 5)
            conn.connect()
            self.assertEqual(context.server_hostname, "example.org")
            self.assertEqual(create_connection.call_args.args[0], ("93.184.216.34", 443))
            conn.close()

    def test_tls_certificate_failure_is_terminal(self):
        import ssl
        from sam_runtime.transport import fetch_bounded
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=ssl.SSLCertVerificationError()):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "tls_validation")


    def test_compressed_response_is_rejected(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(200, {
            "Content-Type": "application/rss+xml", "Content-Encoding": "gzip"
        }, b"compressed")
        class Connection:
            def __init__(self, *args):
                pass
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "unsupported_content_encoding")

    def test_redirect_limit_is_enforced(self):
        from sam_runtime.transport import fetch_bounded
        responses = [self._response(302, {"Location": "/one"}), self._response(302, {"Location": "/two"})]
        hosts = []
        class Connection:
            def __init__(self, host, port, address, timeout):
                self.response = responses.pop(0)
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return self.response
            def close(self):
                pass
        def resolver(host, port, **kwargs):
            hosts.append(host)
            return dns_answer("93.184.216.34")
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024, timeout_seconds=5, max_redirects=1, resolver=resolver)
        self.assertEqual(raised.exception.failure_class, "unsafe_redirect")
        self.assertEqual(len(hosts), 2)

    def test_socket_timeout_is_classified_as_timeout(self):
        import socket as socket_module
        from sam_runtime.transport import fetch_bounded
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=socket_module.timeout()):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024, timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "timeout")

    def test_actual_stream_overflow_is_rejected_without_content_length(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(200, {"Content-Type": "application/rss+xml"}, b"x" * 1500)
        class Connection:
            def __init__(self, *args):
                self.sock = None
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024, timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "response_too_large")

    def test_retry_after_parser_supports_seconds_dates_and_caps(self):
        from datetime import datetime, timezone
        from sam_runtime.transport import parse_retry_after
        now = datetime(2026, 12, 12, 9, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(parse_retry_after("120", now=now), 120)
        self.assertEqual(parse_retry_after("99999", now=now), 3600)
        self.assertEqual(parse_retry_after("Sat, 12 Dec 2026 09:02:00 GMT", now=now), 120)
        self.assertIsNone(parse_retry_after("not-a-date", now=now))

    def test_shutdown_event_interrupts_stream_between_body_reads(self):
        from threading import Event
        from sam_runtime.transport import fetch_bounded
        stopped = Event()
        class Response:
            status = 200
            def __init__(self):
                self.calls = 0
            def getheaders(self):
                return [("Content-Type", "application/rss+xml")]
            def read(self, amount=-1):
                self.calls += 1
                stopped.set()
                return b"first-chunk"
        response = Response()
        class Connection:
            sock = None
            def __init__(self, *args):
                pass
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, cancel_event=stopped,
                              resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "transient_network")
        self.assertEqual(response.calls, 1)

    def test_shutdown_event_aborts_before_dns_or_network_access(self):
        from threading import Event
        from sam_runtime.transport import fetch_bounded
        stopped = Event()
        stopped.set()
        with patch("sam_runtime.transport.resolve_public_target") as resolve:
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024,
                              timeout_seconds=5, cancel_event=stopped)
        self.assertEqual(raised.exception.failure_class, "transient_network")
        self.assertIn("shutdown", raised.exception.safe_message.lower())
        resolve.assert_not_called()

    def test_http_429_preserves_bounded_retry_after(self):
        from sam_runtime.transport import fetch_bounded
        response = self._response(429, {"Retry-After": "90"})
        class Connection:
            def __init__(self, *args):
                pass
            def request(self, *args, **kwargs):
                pass
            def getresponse(self):
                return response
            def close(self):
                pass
        with patch("sam_runtime.transport._PinnedHTTPS", side_effect=Connection):
            with self.assertRaises(FetchError) as raised:
                fetch_bounded("https://example.org/feed", max_bytes=1024, timeout_seconds=5, resolver=lambda *a, **k: dns_answer("93.184.216.34"))
        self.assertEqual(raised.exception.failure_class, "rate_limited")
        self.assertEqual(raised.exception.retry_after_seconds, 90)

if __name__ == "__main__":
    unittest.main()
