"""PostgreSQL integration test for guarded, idempotent feed evidence capture."""
import os
import socket
import ssl
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4

import psycopg

from sam_runtime.database import (
    RunNotEligible, claim_one, finish_run, get_endpoint_validators, persist_observation,
    save_endpoint_validators,
)



@contextmanager
def local_https_feed(body: bytes):
    """Serve a trusted local HTTPS fixture while mapping the pinned test IP to loopback."""
    import sam_runtime.transport as transport

    with tempfile.TemporaryDirectory() as directory:
        cert = os.path.join(directory, "fixture-cert.pem")
        key = os.path.join(directory, "fixture-key.pem")
        subprocess.run(
            [
                "openssl", "req", "-x509", "-newkey", "rsa:2048",
                "-keyout", key, "-out", cert, "-days", "1", "-nodes",
                "-subj", "/CN=example.org",
                "-addext", "subjectAltName=DNS:example.org",
            ],
            check=True, capture_output=True, text=True,
        )

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.server.request_count += 1
                self.send_response(200)
                self.send_header("Content-Type", "application/rss+xml; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("ETag", '"worker-fixture-v1"')
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.request_count = 0
        server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_context.load_cert_chain(certfile=cert, keyfile=key)
        server.socket = server_context.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        original_create_connection = socket.create_connection
        original_context_factory = ssl.create_default_context
        client_context = original_context_factory(cafile=cert)
        original_resolver = transport.resolve_public_target

        class PinnedPeerSocket(socket.socket):
            def __init__(self, connected):
                super().__init__(fileno=connected.detach())

            def getpeername(self):
                return ("93.184.216.34", 443)

        def local_connect(_address, timeout=None, source_address=None):
            connected = original_create_connection(
                ("127.0.0.1", server.server_port), timeout, source_address
            )
            return PinnedPeerSocket(connected)

        def fixture_dns(url, **kwargs):
            def resolver(_host, port, **_resolver_kwargs):
                return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]
            return original_resolver(url, resolver=resolver, **kwargs)

        try:
            with (
                patch("sam_runtime.transport.socket.create_connection", side_effect=local_connect),
                patch("sam_runtime.transport.ssl.create_default_context", return_value=client_context),
                patch("sam_runtime.transport.resolve_public_target", side_effect=fixture_dns),
            ):
                yield server
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


class CollectionDatabaseIntegrationTests(unittest.TestCase):
    def test_governed_worker_capture_is_lease_guarded_and_idempotent(self):
        dsn = os.environ["SAM_DATABASE_URL"]
        suffix = uuid4().hex
        source_key = f"collection-integration-{suffix}"
        worker_id = f"integration-worker-{suffix}"
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO sources(
                       source_key,name,canonical_domain,source_class,authority_tier,
                       access_method,terms_review_status,status,owner_label
                   ) VALUES (%s,%s,%s,'test','A','manual','approved','testing','SAM CI')
                   RETURNING id""",
                (source_key, "Collection Integration Source", f"{suffix}.example.org"),
            )
            source_id = str(cur.fetchone()[0])
            cur.execute(
                """INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
                   SELECT %s, review_type, 'approved', 'sam-ci'
                   FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type)""",
                (source_id,),
            )
            cur.execute(
                """INSERT INTO source_endpoints(
                       source_id,endpoint_key,display_name,endpoint_type,endpoint_url,
                       access_method,adapter_key,parser_key,parser_version,
                       lifecycle_state,enabled
                   ) VALUES (%s,'feed','CI Feed','rss','https://example.org/feed',
                             'rss_atom','rss-v1','rss','rss-atom-v1','testing',false)
                   RETURNING id,config_revision""",
                (source_id,),
            )
            endpoint_id, revision = cur.fetchone()
            endpoint_id = str(endpoint_id)
            cur.execute(
                """INSERT INTO source_endpoint_tests(
                       source_id,endpoint_id,config_revision,outcome,tester_ref
                   ) VALUES (%s,%s,%s,'success','sam-ci')""",
                (source_id, endpoint_id, revision),
            )
            cur.execute(
                "UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=%s",
                (endpoint_id,),
            )
            cur.execute("UPDATE sources SET status='active' WHERE id=%s", (source_id,))
            cur.execute(
                "SELECT request_manual_source_run(%s,%s,'sam-ci','exercise safe persistence')",
                (endpoint_id, f"manual-{suffix}"),
            )
            run_id = str(cur.fetchone()[0])

        run = claim_one(dsn, worker_id, 120)
        self.assertIsNotNone(run)
        self.assertEqual(str(run["id"]), run_id)
        self.assertEqual(str(run["source_id"]), source_id)
        self.assertEqual(str(run["endpoint_id"]), endpoint_id)

        self.assertEqual(get_endpoint_validators(dsn, endpoint_id, revision), (None, None))
        payload = {"entries": [{"title": "CI fixture opportunity"}], "entry_count": 1}
        fingerprint = ("a" * 64)
        first = persist_observation(
            dsn, source_id=source_id, run_id=run_id, worker_id=worker_id,
            endpoint_id=endpoint_id, config_revision=revision,
            observed_url="https://example.org/feed", http_status=200,
            content_type="application/rss+xml", fingerprint=fingerprint,
            parser_version="rss-atom-v1", payload=payload,
        )
        second = persist_observation(
            dsn, source_id=source_id, run_id=run_id, worker_id=worker_id,
            endpoint_id=endpoint_id, config_revision=revision,
            observed_url="https://example.org/feed", http_status=200,
            content_type="application/rss+xml", fingerprint=fingerprint,
            parser_version="rss-atom-v1", payload=payload,
        )
        self.assertIsNotNone(first)
        self.assertTrue(first[1])
        self.assertEqual(second, (first[0], False))
        with self.assertRaises(RunNotEligible):
            persist_observation(
                dsn, source_id=source_id, run_id=run_id, worker_id="not-the-owner",
                endpoint_id=endpoint_id, config_revision=revision,
                observed_url="https://example.org/feed", http_status=200,
                content_type="application/rss+xml", fingerprint=("b" * 64),
                parser_version="rss-atom-v1", payload=payload,
            )

        self.assertFalse(save_endpoint_validators(
            dsn, endpoint_id, revision, run_id, "not-the-owner", '"wrong-etag"', None
        ))
        self.assertEqual(get_endpoint_validators(dsn, endpoint_id, revision), (None, None))
        self.assertTrue(save_endpoint_validators(dsn, endpoint_id, revision, run_id, worker_id, '"ci-etag"', None))
        self.assertEqual(get_endpoint_validators(dsn, endpoint_id, revision), ('"ci-etag"', None))
        self.assertFalse(finish_run(dsn, run_id, "not-the-owner", "succeeded"))
        self.assertTrue(finish_run(dsn, run_id, worker_id, "succeeded", discovered=1, captured=1))


    def test_worker_executes_approved_feed_with_fixture_transport(self):
        from unittest.mock import patch
        from sam_runtime.config import Settings
        from sam_runtime.worker import Worker
        from sam_runtime.health import collect_health

        dsn = os.environ["SAM_DATABASE_URL"]
        suffix = uuid4().hex
        source_key = f"worker-integration-{suffix}"
        worker_id = f"worker-ci-{suffix}"
        body = b'<rss><channel><item><title>Worker fixture grant</title><link>https://example.org/grant</link></item></channel></rss>'
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO sources(
                       source_key,name,canonical_domain,source_class,authority_tier,
                       access_method,terms_review_status,status,owner_label
                   ) VALUES (%s,'Worker Fixture Source',%s,'test','A','manual','approved','testing','SAM CI')
                   RETURNING id""",
                (source_key, f"{suffix}.example.org"),
            )
            source_id = str(cur.fetchone()[0])
            cur.execute(
                """INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
                   SELECT %s, review_type, 'approved', 'sam-ci'
                   FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type)""",
                (source_id,),
            )
            cur.execute(
                """INSERT INTO source_endpoints(
                       source_id,endpoint_key,display_name,endpoint_type,endpoint_url,
                       access_method,adapter_key,parser_key,parser_version,
                       lifecycle_state,enabled,rate_limit_per_minute
                   ) VALUES (%s,'feed','Worker Fixture Feed','rss','https://example.org/feed',
                             'rss_atom','rss-v1','rss','rss-atom-v1','testing',false,600)
                   RETURNING id,config_revision""",
                (source_id,),
            )
            endpoint_id, revision = cur.fetchone()
            endpoint_id = str(endpoint_id)
            cur.execute(
                """INSERT INTO source_endpoint_tests(
                       source_id,endpoint_id,config_revision,outcome,tester_ref
                   ) VALUES (%s,%s,%s,'success','sam-ci')""",
                (source_id, endpoint_id, revision),
            )
            cur.execute(
                "UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=%s",
                (endpoint_id,),
            )
            cur.execute("UPDATE sources SET status='active' WHERE id=%s", (source_id,))
            cur.execute(
                """INSERT INTO source_host_runtime(host_key,max_concurrent_runs,min_interval_ms,next_request_at)
                   VALUES ('example.org',1,0,'-infinity')
                   ON CONFLICT (host_key) DO UPDATE
                   SET max_concurrent_runs=1,min_interval_ms=0,next_request_at='-infinity'""",
            )
            cur.execute(
                "SELECT request_manual_source_run(%s,%s,'sam-ci','exercise worker integration')",
                (endpoint_id, f"worker-manual-{suffix}"),
            )
            run_id = str(cur.fetchone()[0])

        worker = Worker(Settings(database_url=dsn, worker_id=worker_id))
        with local_https_feed(body) as fixture_server:
            self.assertTrue(worker.run_once())
            self.assertEqual(fixture_server.request_count, 1)
        health = collect_health(dsn)
        self.assertEqual(health["status"], "ok")
        with psycopg.connect(dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status,discovered_count,captured_count FROM source_runs WHERE id=%s",
                (run_id,),
            )
            self.assertEqual(cur.fetchone(), ("succeeded", 1, 1))
            cur.execute(
                """SELECT extracted_payload->>'entry_count',
                          extracted_payload->>'opportunity_candidate_count',
                          extracted_payload->'opportunity_candidates'->0->>'subtype'
                   FROM source_observations WHERE source_id=%s""",
                (source_id,),
            )
            self.assertEqual(cur.fetchone(), ("1", "1", "grant"))
            cur.execute("SELECT etag FROM source_endpoints WHERE id=%s", (endpoint_id,))
            self.assertEqual(cur.fetchone()[0], '"worker-fixture-v1"')


if __name__ == "__main__":
    unittest.main()
