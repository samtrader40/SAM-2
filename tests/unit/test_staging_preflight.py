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
            completed = subprocess.CompletedProcess(["systemd-analyze"], 0, "", "")
            with patch("sam_runtime.staging_preflight.subprocess.run", return_value=completed) as run:
                result = collect_staging_preflight(env)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["failed_checks"], [])
        self.assertEqual(len(result["checks"]), len(_UNIT_FILES) + 1)
        self.assertEqual(run.call_args.args[0][1], "verify")
        self.assertEqual(len(run.call_args.args[0]) - 2, len(_UNIT_FILES))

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
