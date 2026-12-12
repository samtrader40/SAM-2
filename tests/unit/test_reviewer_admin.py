import unittest
from sam_runtime.reviewer_admin import ReviewerAdminError, _reason, _uuid

class ReviewerAdminUnitTests(unittest.TestCase):
    def test_uuid_validation_rejects_invalid_identifiers(self):
        with self.assertRaises(ReviewerAdminError):
            _uuid("not-a-uuid")

    def test_audit_reason_is_mandatory_and_bounded(self):
        with self.assertRaises(ReviewerAdminError):
            _reason("no")
        self.assertEqual(_reason("  routine access review  "), "routine access review")

if __name__ == "__main__":
    unittest.main()
