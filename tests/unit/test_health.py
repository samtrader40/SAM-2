"""Health snapshot evaluation tests; all database access is injected."""
import unittest
from unittest.mock import patch

from sam_runtime.health import build_operational_alerts, collect_health


class FakeCursor:
    def __init__(self, queue, degraded, failures):
        self.rows = [queue, (degraded,)]
        self.failures = failures

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def execute(self, *_args):
        pass

    def fetchone(self):
        return self.rows.pop(0)

    def fetchall(self):
        return self.failures


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def cursor(self):
        return self._cursor


class HealthSnapshotTests(unittest.TestCase):
    def _run(self, queue, degraded, failures):
        cursor = FakeCursor(queue, degraded, failures)
        with patch("sam_runtime.health.connection", return_value=FakeConnection(cursor)):
            return collect_health("postgresql://test", max_queue_age_seconds=600,
                                  failure_threshold=3)

    def test_healthy_snapshot(self):
        result = self._run((0, 0, 1, 0, 0), 0, [])
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["degradation_reasons"], [])
        self.assertEqual(result["queue"]["running_runs"], 1)

    def test_degraded_snapshot_reports_expired_lease_queue_and_security_failure(self):
        result = self._run(
            (4, 900, 2, 1, 3), 2,
            [("unsafe_url", 1), ("unsafe_destination", 1), ("rate_limited", 2)],
        )
        self.assertEqual(result["status"], "degraded")
        self.assertEqual(
            set(result["degradation_reasons"]),
            {"expired_leases", "queue_age", "repeated_endpoint_failures",
             "collection_security_failures"},
        )
        self.assertEqual(result["security_failures_24h"], 2)

    def test_operational_alerts_use_fixed_keys_and_safe_counts(self):
        alerts = build_operational_alerts({
            "status": "degraded",
            "degradation_reasons": [
                "collection_security_failures", "queue_age", "unknown_reason"
            ],
            "queue": {"expired_leases": 1, "oldest_queued_age_seconds": 901},
            "degraded_active_endpoints": 2,
            "security_failures_24h": 3,
        })
        self.assertEqual(
            [(item["key"], item["severity"]) for item in alerts],
            [("collection_security_failures", "critical"), ("queue_age", "warning")],
        )
        self.assertEqual(alerts[0]["payload"]["security_failures_24h"], 3)
        self.assertNotIn("url", alerts[0]["payload"])

    def test_healthy_snapshot_resolves_all_alerts(self):
        self.assertEqual(build_operational_alerts({
            "status": "ok", "degradation_reasons": [], "queue": {}
        }), [])

    def test_invalid_thresholds_are_rejected(self):
        with self.assertRaises(ValueError):
            collect_health("postgresql://test", max_queue_age_seconds=0)
        with self.assertRaises(ValueError):
            collect_health("postgresql://test", failure_threshold=0)


if __name__ == "__main__":
    unittest.main()
