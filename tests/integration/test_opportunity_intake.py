"""Integration tests for explicit opportunity-candidate intake."""
import json
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.opportunity_intake import process_opportunity_observation


class OpportunityIntakeIntegrationTests(unittest.TestCase):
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
                   ) VALUES (%s,'Intake Fixture Source',%s,'test','C','manual',
                             'pending','proposed','SAM CI')
                   RETURNING id""",
                (f"opportunity-intake-{suffix}", f"{suffix}.intake.test"),
            )
            source_id = cur.fetchone()[0]
            cur.execute(
                """INSERT INTO source_observations(
                       source_id,observed_url,canonical_url,content_fingerprint,
                       parser_version,extracted_payload
                   ) VALUES (%s,%s,%s,%s,'intake-fixture-v1',%s::jsonb)
                   RETURNING id""",
                (
                    source_id,
                    f"https://{suffix}.intake.test/feed",
                    f"https://{suffix}.intake.test/feed",
                    uuid4().hex * 2,
                    json.dumps(payload),
                ),
            )
            return str(cur.fetchone()[0])

    def _valid_candidate(self):
        return {
            "title": "International Master's Scholarship in Molecular Biology",
            "issuer": "Example University",
            "host_institution": "Example University",
            "subtype": "scholarship",
            "cycle": "2027",
            "lifecycle_state": "open",
            "opening_date": "2027-01-01",
            "deadline": "2027-06-30",
            "application_url": "https://university.example/apply",
            "eligibility": {"degree_levels": ["master"]},
            "funding": {"tuition": {"status": "provided"}},
        }

    def test_only_explicit_candidates_are_persisted_and_remain_unverified(self):
        observation_id = self._observation({
            "entries": [{"title": "Generic RSS item", "link": "https://example.test/news"}],
            "opportunity_candidate": self._valid_candidate(),
        })
        first = process_opportunity_observation(self.dsn, observation_id)
        second = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(first["status"], "persisted_for_review")
        self.assertEqual(second["status"], "persisted_for_review")
        self.assertFalse(first["official_primary_evidence"])
        self.assertTrue(first["human_review_required"])
        self.assertFalse(first["validation_deliverable"])
        self.assertTrue(first["persistence"]["created"])
        self.assertFalse(second["persistence"]["created"])

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT i.id,i.public_id FROM items i
                   JOIN item_observations io ON io.item_id=i.id
                   WHERE io.observation_id=%s""",
                (observation_id,),
            )
            item = cur.fetchone()
            self.assertIsNotNone(item)
            cur.execute(
                "SELECT evidence_role FROM item_observations WHERE observation_id=%s",
                (observation_id,),
            )
            self.assertEqual(cur.fetchone()[0], "discovery")
            cur.execute("SELECT count(*) FROM review_tasks WHERE item_id=%s", (item[0],))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute("SELECT processing_status FROM source_observations WHERE id=%s", (observation_id,))
            self.assertEqual(cur.fetchone()[0], "normalized")

    def test_generic_feed_entry_without_explicit_candidate_is_not_promoted(self):
        observation_id = self._observation({
            "entries": [{"title": "Research news", "link": "https://example.test/news"}],
            "entry_count": 1,
        })
        result = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(result["status"], "not_an_opportunity_candidate")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT processing_status FROM source_observations WHERE id=%s", (observation_id,))
            self.assertEqual(cur.fetchone()[0], "captured")
            cur.execute(
                "SELECT count(*) FROM item_observations WHERE observation_id=%s",
                (observation_id,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_invalid_explicit_candidate_is_rejected_and_queued_for_review(self):
        candidate = self._valid_candidate()
        candidate["subtype"] = "unsupported_opportunity_type"
        observation_id = self._observation({"opportunity_candidate": candidate})
        result = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(result["status"], "rejected")
        self.assertIn("invalid_subtype", result["issue_codes"])
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT processing_status FROM source_observations WHERE id=%s", (observation_id,))
            self.assertEqual(cur.fetchone()[0], "rejected")
            cur.execute(
                """SELECT count(*) FROM review_tasks
                   WHERE observation_id=%s AND task_type='opportunity_intake_rejection'""",
                (observation_id,),
            )
            self.assertEqual(cur.fetchone()[0], 1)

    def test_non_object_candidate_is_rejected(self):
        observation_id = self._observation({"opportunity_candidate": ["not", "an", "object"]})
        result = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(result["reason"], "invalid_candidate_payload")


    def test_multiple_candidates_from_one_feed_observation_are_persisted_separately(self):
        first = self._valid_candidate()
        first["canonical_url"] = "https://issuer.example/scholarship-2027"
        second = self._valid_candidate()
        second["title"] = "International Molecular Biology Fellowship 2027"
        second["subtype"] = "fellowship"
        second["canonical_url"] = "https://issuer.example/fellowship-2027"
        observation_id = self._observation({
            "entries": [],
            "opportunity_candidates": [first, second],
            "opportunity_candidate_count": 2,
        })
        result = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(result["status"], "processed_candidates")
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(
            [item["status"] for item in result["results"]],
            ["persisted_for_review", "persisted_for_review"],
        )
        self.assertNotEqual(
            result["results"][0]["persistence"]["item_id"],
            result["results"][1]["persistence"]["item_id"],
        )
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT count(DISTINCT item_id) FROM item_observations
                   WHERE observation_id=%s""",
                (observation_id,),
            )
            self.assertEqual(cur.fetchone()[0], 2)


    def test_invalid_candidate_does_not_block_valid_sibling_candidate(self):
        valid = self._valid_candidate()
        valid["canonical_url"] = "https://issuer.example/valid-scholarship"
        observation_id = self._observation({
            "opportunity_candidates": ["malformed", valid],
        })
        result = process_opportunity_observation(self.dsn, observation_id)
        self.assertEqual(result["status"], "processed_candidates")
        self.assertEqual(result["results"][0]["status"], "rejected")
        self.assertEqual(result["results"][1]["status"], "persisted_for_review")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT processing_status FROM source_observations WHERE id=%s",
                (observation_id,),
            )
            self.assertEqual(cur.fetchone()[0], "normalized")


if __name__ == "__main__":
    unittest.main()
