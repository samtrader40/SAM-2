"""PostgreSQL integration tests for independent opportunity intake orchestration."""
import json
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg

from sam_runtime.opportunity_processor import _claim, process_batch


class OpportunityProcessorIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def _observation(self, payload):
        suffix = uuid4().hex
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO sources(
                       source_key,name,canonical_domain,source_class,authority_tier,
                       access_method,terms_review_status,status,owner_label
                   ) VALUES (%s,'Processor Fixture Source',%s,'test','C','manual',
                             'pending','proposed','SAM CI') RETURNING id""",
                (f"opportunity-processor-{suffix}", f"{suffix}.processor.test"),
            )
            source_id = cur.fetchone()[0]
            cur.execute(
                """INSERT INTO source_observations(
                       source_id,observed_url,canonical_url,content_fingerprint,
                       parser_version,extracted_payload
                   ) VALUES (%s,%s,%s,%s,'processor-fixture-v1',%s::jsonb)
                   RETURNING id""",
                (source_id, f"https://{suffix}.processor.test/feed",
                 f"https://{suffix}.processor.test/feed", uuid4().hex * 2,
                 json.dumps(payload)),
            )
            return str(cur.fetchone()[0])

    def _candidate(self):
        return {
            "title": "International Master's Scholarship in Molecular Biology",
            "issuer": "Example University", "host_institution": "Example University",
            "subtype": "scholarship", "cycle": "2027", "lifecycle_state": "open",
            "opening_date": "2027-01-01", "deadline": "2027-06-30",
            "application_url": "https://university.example/apply",
            "eligibility": {"degree_levels": ["master"]},
            "funding": {"tuition": {"status": "provided"}},
        }

    def test_batch_discovers_and_processes_candidates_idempotently(self):
        observation = self._observation({"opportunity_candidates": [self._candidate()]})
        first = process_batch(self.dsn, batch_size=10, worker_id="processor-test-a")
        second = process_batch(self.dsn, batch_size=10, worker_id="processor-test-b")
        self.assertGreaterEqual(first["discovered"], 1)
        self.assertGreaterEqual(first["completed"] + second["completed"], 1)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status,attempts FROM opportunity_intake_jobs WHERE observation_id=%s",
                (observation,),
            )
            row = cur.fetchone()
            self.assertEqual(row[0], "completed")
            self.assertEqual(row[1], 1)
            cur.execute(
                "SELECT count(*) FROM item_observations WHERE observation_id=%s",
                (observation,),
            )
            self.assertEqual(cur.fetchone()[0], 1)

    def test_claim_uses_exclusive_row_lock_and_lease(self):
        observation = self._observation({"opportunity_candidates": [self._candidate()]})
        process_batch(self.dsn, batch_size=1, worker_id="claim-test-discovery")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT id FROM opportunity_intake_jobs WHERE observation_id=%s",
                        (observation,))
            job_id = str(cur.fetchone()[0])
            cur.execute(
                """UPDATE opportunity_intake_jobs SET status='pending',
                   lease_owner=NULL,lease_expires_at=NULL,available_at=now()
                   WHERE id=%s""", (job_id,))
        first = _claim(self.dsn, "claim-worker-one")
        self.assertIsNotNone(first)
        second = _claim(self.dsn, "claim-worker-two")
        self.assertIsNone(second)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE opportunity_intake_jobs SET status='skipped',lease_owner=NULL,lease_expires_at=NULL WHERE id=%s",
                (first["job_id"],),
            )

    def test_malformed_candidate_does_not_prevent_valid_sibling(self):
        valid = self._candidate()
        valid["canonical_url"] = "https://issuer.example/valid-processor"
        observation = self._observation({"opportunity_candidates": ["bad", valid]})
        result = process_batch(self.dsn, batch_size=10, worker_id="processor-test-partial")
        self.assertGreaterEqual(result["partial"], 1)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT status FROM opportunity_intake_jobs WHERE observation_id=%s",
                        (observation,))
            self.assertEqual(cur.fetchone()[0], "partial")
            cur.execute("SELECT count(*) FROM item_observations WHERE observation_id=%s",
                        (observation,))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_transient_processing_failure_is_retried_with_backoff(self):
        observation = self._observation({"opportunity_candidates": [self._candidate()]})
        with patch("sam_runtime.opportunity_processor.process_opportunity_observation",
                   side_effect=RuntimeError("synthetic transient failure")):
            result = process_batch(self.dsn, batch_size=10, worker_id="processor-test-retry")
        self.assertGreaterEqual(result["retried"], 1)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status,attempts,last_error_code,available_at>now() FROM opportunity_intake_jobs WHERE observation_id=%s",
                (observation,),
            )
            status, attempts, error_code, delayed = cur.fetchone()
            self.assertEqual(status, "retry")
            self.assertEqual(attempts, 1)
            self.assertEqual(error_code, "RuntimeError")
            self.assertTrue(delayed)

    def test_observation_without_candidates_is_not_enqueued(self):
        observation = self._observation({"entries": [{"title": "News"}]})
        process_batch(self.dsn, batch_size=10, worker_id="processor-test-empty")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM opportunity_intake_jobs WHERE observation_id=%s",
                        (observation,))
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
