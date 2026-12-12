"""PostgreSQL integration tests for leased, auditable opportunity human review."""
import os
import unittest
from uuid import uuid4

import psycopg

from sam_runtime.opportunity_evidence import REQUIRED_FIELDS, assess_opportunity_evidence
from sam_runtime.opportunity_evidence_repository import persist_opportunity_assessment
from sam_runtime.opportunity_review import (
    OpportunityReviewError,
    claim_next_opportunity_review_task,
    record_opportunity_review_decision,
    reopen_opportunity_review_task,
)


class OpportunityHumanReviewIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]

    def fixture(self, *, complete=True):
        suffix = uuid4().hex
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO sources(
                     source_key,name,canonical_domain,source_class,authority_tier,
                     access_method,terms_review_status,status,owner_label
                   ) VALUES (%s,'Human Review Fixture',%s,'test','A','manual',
                             'pending','proposed','SAM CI') RETURNING id""",
                (f"human-review-{suffix}", f"{suffix}.review.test"),
            )
            source_id = cur.fetchone()[0]
            cur.execute(
                """INSERT INTO source_observations(
                     source_id,observed_url,canonical_url,content_fingerprint,
                     parser_version,extracted_payload
                   ) VALUES (%s,%s,%s,%s,'fixture-v1','{}'::jsonb) RETURNING id""",
                (
                    source_id,
                    f"https://{suffix}.review.test/call",
                    f"https://{suffix}.review.test/call",
                    uuid4().hex * 2,
                ),
            )
            observation_id = str(cur.fetchone()[0])
            cur.execute(
                """INSERT INTO items(public_id,original_title,normalized_title)
                   VALUES (%s,'Human review scholarship fixture','human review scholarship fixture')
                   RETURNING id""",
                (f"SAM2-REVIEW-{suffix}",),
            )
            item_id = str(cur.fetchone()[0])

        fields = REQUIRED_FIELDS if complete else ("deadline",)
        rows = []
        for field_key in fields:
            value = "2027" if field_key == "cycle" else f"fixture-value:{field_key}"
            rows.append({
                "evidence_id": f"fixture-{field_key}",
                "field_key": field_key,
                "observation_id": observation_id,
                "claim_relation": "supports",
                "claim_value": value,
                "source_authority": "official_primary",
                "evidence_role": "primary",
                "opportunity_cycle": "2027",
                "quoted_text": f"Official fixture supports {field_key}: {value}",
                "locator": f"fixture section {field_key}",
                "observed_at": "2026-12-01T00:00:00Z",
            })
        assessment = assess_opportunity_evidence(
            rows, opportunity_cycle="2027", required_fields=REQUIRED_FIELDS
        )
        persisted = persist_opportunity_assessment(
            self.dsn,
            item_id=item_id,
            evidence=rows,
            assessment=assessment,
            rationale="Synthetic evidence assessment created for CI.",
            authority_reviewer_ref="ci-source-reviewer",
            authority_review_note="Synthetic fixture source authority attestation.",
        )
        return item_id, persisted, rows, assessment

    def confirmed_fields(self, persisted, rows):
        by_field = {}
        for row, evidence_id in zip(rows, persisted["evidence_ids"]):
            by_field.setdefault(row["field_key"], []).append(evidence_id)
        return [
            {
                "field_key": key,
                "disposition": "confirm",
                "rationale": "Reviewed the field-specific official primary evidence.",
                "evidence_ids": by_field[key],
            }
            for key in REQUIRED_FIELDS
        ]

    def test_claim_and_approve_requires_every_verified_field_and_evidence(self):
        _item, persisted, rows, assessment = self.fixture()
        self.assertEqual(assessment.overall_status, "verified")
        claimed = claim_next_opportunity_review_task(
            self.dsn, reviewer_ref="reviewer:ci-1", lease_seconds=300, task_id=persisted["review_task_id"]
        )
        self.assertIsNotNone(claimed)
        self.assertEqual(claimed["task_id"], persisted["review_task_id"])
        self.assertEqual(claimed["automated_status"], "verified")
        result = record_opportunity_review_decision(
            self.dsn,
            task_id=claimed["task_id"],
            reviewer_ref="reviewer:ci-1", claim_token=claimed["claim_token"],
            decision="approve_verified",
            rationale="All mandatory fields and their official evidence were reviewed.",
            field_decisions=self.confirmed_fields(persisted, rows),
        )
        self.assertEqual(result["decision"], "approve_verified")
        self.assertEqual(result["task_status"], "approved")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT status,assignee_ref,claim_expires_at FROM review_tasks WHERE id=%s",
                        (claimed["task_id"],))
            self.assertEqual(cur.fetchone(), ("approved", None, None))
            cur.execute("SELECT count(*) FROM opportunity_review_decision_fields WHERE decision_id=%s",
                        (result["decision_id"],))
            self.assertEqual(cur.fetchone()[0], len(REQUIRED_FIELDS))
            cur.execute("SELECT count(*) FROM audit_events WHERE object_type='opportunity_review_task' AND object_id=%s",
                        (claimed["task_id"],))
            self.assertGreaterEqual(cur.fetchone()[0], 2)

    def test_incomplete_machine_assessment_cannot_be_approved(self):
        _item, persisted, _rows, assessment = self.fixture(complete=False)
        self.assertEqual(assessment.overall_status, "incomplete")
        claimed = claim_next_opportunity_review_task(self.dsn, reviewer_ref="reviewer:ci-2", task_id=persisted["review_task_id"])
        self.assertEqual(claimed["task_id"], persisted["review_task_id"])
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                self.dsn,
                task_id=claimed["task_id"],
                reviewer_ref="reviewer:ci-2", claim_token=claimed["claim_token"],
                decision="approve_verified",
                rationale="Attempt to approve incomplete evidence.",
                field_decisions=[{
                    "field_key": "deadline", "disposition": "confirm",
                    "rationale": "Reviewed deadline.", "evidence_ids": persisted["evidence_ids"],
                }],
            )

    def test_return_for_changes_reopen_and_append_decision_history(self):
        _item, persisted, _rows, _assessment = self.fixture()
        first_claim = claim_next_opportunity_review_task(self.dsn, reviewer_ref="reviewer:ci-3", task_id=persisted["review_task_id"])
        first = record_opportunity_review_decision(
            self.dsn, task_id=first_claim["task_id"], reviewer_ref="reviewer:ci-3", claim_token=first_claim["claim_token"],
            decision="return_for_changes", rationale="The deadline requires a fresher source capture.",
            field_decisions=[{
                "field_key": "deadline", "disposition": "request_evidence",
                "rationale": "Request a current-cycle deadline capture.",
            }],
        )
        self.assertEqual(first["task_status"], "returned_for_changes")
        reopen_opportunity_review_task(
            self.dsn, task_id=first_claim["task_id"], reviewer_ref="reviewer:ci-4",
            rationale="New evidence was attached; review again.",
        )
        second_claim = claim_next_opportunity_review_task(self.dsn, reviewer_ref="reviewer:ci-4", task_id=first_claim["task_id"])
        second = record_opportunity_review_decision(
            self.dsn, task_id=second_claim["task_id"], reviewer_ref="reviewer:ci-4", claim_token=second_claim["claim_token"],
            decision="defer", rationale="Awaiting a final cycle status update.",
        )
        self.assertEqual(second["supersedes_decision_id"], first["decision_id"])
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM opportunity_review_decisions WHERE review_task_id=%s",
                        (first_claim["task_id"],))
            self.assertEqual(cur.fetchone()[0], 2)

    def test_wrong_reviewer_cannot_decide_and_claim_can_expire(self):
        _item, persisted, _rows, _assessment = self.fixture()
        claimed = claim_next_opportunity_review_task(
            self.dsn, reviewer_ref="reviewer:owner", lease_seconds=30, task_id=persisted["review_task_id"]
        )
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                self.dsn, task_id=claimed["task_id"], reviewer_ref="reviewer:other", claim_token=claimed["claim_token"],
                decision="defer", rationale="Wrong reviewer.",
            )
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE review_tasks SET claim_expires_at=now()-interval '1 second' WHERE id=%s",
                (claimed["task_id"],),
            )
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                self.dsn, task_id=claimed["task_id"], reviewer_ref="reviewer:owner", claim_token=claimed["claim_token"],
                decision="defer", rationale="Expired claim.",
            )
        reclaimed = claim_next_opportunity_review_task(
            self.dsn, reviewer_ref="reviewer:owner", task_id=persisted["review_task_id"]
        )
        self.assertEqual(reclaimed["task_id"], persisted["review_task_id"])
        self.assertNotEqual(reclaimed["claim_token"], claimed["claim_token"])
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                self.dsn, task_id=reclaimed["task_id"], reviewer_ref="reviewer:owner",
                claim_token=claimed["claim_token"], decision="defer",
                rationale="Stale token from the previous lease.",
            )


    def test_database_rejects_decision_from_non_assignee(self):
        _item, persisted, _rows, _assessment = self.fixture()
        claimed = claim_next_opportunity_review_task(
            self.dsn, reviewer_ref="reviewer:owner-db", task_id=persisted["review_task_id"]
        )
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    """INSERT INTO opportunity_review_decisions(
                         review_task_id,assessment_id,reviewer_ref,claim_token,decision,rationale
                       ) VALUES (%s,%s,'reviewer:impostor',%s,'defer','Attempted identity spoof')""",
                    (claimed["task_id"], claimed["assessment_id"], claimed["claim_token"]),
                )

    def test_database_rejects_evidence_link_for_another_field(self):
        _item, persisted, rows, _assessment = self.fixture()
        claimed = claim_next_opportunity_review_task(
            self.dsn, reviewer_ref="reviewer:field-scope", task_id=persisted["review_task_id"]
        )
        evidence_by_field = {
            row["field_key"]: evidence_id
            for row, evidence_id in zip(rows, persisted["evidence_ids"])
        }
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO opportunity_review_decisions(
                     review_task_id,assessment_id,reviewer_ref,claim_token,decision,rationale
                   ) VALUES (%s,%s,'reviewer:field-scope',%s,'defer','Field-scope guard test')
                   RETURNING id""",
                (claimed["task_id"], claimed["assessment_id"], claimed["claim_token"]),
            )
            decision_id = cur.fetchone()[0]
            cur.execute(
                """INSERT INTO opportunity_review_decision_fields(
                     decision_id,field_key,disposition,rationale
                   ) VALUES (%s,'deadline','challenge','Check exact evidence field')
                   RETURNING id""",
                (decision_id,),
            )
            field_id = cur.fetchone()[0]
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    """INSERT INTO opportunity_review_decision_evidence(decision_field_id,evidence_id)
                       VALUES (%s,%s)""",
                    (field_id, evidence_by_field["issuer"]),
                )

    def test_decision_records_are_immutable(self):
        _item, _persisted, _rows, _assessment = self.fixture()
        claimed = claim_next_opportunity_review_task(self.dsn, reviewer_ref="reviewer:ci-5", task_id=_persisted["review_task_id"])
        result = record_opportunity_review_decision(
            self.dsn, task_id=claimed["task_id"], reviewer_ref="reviewer:ci-5", claim_token=claimed["claim_token"],
            decision="defer", rationale="Synthetic deferred review.",
        )
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    "UPDATE opportunity_review_decisions SET rationale='rewritten' WHERE id=%s",
                    (result["decision_id"],),
                )


if __name__ == "__main__":
    unittest.main()
