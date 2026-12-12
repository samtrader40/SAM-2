"""Security boundary and RSS/Atom parser regression tests."""
import socket
import unittest
from unittest.mock import patch

from sam_runtime.security import UnsafeDestination, resolve_public_target
from sam_runtime.adapters.rss import FeedParseError, parse_feed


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


class FeedParserTests(unittest.TestCase):
    def test_parses_rss_and_atom(self):
        rss = b'<rss><channel><item><title>Grant</title><link>https://example.org/g</link><pubDate>2026-01-01</pubDate><description>Open call</description><guid>g1</guid></item></channel></rss>'
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Paper</title><link href="https://example.org/p"/><published>2026-02-01</published><id>p1</id></entry></feed>'
        self.assertEqual(parse_feed(rss)[0].title, "Grant")
        self.assertEqual(parse_feed(atom)[0].url, "https://example.org/p")

    def test_rejects_entity_expansion_payload(self):
        malicious = b'<!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;">]><rss><channel><item><title>&lol2;</title></item></channel></rss>'
        with self.assertRaises(FeedParseError):
            parse_feed(malicious)

    def test_caps_entries_and_ignores_entries_without_titles(self):
        feed = b'<rss><channel><item><title>A</title></item><item><description>no title</description></item><item><title>B</title></item></channel></rss>'
        self.assertEqual([x.title for x in parse_feed(feed, max_entries=1)], ["A"])


if __name__ == "__main__":
    unittest.main()
