"""Tests for atomic local metrics file replacement and safe CLI behavior."""
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from sam_runtime.metrics_file import main, write_metrics_atomically


class AtomicMetricsFileTests(unittest.TestCase):
    def test_replaces_existing_file_atomically_with_restricted_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sam2.prom"
            output.write_text("old metrics\n", encoding="utf-8")
            result = write_metrics_atomically(output, "sam2_health_healthy 1\n")
            self.assertEqual(result, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "sam2_health_healthy 1\n")
            self.assertEqual(output.stat().st_mode & 0o777, 0o640)
            self.assertEqual(list(Path(directory).glob(".sam2.prom.*.tmp")), [])

    def test_rejects_symlink_without_modifying_its_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "protected.prom"
            target.write_text("protected\n", encoding="utf-8")
            link = root / "sam2.prom"
            link.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symbolic link"):
                write_metrics_atomically(link, "replacement\n")
            self.assertEqual(target.read_text(encoding="utf-8"), "protected\n")
            self.assertTrue(link.is_symlink())

    def test_rejects_directory_and_missing_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, "regular file"):
                write_metrics_atomically(root, "metrics\n")
            with self.assertRaises(FileNotFoundError):
                write_metrics_atomically(root / "missing" / "sam2.prom", "metrics\n")

    def test_failed_write_preserves_previous_complete_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sam2.prom"
            output.write_text("previous complete metrics\n", encoding="utf-8")
            with patch("sam_runtime.metrics_file.os.fsync", side_effect=OSError("disk error")):
                with self.assertRaises(OSError):
                    write_metrics_atomically(output, "new metrics\n")
            self.assertEqual(output.read_text(encoding="utf-8"), "previous complete metrics\n")
            self.assertEqual(list(Path(directory).glob(".sam2.prom.*.tmp")), [])

    def test_rejects_empty_nul_and_oversized_content(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sam2.prom"
            for content in ("", "contains\x00nul", "x" * (4 * 1024 * 1024 + 1)):
                with self.subTest(length=len(content)), self.assertRaises(ValueError):
                    write_metrics_atomically(output, content)
            self.assertFalse(output.exists())

    def test_cli_writes_configured_metrics_file(self):
        snapshot = {"status": "ok", "queue": {}, "backup": {"status": "missing"},
                    "backup_storage": {"status": "missing"}, "degradation_reasons": []}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sam2.prom"
            with patch.dict("os.environ", {"SAM_METRICS_DATABASE_URL": "postgresql://synthetic"}, clear=False), \
                 patch.object(sys, "argv", ["sam2-metrics-file", "--output", str(output)]), \
                 patch("sam_runtime.metrics_file.collect_metrics_health_from_environment", return_value=snapshot):
                main()
            self.assertIn("sam2_health_healthy 1", output.read_text(encoding="utf-8"))
            self.assertEqual(output.stat().st_mode & 0o777, 0o640)

    def test_cli_missing_output_path_fails_without_writing(self):
        stderr = io.StringIO()
        with patch.dict("os.environ", {"SAM_METRICS_DATABASE_URL": "postgresql://synthetic",
                                      "SAM_METRICS_OUTPUT_FILE": ""}, clear=False), \
             patch.object(sys, "argv", ["sam2-metrics-file"]), redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as raised:
                main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("output path is required", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
