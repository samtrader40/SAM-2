"""Static checks for the hardened systemd service templates."""
from configparser import RawConfigParser
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
UNIT_DIR = ROOT / "ops" / "systemd"


def read_unit(name):
    parser = RawConfigParser(strict=False)
    parser.read(UNIT_DIR / name)
    return parser


class SystemdTemplateTests(unittest.TestCase):
    def test_all_services_have_restart_shutdown_and_resource_limits(self):
        for name in (
            "sam2-scheduler.service",
            "sam2-worker.service",
            "sam2-review-api.service",
        ):
            with self.subTest(unit=name):
                unit = read_unit(name)
                service = unit["Service"]
                self.assertEqual(service["Type"], "simple")
                self.assertEqual(service["User"], "sam2")
                self.assertEqual(service["Group"], "sam2")
                self.assertEqual(service["Restart"], "on-failure")
                self.assertEqual(service["KillSignal"], "SIGTERM")
                self.assertTrue(int(service["TimeoutStopSec"]) >= 45)
                self.assertEqual(service["NoNewPrivileges"], "true")
                self.assertEqual(service["ProtectSystem"], "strict")
                self.assertEqual(service["ProtectHome"], "true")
                self.assertIn("MemoryMax", service)
                self.assertIn("CPUQuota", service)
                self.assertIn("TasksMax", service)
                self.assertIn("LimitNOFILE", service)

    def test_worker_stop_budget_exceeds_configured_fetch_deadline(self):
        service = read_unit("sam2-worker.service")["Service"]
        env = service["Environment"]
        self.assertIn("SAM_WORKER_MAX_FETCH_SECONDS=30", env)
        self.assertGreaterEqual(int(service["TimeoutStopSec"]), 30 + 30)

    def test_backup_service_and_timer_are_hardened_and_daily(self):
        service = read_unit("sam2-backup.service")["Service"]
        self.assertEqual(service["Type"], "oneshot")
        self.assertEqual(service["User"], "sam2")
        self.assertIn("sam2-backup --prune", service["ExecStart"])
        self.assertEqual(service["NoNewPrivileges"], "true")
        self.assertEqual(service["ProtectSystem"], "strict")
        self.assertIn("MemoryMax", service)
        self.assertIn("CPUQuota", service)
        timer = read_unit("sam2-backup.timer")["Timer"]
        self.assertEqual(timer["OnCalendar"], "*-*-* 02:30:00")
        self.assertEqual(timer["Persistent"], "true")
        self.assertEqual(timer["Unit"], "sam2-backup.service")

    def test_metrics_textfile_service_and_timer_are_hardened_and_optional(self):
        service_unit = read_unit("sam2-metrics.service")
        service = service_unit["Service"]
        raw = (UNIT_DIR / "sam2-metrics.service").read_text(encoding="utf-8")
        self.assertEqual(service["Type"], "oneshot")
        self.assertEqual(service["User"], "sam2")
        self.assertEqual(service["Group"], "node-exporter")
        self.assertIn("sam2", service["SupplementaryGroups"])
        self.assertIn("sam2-metrics-file", service["ExecStart"])
        self.assertEqual(service["EnvironmentFile"], "/etc/sam2/metrics.env")
        self.assertIn(
            "SAM_METRICS_OUTPUT_FILE=/var/lib/node_exporter/textfile_collector/sam2.prom",
            service["Environment"],
        )
        self.assertEqual(service["NoNewPrivileges"], "true")
        self.assertEqual(service["ProtectSystem"], "strict")
        self.assertEqual(service["ProtectHome"], "true")
        self.assertIn("ReadOnlyPaths=/var/lib/sam2/backups", raw)
        self.assertIn("ReadWritePaths=/var/lib/node_exporter/textfile_collector", raw)
        self.assertNotIn("Restart=", raw)

        timer = read_unit("sam2-metrics.timer")["Timer"]
        self.assertEqual(timer["OnCalendar"], "hourly")
        self.assertEqual(timer["Persistent"], "true")
        self.assertEqual(timer["Unit"], "sam2-metrics.service")
        self.assertEqual(timer["RandomizedDelaySec"], "5m")
        self.assertEqual(
            read_unit("sam2-metrics.timer")["Install"]["WantedBy"],
            "timers.target",
        )

    def test_reviewer_api_is_loopback_only_and_not_publicly_exposed(self):
        service = read_unit("sam2-review-api.service")["Service"]
        raw = (UNIT_DIR / "sam2-review-api.service").read_text(encoding="utf-8")
        self.assertIn("Environment=SAM_REVIEW_HOST=127.0.0.1", raw)
        self.assertIn("Environment=SAM_REVIEW_PORT=8080", raw)
        self.assertIn("sam2-review-api", service["ExecStart"])


if __name__ == "__main__":
    unittest.main()
