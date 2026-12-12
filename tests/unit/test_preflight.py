"""Read-only metrics deployment preflight tests."""
import io
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from sam_runtime.preflight import _check_database, collect_preflight, main


class MetricsDeploymentPreflightTests(unittest.TestCase):
    def _ready_environment(self, root: Path) -> dict[str, str]:
        env_file = root / "runtime.env"
        env_file.write_text("SAM_DATABASE_URL=synthetic\n", encoding="utf-8")
        env_file.chmod(0o600)

        backup_dir = root / "backups"
        backup_dir.mkdir()
        backup_dir.chmod(0o700)

        metrics_dir = root / "textfile_collector"
        metrics_dir.mkdir()
        metrics_dir.chmod(0o2770)

        venv = root / "venv"
        executable = venv / "bin" / "sam2-metrics-file"
        executable.parent.mkdir(parents=True)
        executable.write_text("#!/bin/sh\n", encoding="utf-8")
        executable.chmod(0o755)

        units = root / "systemd"
        units.mkdir()
        (units / "sam2-metrics.service").write_text("[Service]\n", encoding="utf-8")
        (units / "sam2-metrics.timer").write_text("[Timer]\n", encoding="utf-8")

        return {
            "SAM_PREFLIGHT_ENV_FILE": str(env_file),
            "SAM_BACKUP_DIR": str(backup_dir),
            "SAM_METRICS_OUTPUT_FILE": str(metrics_dir / "sam2.prom"),
            "SAM2_VENV": str(venv),
            "SAM_PREFLIGHT_SYSTEMD_DIR": str(units),
            "SAM_DATABASE_URL": "postgresql://synthetic",
        }

    def _identity_patches(self):
        user = SimpleNamespace(pw_uid=os.getuid(), pw_gid=os.getgid())
        group = SimpleNamespace(gr_gid=os.getgid())
        return (
            patch("sam_runtime.preflight.pwd.getpwnam", return_value=user),
            patch("sam_runtime.preflight.grp.getgrnam", return_value=group),
            patch("sam_runtime.preflight.grp.getgrall", return_value=[]),
        )

    def test_database_connectivity_uses_read_only_session(self):
        connection = unittest.mock.MagicMock()
        connection.__enter__.return_value = connection
        connection.cursor.return_value.__enter__.return_value = connection.cursor.return_value
        connection.cursor.return_value.fetchone.return_value = (1,)
        with patch("sam_runtime.preflight.psycopg.connect", return_value=connection) as connect:
            self.assertTrue(_check_database("postgresql://synthetic"))
        self.assertEqual(
            connect.call_args.kwargs["options"],
            "-c default_transaction_read_only=on",
        )
        self.assertEqual(connection.cursor.return_value.execute.call_args.args[0], "SELECT 1")

    def test_ready_host_passes_all_read_only_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            env = self._ready_environment(Path(directory))
            user_patch, group_patch, groups_patch = self._identity_patches()
            with user_patch, group_patch, groups_patch, \
                 patch("sam_runtime.preflight._check_database", return_value=True), \
                 patch("sam_runtime.preflight.subprocess.run",
                       return_value=subprocess.CompletedProcess(["systemd-analyze"], 0, "", "")):
                result = collect_preflight(env)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["failed_checks"], [])
        self.assertTrue(all(check["status"] == "pass" for check in result["checks"]))

    def test_insecure_environment_file_and_missing_database_block_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            env = self._ready_environment(Path(directory))
            Path(env["SAM_PREFLIGHT_ENV_FILE"]).chmod(0o644)
            user_patch, group_patch, groups_patch = self._identity_patches()
            with user_patch, group_patch, groups_patch, \
                 patch("sam_runtime.preflight._check_database", return_value=False), \
                 patch("sam_runtime.preflight.subprocess.run",
                       return_value=subprocess.CompletedProcess(["systemd-analyze"], 1, "private output", "")):
                result = collect_preflight(env)
        self.assertEqual(result["status"], "blocked")
        self.assertIn("runtime_environment_file_permissions", result["failed_checks"])
        self.assertIn("database_read_only_connectivity", result["failed_checks"])
        self.assertNotIn("private output", str(result))
        self.assertNotIn("postgresql://", str(result))

    def test_symlinked_metrics_target_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = self._ready_environment(root)
            target = root / "outside.prom"
            target.write_text("protected\n", encoding="utf-8")
            Path(env["SAM_METRICS_OUTPUT_FILE"]).symlink_to(target)
            user_patch, group_patch, groups_patch = self._identity_patches()
            with user_patch, group_patch, groups_patch, \
                 patch("sam_runtime.preflight._check_database", return_value=True), \
                 patch("sam_runtime.preflight.subprocess.run",
                       return_value=subprocess.CompletedProcess(["systemd-analyze"], 0, "", "")):
                result = collect_preflight(env)
            self.assertIn("metrics_textfile_target_safety", result["failed_checks"])
            self.assertEqual(target.read_text(encoding="utf-8"), "protected\n")

    def test_cli_returns_blocked_exit_code_and_safe_json(self):
        stdout = io.StringIO()
        result = {"status": "blocked", "checks": [{"name": "database_read_only_connectivity",
                                                    "status": "fail"}],
                  "failed_checks": ["database_read_only_connectivity"]}
        with patch("sam_runtime.preflight.collect_preflight", return_value=result), \
             redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as raised:
                main()
        self.assertEqual(raised.exception.code, 1)
        self.assertIn('"status":"blocked"', stdout.getvalue())
        self.assertNotIn("password", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
