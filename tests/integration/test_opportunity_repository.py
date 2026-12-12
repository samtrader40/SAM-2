"""PostgreSQL integration tests for transactional opportunity persistence."""
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.opportunity_engine import Evidence, normalize_opportunity, validate_opportunity
from sam_runtime.opportunity_repository import (
    OpportunityPersistenceError,
    persist_opportunity,
)


class OpportunityRepositoryIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def _candidate(self, suffix, deadline="2027-06-30", evidence_ref=None):
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO sources(
                       source_key,name,canonical_domain,source_class,authority_tier,
                       access_method,terms_review_status,status,owner_label
                   ) VALUES (%s,'Opportunity CI Fixture',%s,'test','A','manual',
                             'pending','proposed','SAM CI')
                   ON CONFLICT (source_key) DO UPDATE SET source_key=EXCLUDED.source_key
                   RETURNING id""",
                (f"opportunity-ci-{suffix}", f"{suffix}.opportunity.test"),
            )
            source_id = str(cur.fetchone()[0])
            cur.execute(
                """INSERT INTO source_observations(
                       source_id,observed_url,canonical_url,content_fingerprint,
                       parser_version,extracted_payload
                   ) VALUES (%s,%s,%s,%s,'fixture-v1',%s::jsonb)
                   RETURNING id""",
                (
                    source_id,
                    f"https://{suffix}.opportunity.test/call",
                    f"https://{suffix}.opportunity.test/call",
                    uuid4().hex * 2,
                    '{"fixture":true}',
                ),
            )
            observation_id = str(cur.fetchone()[0])
        if evidence_ref is not None:
            observation_id = evidence_ref
        raw = {
            "title": "Molecular Biology Master's Scholarship 2027",
            "issuer": "Example Research University",
            "host_institution": "Example Research University",
            "subtype": "scholarship",
            "cycle": "2027",
            "canonical_url": f"https://{suffix}.opportunity.test/call",
            "lifecycle_state": "open",
            "opening_date": "2027-01-01",
            "deadline": deadline,
            "deadline_timezone": "UTC",
            "application_url": f"https://{suffix}.opportunity.test/apply",
            "eligibility": {"degree_levels": ["master"], "nationalities": ["all"]},
            "funding": {
                component: {"status": "provided", "amount": 500, "currency": "USD"}
                for component in (
                    "tuition", "living_stipend", "accommodation", "health_insurance",
                    "travel", "research_costs", "dependants_support", "other",
                )
            },
            "location": "Example City",
            "duration": "24 months",
            "language": "en",
        }
        evidence = [
            Evidence(
                source_id=source_id,
                url=f"https://{suffix}.opportunity.test/call",
                role="primary",
                official=True,
                evidence_ref=observation_id,
            )
        ]
        return normalize_opportunity(raw, evidence), observation_id

    def test_persists_idempotently_with_taxonomy_evidence_and_review(self):
        suffix = uuid4().hex
        opportunity, observation_id = self._candidate(suffix)
        validation = validate_opportunity(opportunity)
        self.assertTrue(validation.valid)
        self.assertTrue(validation.deliverable)

        first = persist_opportunity(self.dsn, opportunity, validation)
        second = persist_opportunity(self.dsn, opportunity, validation)
        self.assertTrue(first["created"])
        self.assertFalse(second["created"])
        self.assertEqual(first["item_id"], second["item_id"])
        self.assertTrue(first["review_required"])

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM items WHERE id=%s", (first["item_id"],))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute(
                """SELECT count(*) FROM item_taxonomy_assignments
                   WHERE item_id=%s AND assignment_role IN ('item_type','opportunity_subtype')""",
                (first["item_id"],),
            )
            self.assertEqual(cur.fetchone()[0], 2)
            cur.execute("SELECT count(*) FROM item_observations WHERE item_id=%s", (first["item_id"],))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute("SELECT count(*) FROM review_tasks WHERE item_id=%s", (first["item_id"],))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute("SELECT count(*) FROM item_facts WHERE item_id=%s", (first["item_id"],))
            self.assertEqual(cur.fetchone()[0], first["facts_written"])
            cur.execute("SELECT processing_status FROM source_observations WHERE id=%s", (observation_id,))
            self.assertEqual(cur.fetchone()[0], "normalized")

    def test_material_fact_update_is_versioned_and_adds_new_evidence(self):
        suffix = uuid4().hex
        opportunity, first_observation = self._candidate(suffix)
        first = persist_opportunity(self.dsn, opportunity)
        second_opportunity, second_observation = self._candidate(
            suffix, deadline="2027-07-31"
        )
        second = persist_opportunity(self.dsn, second_opportunity)
        self.assertEqual(first["item_id"], second["item_id"])
        self.assertFalse(second["created"])

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT count(*) FILTER (WHERE valid_until IS NULL),
                          count(*) FILTER (WHERE valid_until IS NOT NULL)
                   FROM item_facts WHERE item_id=%s AND fact_key='opportunity.deadline'""",
                (first["item_id"],),
            )
            self.assertEqual(cur.fetchone(), (1, 1))
            cur.execute(
                """SELECT count(*) FROM item_observations
                   WHERE item_id=%s AND observation_id=ANY(%s::uuid[])""",
                (first["item_id"], [first_observation, second_observation]),
            )
            self.assertEqual(cur.fetchone()[0], 2)
            cur.execute("SELECT count(*) FROM review_tasks WHERE item_id=%s", (first["item_id"],))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_missing_observation_reference_fails_closed(self):
        opportunity, _observation = self._candidate(uuid4().hex)
        opportunity.evidence[0] = Evidence(
            source_id="not-a-source", url="https://example.test/call",
            role="primary", official=True, evidence_ref=str(uuid4()),
        )
        with self.assertRaises(OpportunityPersistenceError):
            persist_opportunity(self.dsn, opportunity)

    def test_missing_provenance_fails_before_database_write(self):
        opportunity, _observation = self._candidate(uuid4().hex)
        opportunity.evidence[0] = Evidence(
            source_id="fixture", url="https://example.test/call",
            role="primary", official=True,
        )
        with self.assertRaises(OpportunityPersistenceError):
            persist_opportunity(self.dsn, opportunity)


if __name__ == "__main__":
    unittest.main()
