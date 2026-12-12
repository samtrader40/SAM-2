"""Unit tests for backup metadata, credentials, verification, and retention."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from sam_runtime.backup import (
    _connection_parts, _pg_environment, _pgpass_escape, _run,
    create_backup, inspect_backup, inspect_backup_storage, inspect_latest_backup,
    prune_backups, verify_backup,
)


class BackupConnectionTests(unittest.TestCase):
    def test_connection_url_is_split_without_putting_password_in_command_arguments(self):
        parts = _connection_parts(
            "postgresql://backup_user:p%40ss%3Aword@db.example:5433/sam2?sslmode=verify-full"
        )
        self.assertEqual(parts["host"], "db.example")
        self.assertEqual(parts["port"], "5433")
        self.assertEqual(parts["database"], "sam2")
        self.assertEqual(parts["username"], "backup_user")
        self.assertEqual(parts["password"], "p@ss:word")
        self.assertEqual(parts["sslmode"], "verify-full")
        self.assertEqual(_pgpass_escape(r"a:b\\c"), r"a\:b\\\\c")

    def test_pgpass_is_private_and_password_is_not_exported_as_environment_variable(self):
        parts, env, temp = _pg_environment(
            "postgresql://backup_user:secret@localhost:5432/sam2"
        )
        try:
            passfile = Path(env["PGPASSFILE"])
            self.assertEqual(passfile.stat().st_mode & 0o777, 0o600)
            self.assertIn("secret", passfile.read_text(encoding="utf-8"))
            self.assertNotIn("PGPASSWORD", env)
            self.assertEqual(parts["username"], "backup_user")
        finally:
            temp.cleanup()

    def test_postgres_utility_child_environment_drops_secret_urls(self):
        with patch.dict(os.environ, {
            "SAM_BACKUP_DATABASE_URL": "postgresql://user:secret@host/db",
            "SAM_DATABASE_URL": "postgresql://user:secret@host/db",
            "PGPASSWORD": "secret",
        }), patch("sam_runtime.backup.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(["pg_restore"], 0, "ok", "")
            _run(["pg_restore", "--version"])
        child_env = run.call_args.kwargs["env"]
        self.assertNotIn("SAM_BACKUP_DATABASE_URL", child_env)
        self.assertNotIn("SAM_DATABASE_URL", child_env)
        self.assertNotIn("PGPASSWORD", child_env)

    def test_control_characters_in_credentials_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "control characters"):
            _connection_parts("postgresql://user:secret%0Ainjected@localhost:5432/sam2")

    def test_non_postgres_url_is_rejected(self):
        with self.assertRaises(ValueError):
            _connection_parts("sqlite:///sam2.db")


class BackupVerificationTests(unittest.TestCase):
    def test_verify_checks_digest_size_and_restore_listing(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "sam2-20261212T153000123456Z.dump"
            payload = b"synthetic-postgres-custom-archive"
            archive.write_bytes(payload)
            manifest = {
                "format": "postgresql-custom",
                "created_at": datetime(2026, 12, 12, 15, 30, tzinfo=timezone.utc).isoformat(),
                "file": archive.name,
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size_bytes": len(payload),
            }
            archive.with_name(archive.name + ".json").write_text(json.dumps(manifest))
            completed = subprocess.CompletedProcess(["pg_restore"], 0, "; Archive\n1; 0 TABLE public demo", "")
            with patch("sam_runtime.backup._run", return_value=completed) as run:
                result = verify_backup(archive)
            self.assertEqual(result["sha256"], manifest["sha256"])
            self.assertEqual(result["size_bytes"], len(payload))
            self.assertEqual(result["restore_entries"], 1)
            self.assertEqual(run.call_args.args[0][0], "pg_restore")

    def test_backup_storage_reports_low_disk_and_inode_capacity(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch("sam_runtime.backup.os.statvfs", return_value=SimpleNamespace(
                 f_frsize=4096, f_bsize=4096, f_blocks=1000, f_bavail=50,
                 f_files=1000, f_favail=20,
             )):
            result = inspect_backup_storage(
                Path(directory), min_free_bytes=300000,
                min_free_percent=10, min_free_inodes_percent=5,
            )
        self.assertEqual(result, {
            "status": "low_space_and_inodes",
            "free_bytes": 204800,
            "free_percent": 5.0,
            "free_inodes_percent": 2.0,
        })

    def test_backup_storage_reports_healthy_capacity(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch("sam_runtime.backup.os.statvfs", return_value=SimpleNamespace(
                 f_frsize=4096, f_bsize=4096, f_blocks=1000, f_bavail=500,
                 f_files=1000, f_favail=200,
             )):
            result = inspect_backup_storage(Path(directory), min_free_bytes=1024 * 1024)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["free_percent"], 50.0)
        self.assertEqual(result["free_inodes_percent"], 20.0)

    def test_backup_storage_handles_unavailable_and_missing_paths(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch("sam_runtime.backup.os.statvfs", side_effect=OSError("private host detail")):
            result = inspect_backup_storage(Path(directory))
        self.assertEqual(result["status"], "unavailable")
        self.assertNotIn("private host detail", json.dumps(result))
        with tempfile.TemporaryDirectory() as directory:
            missing = inspect_backup_storage(Path(directory) / "absent")
        self.assertEqual(missing["status"], "missing")

    def test_latest_backup_health_reports_age_without_pg_restore(self):
        from datetime import datetime, timedelta, timezone
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "sam2-20261212T153000123456Z.dump"
            payload = b"synthetic-postgres-custom-archive"
            archive.write_bytes(payload)
            created = datetime(2026, 12, 12, 15, 30, tzinfo=timezone.utc)
            archive.with_name(archive.name + ".json").write_text(json.dumps({
                "format": "postgresql-custom",
                "file": archive.name,
                "created_at": created.isoformat(),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size_bytes": len(payload),
            }))
            health = inspect_latest_backup(
                Path(directory), now=created + timedelta(hours=2, seconds=15)
            )
            self.assertEqual(health, {
                "status": "ok", "age_seconds": 7215, "size_bytes": len(payload)
            })

    def test_latest_backup_selection_uses_embedded_timestamp_not_mtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            entries = []
            for name, created in [
                ("sam2-20261210T153000123456Z.dump", datetime(2026, 12, 10, 15, 30, tzinfo=timezone.utc)),
                ("sam2-20261211T153000123456Z.dump", datetime(2026, 12, 11, 15, 30, tzinfo=timezone.utc)),
            ]:
                archive = root / name
                payload = name.encode()
                archive.write_bytes(payload)
                archive.with_name(name + ".json").write_text(json.dumps({
                    "format": "postgresql-custom", "file": name,
                    "created_at": created.isoformat(),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "size_bytes": len(payload),
                }))
                entries.append(archive)
            # Deliberately give the older archive a newer filesystem mtime.
            os.utime(entries[0], None)
            os.utime(entries[1], (1, 1))
            health = inspect_latest_backup(
                root, now=datetime(2026, 12, 12, 15, 30, tzinfo=timezone.utc)
            )
            self.assertEqual(health["status"], "ok")
            self.assertEqual(health["age_seconds"], 86400)

    def test_latest_backup_rejects_manifest_timestamp_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "sam2-20261212T153000123456Z.dump"
            payload = b"synthetic-archive"
            archive.write_bytes(payload)
            archive.with_name(archive.name + ".json").write_text(json.dumps({
                "format": "postgresql-custom", "file": archive.name,
                "created_at": datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc).isoformat(),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size_bytes": len(payload),
            }))
            self.assertEqual(inspect_latest_backup(Path(directory))["status"], "invalid")

    def test_latest_backup_health_distinguishes_missing_and_corrupt_archives(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(
                inspect_latest_backup(root)["status"], "missing"
            )
            archive = root / "sam2-20261212T153000123456Z.dump"
            archive.write_bytes(b"corrupt")
            self.assertEqual(
                inspect_latest_backup(root)["status"], "invalid"
            )
            archive.unlink()
            (root / (archive.name + ".json")).write_text("{}")
            self.assertEqual(
                inspect_latest_backup(root)["status"], "invalid"
            )

    def test_verify_rejects_modified_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "sam2-20261212T153000123456Z.dump"
            archive.write_bytes(b"modified")
            archive.with_name(archive.name + ".json").write_text(json.dumps({
                "format": "postgresql-custom", "file": archive.name,
                "sha256": "0" * 64, "size_bytes": 8,
            }))
            with self.assertRaisesRegex(ValueError, "checksum"):
                verify_backup(archive)

    def test_create_backup_uses_pgpass_and_never_exposes_password_in_pg_dump_args(self):
        with tempfile.TemporaryDirectory() as directory:
            captured = {}
            # Version is queried first; the second invocation writes the archive.
            def run(command, *, env=None):
                captured.setdefault("commands", []).append(command)
                if command == ["pg_dump", "--version"]:
                    return subprocess.CompletedProcess(command, 0, "pg_dump (PostgreSQL) 16.0", "")
                output = Path(command[command.index("--file") + 1])
                output.write_bytes(b"synthetic-dump")
                captured["env"] = env
                return subprocess.CompletedProcess(command, 0, "", "")
            started_at = datetime(2026, 12, 13, 1, 0, tzinfo=timezone.utc)
            clock_values = iter([started_at, started_at + timedelta(minutes=10)])
            clock = SimpleNamespace(now=lambda tz: next(clock_values))
            with patch("sam_runtime.backup.datetime", clock), patch(
                "sam_runtime.backup._run", side_effect=run
            ):
                archive = create_backup(
                    Path(directory),
                    "postgresql://backup_user:secret@localhost:5432/sam2",
                )
            self.assertTrue(archive.exists())
            self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
            dump_command = captured["commands"][1]
            self.assertNotIn("secret", " ".join(dump_command))
            self.assertNotIn("PGPASSWORD", captured["env"])
            self.assertNotIn("SAM_BACKUP_DATABASE_URL", captured["env"])
            self.assertTrue(archive.with_name(archive.name + ".json").exists())
            self.assertEqual(inspect_backup(archive)["created_at"], started_at)


class BackupRetentionTests(unittest.TestCase):
    def test_retention_keeps_latest_count_and_everything_inside_age_window(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archives = []
            for index in range(4):
                archive = root / f"sam2-20261212T15300{index}123456Z.dump"
                archive.write_bytes(b"backup")
                archive.with_name(archive.name + ".json").write_text("{}")
                old_time = (datetime.now(timezone.utc) - timedelta(days=40-index)).timestamp()
                os.utime(archive, (old_time, old_time))
                archives.append(archive)
            orphan = root / "sam2-20261212T153099123456Z.dump"
            orphan.write_bytes(b"orphan")
            old = (datetime.now(timezone.utc) - timedelta(days=90)).timestamp()
            os.utime(orphan, (old, old))
            removed = prune_backups(root, retention_days=30, retention_count=2)
            self.assertEqual(removed, 2)
            remaining = list(root.glob("sam2-*.dump"))
            self.assertEqual(len(remaining), 3)  # two newest complete backups plus untouched orphan
            self.assertTrue(orphan.exists())
            self.assertTrue(all(a.exists() and a.with_name(a.name + ".json").exists()
                                for a in archives[-2:]))

    def test_retention_rejects_zero_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                prune_backups(Path(directory), retention_days=0, retention_count=1)


if __name__ == "__main__":
    unittest.main()
