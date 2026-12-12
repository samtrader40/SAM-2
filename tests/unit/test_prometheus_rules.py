"""Contract tests keep Prometheus rules aligned with the emitted SAM-2 metrics."""
from pathlib import Path
import re
import unittest

from sam_runtime.metrics import render_prometheus


RULE_FILE = Path(__file__).resolve().parents[2] / "ops" / "prometheus" / "sam2-alerts.yml"


class PrometheusAlertRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = RULE_FILE.read_text(encoding="utf-8")

    def test_alert_names_are_unique_and_every_rule_has_a_hold_duration(self):
        names = re.findall(r"^\s+- alert: ([A-Za-z][A-Za-z0-9]+)$", self.content, re.MULTILINE)
        holds = re.findall(r"^\s+for: ([0-9]+[smhd])$", self.content, re.MULTILINE)
        self.assertGreaterEqual(len(names), 10)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(holds), len(names))

    def test_every_expression_references_a_metric_emitted_by_the_exporter(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": [],
            "queue": {
                "queued_runs": 1, "oldest_queued_age_seconds": 700,
                "running_runs": 1, "expired_leases": 1, "failures_24h": 1,
            },
            "degraded_active_endpoints": 1,
            "security_failures_24h": 1,
            "backup": {"status": "invalid", "age_seconds": 200000, "size_bytes": 4096},
            "backup_storage": {
                "status": "low_space_and_inodes", "free_bytes": 1024,
                "free_percent": 1.0, "free_inodes_percent": 1.0,
            },
        }
        emitted = set(re.findall(r"^(sam2_[A-Za-z0-9_:]+)(?:\{|\s)", render_prometheus(snapshot), re.MULTILINE))
        expressions = re.findall(r"^\s+expr: (.+)$", self.content, re.MULTILINE)
        referenced = set()
        for expression in expressions:
            referenced.update(re.findall(r"\b(sam2_[A-Za-z0-9_:]+)\b", expression))
        self.assertTrue(expressions)
        self.assertEqual(referenced - emitted, set())

    def test_rule_pack_contains_no_external_routes_or_sensitive_labels(self):
        lowered = self.content.lower()
        for forbidden in ("alertmanagers:", "receivers:", "webhook", "endpoint_url",
                          "source_id", "reviewer_id", "password", "token", "backup_path"):
            self.assertNotIn(forbidden, lowered)
        self.assertIn("severity: critical", self.content)
        self.assertIn("severity: warning", self.content)


if __name__ == "__main__":
    unittest.main()
