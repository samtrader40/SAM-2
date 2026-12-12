"""Prometheus exposition tests: fixed names, labels, and bounded numeric output."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from sam_runtime.metrics import main, render_prometheus


class PrometheusMetricsTests(unittest.TestCase):
    def test_renders_health_collection_backup_and_storage_metrics(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": ["backup_storage_low_space", "queue_age"],
            "queue": {
                "queued_runs": 4,
                "oldest_queued_age_seconds": 901.5,
                "running_runs": 2,
                "expired_leases": 1,
                "failures_24h": 3,
            },
            "degraded_active_endpoints": 2,
            "security_failures_24h": 1,
            "backup": {"status": "ok", "age_seconds": 7200, "size_bytes": 4096},
            "backup_storage": {
                "status": "low_space",
                "free_bytes": 1024,
                "free_percent": 2.5,
                "free_inodes_percent": 25.0,
            },
        }
        rendered = render_prometheus(snapshot)
        self.assertIn("sam2_health_healthy 0", rendered)
        self.assertIn('sam2_health_state{state="degraded"} 1', rendered)
        self.assertIn("sam2_collection_queued_runs 4", rendered)
        self.assertIn("sam2_collection_oldest_queued_age_seconds 901.5", rendered)
        self.assertIn("sam2_backup_integrity_valid 1", rendered)
        self.assertIn("sam2_backup_storage_free_bytes 1024", rendered)
        self.assertIn("sam2_backup_storage_free_percent 2.5", rendered)
        self.assertIn("sam2_backup_storage_free_inodes_percent 25", rendered)
        self.assertIn('sam2_health_degradation_reason{reason="queue_age"} 1', rendered)
        self.assertIn('sam2_health_degradation_reason{reason="backup_storage_low_space"} 1', rendered)

    def test_missing_and_unavailable_values_are_exported_without_private_paths(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": ["backup_missing", "backup_storage_unavailable"],
            "queue": {},
            "backup": {"status": "missing", "age_seconds": 0, "size_bytes": 0},
            "backup_storage": {
                "status": "unavailable", "free_bytes": 0,
                "free_percent": 0.0, "free_inodes_percent": None,
            },
        }
        rendered = render_prometheus(snapshot)
        self.assertIn('sam2_backup_state{state="missing"} 1', rendered)
        self.assertIn("sam2_backup_present 0", rendered)
        self.assertIn('sam2_backup_storage_state{state="unavailable"} 1', rendered)
        self.assertNotIn("sam2_backup_storage_free_bytes", rendered)
        self.assertNotIn("/var/lib", rendered)
        self.assertNotIn("filename", rendered)

    def test_only_fixed_reason_labels_are_exported(self):
        rendered = render_prometheus({
            "status": "degraded",
            "degradation_reasons": ["queue_age", 'token="secret"', "../../etc/passwd"],
            "queue": {},
        })
        self.assertIn('reason="queue_age"', rendered)
        self.assertNotIn("secret", rendered)
        self.assertNotIn("/etc/passwd", rendered)

    def test_non_finite_and_negative_values_are_safely_clamped(self):
        rendered = render_prometheus({
            "status": "ok",
            "queue": {"queued_runs": -5, "oldest_queued_age_seconds": float("nan")},
        })
        self.assertIn("sam2_collection_queued_runs 0", rendered)
        self.assertIn("sam2_collection_oldest_queued_age_seconds 0", rendered)

    def test_cli_requires_database_url_without_emitting_metrics(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.dict("os.environ", {"SAM_METRICS_DATABASE_URL": ""}, clear=False), \
             redirect_stdout(stdout), redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as raised:
                main()
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("SAM_METRICS_DATABASE_URL", stderr.getvalue())

    def test_cli_exports_snapshot_without_mutating_alert_state(self):
        snapshot = {"status": "ok", "queue": {}, "backup": {"status": "missing"},
                    "backup_storage": {"status": "missing"}, "degradation_reasons": []}
        stdout = io.StringIO()
        with patch.dict("os.environ", {"SAM_METRICS_DATABASE_URL": "postgresql://synthetic"}, clear=False), \
             patch("sam_runtime.metrics.collect_metrics_health_from_environment", return_value=snapshot), \
             redirect_stdout(stdout):
            main()
        self.assertIn("sam2_health_healthy 1", stdout.getvalue())
        self.assertNotIn("operational_alert", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
