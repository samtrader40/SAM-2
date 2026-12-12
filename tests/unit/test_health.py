"""Health snapshot evaluation tests; all database access is injected."""
import unittest
from pathlib import Path
from unittest.mock import patch

from sam_runtime.health import (build_operational_alerts, collect_health,
                                collect_metrics_health_from_environment)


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

    def test_backup_monitoring_flags_missing_stale_and_invalid_archives(self):
        scenarios = [
            ({"status": "missing", "age_seconds": 0, "size_bytes": 0}, "backup_missing"),
            ({"status": "ok", "age_seconds": 200000, "size_bytes": 100}, "backup_stale"),
            ({"status": "invalid", "age_seconds": 0, "size_bytes": 0}, "backup_integrity_failure"),
        ]
        for backup, expected_reason in scenarios:
            with self.subTest(status=backup["status"]), \
                 patch("sam_runtime.health.connection",
                       return_value=FakeConnection(FakeCursor((0, 0, 0, 0, 0), 0, []))), \
                 patch("sam_runtime.health.inspect_latest_backup", return_value=backup):
                result = collect_health(
                    "postgresql://test", backup_dir=Path("/synthetic/backups"),
                    max_backup_age_seconds=129600,
                )
            self.assertEqual(result["backup"], backup)
            self.assertIn(expected_reason, result["degradation_reasons"])
            self.assertEqual(result["status"], "degraded")

    def test_backup_storage_pressure_creates_fixed_health_reasons(self):
        scenarios = [
            ({"status": "low_space", "free_bytes": 1024, "free_percent": 1.0,
              "free_inodes_percent": 40.0}, "backup_storage_low_space"),
            ({"status": "low_inodes", "free_bytes": 10**10, "free_percent": 40.0,
              "free_inodes_percent": 1.0}, "backup_storage_low_inodes"),
            ({"status": "unavailable", "free_bytes": 0, "free_percent": 0.0,
              "free_inodes_percent": None}, "backup_storage_unavailable"),
        ]
        for storage, expected_reason in scenarios:
            with self.subTest(status=storage["status"]), \
                 patch("sam_runtime.health.connection",
                       return_value=FakeConnection(FakeCursor((0, 0, 0, 0, 0), 0, []))), \
                 patch("sam_runtime.health.inspect_latest_backup",
                       return_value={"status": "ok", "age_seconds": 100, "size_bytes": 100}), \
                 patch("sam_runtime.health.inspect_backup_storage", return_value=storage):
                result = collect_health(
                    "postgresql://test", backup_dir=Path("/synthetic/backups"),
                    max_backup_age_seconds=129600,
                )
            self.assertEqual(result["backup_storage"], storage)
            self.assertIn(expected_reason, result["degradation_reasons"])
            self.assertEqual(result["status"], "degraded")

    def test_storage_alert_payload_contains_only_capacity_counters(self):
        alerts = build_operational_alerts({
            "status": "degraded",
            "degradation_reasons": ["backup_storage_low_space", "backup_storage_low_inodes"],
            "queue": {},
            "backup": {"status": "ok", "age_seconds": 120, "size_bytes": 100},
            "backup_storage": {
                "status": "low_space_and_inodes",
                "free_bytes": 1024,
                "free_percent": 1.5,
                "free_inodes_percent": 2.5,
            },
        })
        self.assertEqual(
            [(item["key"], item["severity"]) for item in alerts],
            [("backup_storage_low_inodes", "warning"),
             ("backup_storage_low_space", "warning")],
        )
        for alert in alerts:
            self.assertEqual(
                set(alert["payload"]),
                {"status", "expired_leases", "oldest_queued_age_seconds",
                 "degraded_active_endpoints", "security_failures_24h",
                 "backup_age_seconds", "backup_missing", "backup_integrity_failures",
                 "backup_storage_free_bytes", "backup_storage_free_percent",
                 "backup_storage_free_inodes_percent"},
            )
            self.assertNotIn("directory", alert["payload"])
            self.assertNotIn("mount", alert["payload"])

    def test_fresh_backup_does_not_degrade_health(self):
        fresh = {"status": "ok", "age_seconds": 3600, "size_bytes": 4096}
        with patch("sam_runtime.health.connection",
                   return_value=FakeConnection(FakeCursor((0, 0, 0, 0, 0), 0, []))), \
             patch("sam_runtime.health.inspect_latest_backup", return_value=fresh):
            result = collect_health(
                "postgresql://test", backup_dir=Path("/synthetic/backups"),
                max_backup_age_seconds=129600,
            )
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["degradation_reasons"], [])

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

    def test_backup_alerts_have_fixed_severity_and_counter_only_payload(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": ["backup_missing", "backup_integrity_failure"],
            "queue": {},
            "backup": {"status": "invalid", "age_seconds": 0, "size_bytes": 0},
        }
        alerts = build_operational_alerts(snapshot)
        self.assertEqual(
            [(item["key"], item["severity"]) for item in alerts],
            [("backup_integrity_failure", "critical"), ("backup_missing", "critical")],
        )
        for alert in alerts:
            self.assertEqual(
                set(alert["payload"]),
                {"status", "expired_leases", "oldest_queued_age_seconds",
                 "degraded_active_endpoints", "security_failures_24h",
                 "backup_age_seconds", "backup_missing", "backup_integrity_failures"},
            )
            self.assertNotIn("path", alert["payload"])
            self.assertNotIn("filename", alert["payload"])

    def test_healthy_snapshot_resolves_all_alerts(self):
        self.assertEqual(build_operational_alerts({
            "status": "ok", "degradation_reasons": [], "queue": {}
        }), [])

    def test_metrics_health_uses_only_the_dedicated_database_url(self):
        with patch.dict("os.environ", {
            "SAM_DATABASE_URL": "postgresql://runtime:write-capable@localhost/sam2",
            "SAM_METRICS_DATABASE_URL": "postgresql://metrics:read-only@localhost/sam2",
        }, clear=False), patch(
            "sam_runtime.health.collect_health_from_environment",
            return_value={"status": "ok"},
        ) as collect:
            self.assertEqual(collect_metrics_health_from_environment(), {"status": "ok"})
        collect.assert_called_once_with(
            "postgresql://metrics:read-only@localhost/sam2"
        )

    def test_metrics_health_requires_dedicated_metrics_database_url(self):
        with patch.dict("os.environ", {
            "SAM_DATABASE_URL": "postgresql://runtime:write-capable@localhost/sam2",
            "SAM_METRICS_DATABASE_URL": "",
        }, clear=False):
            with self.assertRaisesRegex(ValueError, "SAM_METRICS_DATABASE_URL"):
                collect_metrics_health_from_environment()

    def test_invalid_thresholds_are_rejected(self):
        with self.assertRaises(ValueError):
            collect_health("postgresql://test", max_queue_age_seconds=0)
        with self.assertRaises(ValueError):
            collect_health("postgresql://test", failure_threshold=0)
        with self.assertRaises(ValueError):
            collect_health("postgresql://test", min_backup_free_percent=101)


if __name__ == "__main__":
    unittest.main()
