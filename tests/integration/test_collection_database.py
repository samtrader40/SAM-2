"""PostgreSQL integration test for guarded, idempotent feed evidence capture."""
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.database import (
    RunNotEligible, claim_one, finish_run, get_endpoint_validators, persist_observation,
    save_endpoint_validators,
)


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


if __name__ == "__main__":
    unittest.main()
