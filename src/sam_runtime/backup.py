"""Safe PostgreSQL logical backup, manifest verification, and bounded retention."""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import parse_qs, unquote, urlsplit


_BACKUP_NAME = re.compile(r"^sam2-[0-9]{8}T[0-9]{12}Z\.dump$")
_MANIFEST_SUFFIX = ".json"


def _pgpass_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace(":", "\\:")


def _connection_parts(database_url: str) -> dict[str, str]:
    parsed = urlsplit(database_url)
    if parsed.scheme not in {"postgresql", "postgres"}:
        raise ValueError("Backup connection must use PostgreSQL")
    if not parsed.hostname or not parsed.username or not parsed.path.strip("/"):
        raise ValueError("Backup connection must include host, username, and database")
    query = parse_qs(parsed.query)
    parts = {
        "host": parsed.hostname,
        "port": str(parsed.port or 5432),
        "database": unquote(parsed.path.lstrip("/")),
        "username": unquote(parsed.username),
        "password": unquote(parsed.password or ""),
        "sslmode": query.get("sslmode", [""])[0],
        "sslrootcert": query.get("sslrootcert", [""])[0],
        "sslcert": query.get("sslcert", [""])[0],
        "sslkey": query.get("sslkey", [""])[0],
    }
    if any(any(ord(char) < 32 or ord(char) == 127 for char in value)
           for value in parts.values()):
        raise ValueError("Backup connection fields cannot contain control characters")
    return parts


def _pg_environment(database_url: str):
    parts = _connection_parts(database_url)
    temp = tempfile.TemporaryDirectory(prefix="sam2-pgpass-")
    passfile = Path(temp.name) / "pgpass"
    entry = ":".join(_pgpass_escape(parts[key]) for key in
                     ("host", "port", "database", "username", "password"))
    passfile.write_text(entry + "\n", encoding="utf-8")
    os.chmod(passfile, 0o600)
    env = os.environ.copy()
    env.pop("PGPASSWORD", None)
    env.pop("SAM_BACKUP_DATABASE_URL", None)
    env.pop("SAM_DATABASE_URL", None)
    env["PGCONNECT_TIMEOUT"] = "10"
    env["PGPASSFILE"] = str(passfile)
    if parts["sslmode"]:
        env["PGSSLMODE"] = parts["sslmode"]
    for key, env_key in (("sslrootcert", "PGSSLROOTCERT"),
                         ("sslcert", "PGSSLCERT"), ("sslkey", "PGSSLKEY")):
        if parts[key]:
            env[env_key] = parts[key]
    return parts, env, temp


def _run(command: list[str], *, env=None) -> subprocess.CompletedProcess:
    child_env = dict(os.environ if env is None else env)
    for secret_key in ("PGPASSWORD", "SAM_BACKUP_DATABASE_URL", "SAM_DATABASE_URL"):
        child_env.pop(secret_key, None)
    try:
        return subprocess.run(command, check=True, capture_output=True, text=True, env=child_env)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Required PostgreSQL utility is unavailable: {Path(command[0]).name}") from exc
    except subprocess.CalledProcessError as exc:
        # Never echo command arguments or database connection details.
        detail = (exc.stderr or "").strip().splitlines()
        safe_detail = detail[-1][:240] if detail else "PostgreSQL utility failed"
        raise RuntimeError(f"{Path(command[0]).name} failed: {safe_detail}") from None


def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def inspect_backup(archive: Path) -> dict:
    """Verify manifest, archive identity, size, and SHA-256 without pg_restore."""
    archive = archive.expanduser()
    if archive.is_symlink():
        raise ValueError("Backup path must not be a symbolic link")
    archive = archive.resolve(strict=True)
    if not _BACKUP_NAME.fullmatch(archive.name) or not archive.is_file():
        raise ValueError("Backup path is not a SAM-2 managed archive")
    manifest_path = archive.with_name(archive.name + _MANIFEST_SUFFIX)
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("Backup manifest is missing")
    if manifest_path.stat().st_size > 65536:
        raise ValueError("Backup manifest exceeds the allowed size")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("Backup manifest must be a JSON object")
    if manifest.get("format") != "postgresql-custom" or manifest.get("file") != archive.name:
        raise ValueError("Backup manifest format or archive name is invalid")
    actual_size = archive.stat().st_size
    actual_digest = _digest(archive)
    if manifest.get("size_bytes") != actual_size or manifest.get("sha256") != actual_digest:
        raise ValueError("Backup checksum or size does not match manifest")
    created_value = manifest.get("created_at")
    if not isinstance(created_value, str):
        raise ValueError("Backup manifest timestamp is missing")
    created_at = datetime.fromisoformat(created_value)
    if created_at.tzinfo is None:
        raise ValueError("Backup manifest timestamp must include a timezone")
    filename_created_at = datetime.strptime(
        archive.stem, "sam2-%Y%m%dT%H%M%S%fZ"
    ).replace(tzinfo=timezone.utc)
    if abs((created_at.astimezone(timezone.utc) - filename_created_at).total_seconds()) > 300:
        raise ValueError("Backup manifest timestamp does not match archive identity")
    return {
        "file": archive.name,
        "created_at": created_at.astimezone(timezone.utc),
        "sha256": actual_digest,
        "size_bytes": actual_size,
    }


def inspect_latest_backup(directory: Path, *, now: datetime | None = None) -> dict:
    """Return a fixed safe health summary for the newest backup candidate."""
    directory = directory.expanduser()
    if directory.is_symlink():
        return {"status": "invalid", "age_seconds": 0, "size_bytes": 0}
    try:
        if not directory.exists():
            return {"status": "missing", "age_seconds": 0, "size_bytes": 0}
        if not directory.is_dir():
            return {"status": "invalid", "age_seconds": 0, "size_bytes": 0}
        archives = [
            item for item in directory.iterdir()
            if item.name.startswith("sam2-") and item.name.endswith(".dump")
        ]
        if not archives:
            orphan_manifests = list(directory.glob("sam2-*.dump.json"))
            status = "invalid" if orphan_manifests else "missing"
            return {"status": status, "age_seconds": 0, "size_bytes": 0}
        # The archive name embeds the UTC creation timestamp. Use that stable,
        # validated naming order rather than mutable filesystem mtimes.
        archives.sort(key=lambda item: item.name, reverse=True)
        latest = inspect_backup(archives[0])
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise ValueError("Health clock must be timezone-aware")
        age = (current.astimezone(timezone.utc) - latest["created_at"]).total_seconds()
        if age < -300:
            raise ValueError("Backup timestamp is unexpectedly in the future")
        return {
            "status": "ok",
            "age_seconds": max(0, int(age)),
            "size_bytes": latest["size_bytes"],
        }
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        return {"status": "invalid", "age_seconds": 0, "size_bytes": 0}


def inspect_backup_storage(directory: Path, *, min_free_bytes: int = 5 * 1024**3,
                           min_free_percent: float = 10.0,
                           min_free_inodes_percent: float = 5.0) -> dict:
    """Inspect filesystem capacity without walking files or changing storage."""
    if min_free_bytes < 0 or not 0 <= min_free_percent <= 100 or not 0 <= min_free_inodes_percent <= 100:
        raise ValueError("Backup storage thresholds are outside their valid range")
    directory = directory.expanduser()
    if directory.is_symlink():
        return {"status": "invalid", "free_bytes": 0,
                "free_percent": 0.0, "free_inodes_percent": None}
    try:
        if not directory.exists():
            return {"status": "missing", "free_bytes": 0,
                    "free_percent": 0.0, "free_inodes_percent": None}
        if not directory.is_dir():
            return {"status": "invalid", "free_bytes": 0,
                    "free_percent": 0.0, "free_inodes_percent": None}
        stats = os.statvfs(directory)
        block_size = stats.f_frsize or stats.f_bsize
        total_bytes = stats.f_blocks * block_size
        free_bytes = stats.f_bavail * block_size
        if total_bytes <= 0 or block_size <= 0:
            return {"status": "unavailable", "free_bytes": 0,
                    "free_percent": 0.0, "free_inodes_percent": None}
        free_percent = round((free_bytes / total_bytes) * 100, 2)
        free_inodes_percent = (
            round((stats.f_favail / stats.f_files) * 100, 2)
            if stats.f_files > 0 else None
        )
        low_space = free_bytes < min_free_bytes or free_percent < min_free_percent
        low_inodes = (
            free_inodes_percent is not None
            and free_inodes_percent < min_free_inodes_percent
        )
        status = "low_space" if low_space else "low_inodes" if low_inodes else "ok"
        if low_space and low_inodes:
            status = "low_space_and_inodes"
        return {
            "status": status,
            "free_bytes": int(free_bytes),
            "free_percent": free_percent,
            "free_inodes_percent": free_inodes_percent,
        }
    except OSError:
        return {"status": "unavailable", "free_bytes": 0,
                "free_percent": 0.0, "free_inodes_percent": None}


def verify_backup(archive: Path) -> dict:
    metadata = inspect_backup(archive)
    listing = _run(["pg_restore", "--list", str(archive.expanduser().resolve(strict=True))])
    if not listing.stdout.strip():
        raise ValueError("Backup archive contains no restore entries")
    return {
        "file": metadata["file"],
        "sha256": metadata["sha256"],
        "size_bytes": metadata["size_bytes"],
        "restore_entries": sum(1 for line in listing.stdout.splitlines()
                               if line.strip() and not line.lstrip().startswith(";")),
    }

def create_backup(output_dir: Path, database_url: str) -> Path:
    output_dir = output_dir.expanduser()
    if output_dir.is_symlink():
        raise ValueError("Backup directory must not be a symbolic link")
    output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not output_dir.is_dir():
        raise ValueError("Backup directory must be a real directory")
    os.chmod(output_dir, 0o700)
    created_at = datetime.now(timezone.utc)
    timestamp = created_at.strftime("%Y%m%dT%H%M%S%fZ")
    archive = output_dir / f"sam2-{timestamp}.dump"
    with tempfile.NamedTemporaryFile(prefix=".sam2-backup-", suffix=".tmp",
                                     dir=output_dir, delete=False) as temporary:
        temp_archive = Path(temporary.name)
    parts, env, temp_credentials = _pg_environment(database_url)
    try:
        version = _run(["pg_dump", "--version"]).stdout.strip()
        command = [
            "pg_dump", "--no-password", "--format=custom", "--no-owner", "--no-acl",
            "--host", parts["host"], "--port", parts["port"],
            "--username", parts["username"], "--dbname", parts["database"],
            "--file", str(temp_archive),
        ]
        _run(command, env=env)
        if not temp_archive.is_file() or temp_archive.stat().st_size == 0:
            raise RuntimeError("pg_dump did not create a non-empty archive")
        os.chmod(temp_archive, 0o600)
        with temp_archive.open("rb") as stream:
            os.fsync(stream.fileno())
        digest = _digest(temp_archive)
        size = temp_archive.stat().st_size
        os.replace(temp_archive, archive)
        manifest = {
            "format": "postgresql-custom",
            "created_at": created_at.isoformat(),
            "database": parts["database"],
            "file": archive.name,
            "sha256": digest,
            "size_bytes": size,
            "pg_dump_version": version,
        }
        manifest_path = archive.with_name(archive.name + _MANIFEST_SUFFIX)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix=".sam2-manifest-",
                                         suffix=".tmp", dir=output_dir, delete=False) as stream:
            json.dump(manifest, stream, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
            temp_manifest = Path(stream.name)
        os.chmod(temp_manifest, 0o600)
        os.replace(temp_manifest, manifest_path)
        return archive
    finally:
        temp_credentials.cleanup()
        if temp_archive.exists():
            temp_archive.unlink()


def prune_backups(output_dir: Path, *, retention_days: int, retention_count: int) -> int:
    if retention_days < 1 or retention_count < 1:
        raise ValueError("Backup retention days and count must be positive")
    output_dir = output_dir.expanduser()
    if output_dir.is_symlink():
        raise ValueError("Backup directory must not be a symbolic link")
    output_dir = output_dir.resolve(strict=True)
    if not output_dir.is_dir():
        raise ValueError("Backup directory must be a real directory")
    complete = []
    for archive in output_dir.glob("sam2-*.dump"):
        if archive.is_symlink() or not archive.is_file():
            continue
        manifest = archive.with_name(archive.name + _MANIFEST_SUFFIX)
        if manifest.is_symlink() or not manifest.is_file():
            continue
        complete.append(archive)
    complete.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
    removed = 0
    for index, archive in enumerate(complete):
        recent = datetime.fromtimestamp(archive.stat().st_mtime, timezone.utc) >= cutoff
        if index < retention_count or recent:
            continue
        archive.unlink()
        archive.with_name(archive.name + _MANIFEST_SUFFIX).unlink()
        removed += 1
    return removed


def main() -> None:
    parser = argparse.ArgumentParser(description="Create and verify a SAM-2 PostgreSQL logical backup")
    parser.add_argument("--output-dir", default=os.getenv("SAM_BACKUP_DIR", "/var/lib/sam2/backups"))
    parser.add_argument("--verify-only", metavar="ARCHIVE")
    parser.add_argument("--prune", action="store_true")
    args = parser.parse_args()
    try:
        if args.verify_only:
            result = verify_backup(Path(args.verify_only))
        else:
            database_url = os.getenv("SAM_BACKUP_DATABASE_URL", "").strip()
            if not database_url:
                raise ValueError("SAM_BACKUP_DATABASE_URL is required")
            output_dir = Path(args.output_dir)
            archive = create_backup(output_dir, database_url)
            result = verify_backup(archive)
            if args.prune:
                days = int(os.getenv("SAM_BACKUP_RETENTION_DAYS", "30"))
                count = int(os.getenv("SAM_BACKUP_RETENTION_COUNT", "14"))
                result["pruned_backups"] = prune_backups(
                    output_dir, retention_days=days, retention_count=count
                )
        print(json.dumps({"status": "ok", **result}, ensure_ascii=False, separators=(",", ":")))
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)[:240]}, ensure_ascii=False))
        raise SystemExit(2)


if __name__ == "__main__":
    main()
