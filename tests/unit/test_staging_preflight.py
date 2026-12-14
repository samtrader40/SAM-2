"""Tests for the read-only complete systemd unit inventory preflight."""
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from sam_runtime.staging_preflight import (
    _UNIT_FILES,
    collect_staging_preflight,
    main,
)


class StagingUnitPreflightTests(unittest.TestCase):
    def _unit_directory(self, root: Path) -> Path:
        unit_dir = root / "systemd"
        unit_dir.mkdir()
        for filename in _UNIT_FILES:
            (unit_dir / filename).write_text("[Unit]\nDescription=fixture\n", encoding="utf-8")
        return unit_dir

    def test_complete_installed_inventory_passes_read_only_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            env = {"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)}
            def runner(command, **kwargs):
                if command[1] == "verify":
                    return subprocess.CompletedProcess(command, 0, "", "")
                if command[1] == "is-enabled":
                    return subprocess.CompletedProcess(command, 1, "disabled", "")
                return subprocess.CompletedProcess(command, 3, "inactive", "")
            with patch("sam_runtime.staging_preflight.subprocess.run", side_effect=runner) as run:
                result = collect_staging_preflight(env)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["failed_checks"], [])
        self.assertEqual(len(result["checks"]), len(_UNIT_FILES) + 3)
        verify_calls = [call for call in run.call_args_list if call.args[0][1] == "verify"]
        enabled_calls = [call for call in run.call_args_list if call.args[0][1] == "is-enabled"]
        active_calls = [call for call in run.call_args_list if call.args[0][1] == "is-active"]
        self.assertEqual(len(verify_calls), 1)
        self.assertEqual(len(verify_calls[0].args[0]) - 2, len(_UNIT_FILES))
        self.assertEqual(len(enabled_calls), 4)
        self.assertEqual(len(active_calls), 4)

    def test_missing_unit_blocks_and_does_not_run_analyzer(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            (unit_dir / "sam2-worker.service").unlink()
            with patch("sam_runtime.staging_preflight.subprocess.run") as run:
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("unit_sam2-worker_service_installed", result["failed_checks"])
        run.assert_not_called()

    def test_symlinked_unit_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            target = Path(directory) / "outside.service"
            target.write_text("[Unit]\n", encoding="utf-8")
            (unit_dir / "sam2-worker.service").unlink()
            (unit_dir / "sam2-worker.service").symlink_to(target)
            with patch("sam_runtime.staging_preflight.subprocess.run"):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertIn("unit_sam2-worker_service_installed", result["failed_checks"])

    def test_invalid_unit_syntax_blocks_without_exposing_tool_output(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            completed = subprocess.CompletedProcess(
                ["systemd-analyze"], 1, "private host detail", "secret path"
            )
            with patch("sam_runtime.staging_preflight.subprocess.run", return_value=completed):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("complete_systemd_unit_inventory_validation", result["failed_checks"])
        self.assertNotIn("private host detail", str(result))
        self.assertNotIn("secret path", str(result))

    def test_enabled_collection_or_timer_unit_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            def runner(command, **kwargs):
                if command[1] == "verify":
                    return subprocess.CompletedProcess(command, 0, "", "")
                if command[1] == "is-enabled":
                    state = "enabled" if command[-1] == "sam2-worker.service" else "disabled"
                    return subprocess.CompletedProcess(command, 0 if state == "enabled" else 1, state, "")
                return subprocess.CompletedProcess(command, 3, "inactive", "")
            with patch("sam_runtime.staging_preflight.subprocess.run", side_effect=runner):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("collection_and_optional_timer_units_disabled", result["failed_checks"])

    def test_active_collection_unit_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            def runner(command, **kwargs):
                if command[1] == "verify":
                    return subprocess.CompletedProcess(command, 0, "", "")
                if command[1] == "is-enabled":
                    return subprocess.CompletedProcess(command, 1, "disabled", "")
                state = "active" if command[-1] == "sam2-worker.service" else "inactive"
                return subprocess.CompletedProcess(command, 0 if state == "active" else 3, state, "")
            with patch("sam_runtime.staging_preflight.subprocess.run", side_effect=runner):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("collection_and_optional_timer_units_inactive", result["failed_checks"])


    def test_disabled_text_with_unexpected_success_exit_code_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            def runner(command, **kwargs):
                if command[1] == "verify":
                    return subprocess.CompletedProcess(command, 0, "", "")
                if command[1] == "is-enabled":
                    return subprocess.CompletedProcess(command, 0, "disabled", "")
                return subprocess.CompletedProcess(command, 3, "inactive", "")
            with patch("sam_runtime.staging_preflight.subprocess.run", side_effect=runner):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("collection_and_optional_timer_units_disabled", result["failed_checks"])

    def test_inactive_text_with_unexpected_success_exit_code_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            unit_dir = self._unit_directory(Path(directory))
            def runner(command, **kwargs):
                if command[1] == "verify":
                    return subprocess.CompletedProcess(command, 0, "", "")
                if command[1] == "is-enabled":
                    return subprocess.CompletedProcess(command, 1, "disabled", "")
                return subprocess.CompletedProcess(command, 0, "inactive", "")
            with patch("sam_runtime.staging_preflight.subprocess.run", side_effect=runner):
                result = collect_staging_preflight({"SAM_STAGING_SYSTEMD_DIR": str(unit_dir)})
        self.assertEqual(result["status"], "blocked")
        self.assertIn("collection_and_optional_timer_units_inactive", result["failed_checks"])

    def test_cli_emits_fixed_json_and_blocked_exit_code(self):
        output = io.StringIO()
        blocked = {"status": "blocked", "checks": [], "failed_checks": ["unit_missing"]}
        with patch("sam_runtime.staging_preflight.collect_staging_preflight", return_value=blocked), \
             redirect_stdout(output):
            with self.assertRaises(SystemExit) as raised:
                main()
        self.assertEqual(raised.exception.code, 1)
        self.assertIn('"status":"blocked"', output.getvalue())
        self.assertNotIn("secret", output.getvalue())


if __name__ == "__main__":
    unittest.main()
