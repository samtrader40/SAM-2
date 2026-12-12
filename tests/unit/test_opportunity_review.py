import unittest
from uuid import uuid4

from sam_runtime.opportunity_review import (
    OpportunityReviewError,
    claim_next_opportunity_review_task,
    record_opportunity_review_decision,
    reopen_opportunity_review_task,
)


class OpportunityReviewInputTests(unittest.TestCase):
    def test_claim_requires_reviewer_and_bounded_lease(self):
        with self.assertRaises(OpportunityReviewError):
            claim_next_opportunity_review_task("unused", reviewer_ref="")
        with self.assertRaises(OpportunityReviewError):
            claim_next_opportunity_review_task("unused", reviewer_ref="reviewer", lease_seconds=5)

    def test_decision_requires_supported_action_and_rationale(self):
        task_id = str(uuid4())
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                "unused", task_id=task_id, reviewer_ref="reviewer", claim_token=str(uuid4()),
                decision="publish", rationale="Not a review decision.",
            )
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                "unused", task_id=task_id, reviewer_ref="reviewer", claim_token=str(uuid4()),
                decision="defer", rationale=" ",
            )

    def test_return_requires_a_field_needing_attention(self):
        with self.assertRaises(OpportunityReviewError):
            record_opportunity_review_decision(
                "unused", task_id=str(uuid4()), reviewer_ref="reviewer", claim_token=str(uuid4()),
                decision="return_for_changes", rationale="Return to applicant.",
            )

    def test_reopen_requires_reviewer_and_reason(self):
        with self.assertRaises(OpportunityReviewError):
            reopen_opportunity_review_task(
                "unused", task_id=str(uuid4()), reviewer_ref="", rationale="Reopen."
            )


if __name__ == "__main__":
    unittest.main()
