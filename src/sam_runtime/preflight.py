"""Read-only deployment preflight for the local SAM-2 metrics textfile service."""
from __future__ import annotations

import grp
import json
import os
from pathlib import Path
import pwd
import stat
import subprocess
import sys

import psycopg


def _result(name: str, passed: bool) -> dict:
    return {"name": name, "status": "pass" if passed else "fail"}


def _secure_env_file(path: Path, service_uid: int) -> bool:
    try:
        if path.is_symlink():
            return False
        info = path.stat(follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            return False
        return info.st_uid in {0, service_uid} and (stat.S_IMODE(info.st_mode) & 0o077) == 0
    except OSError:
        return False

def _directory_info(path: Path) -> os.stat_result | None:
    try:
        if path.is_symlink():
            return None
        info = path.stat(follow_symlinks=False)
        if not stat.S_ISDIR(info.st_mode):
            return None
        return info
    except OSError:
        return None


def _metrics_directory_ready(path: Path, service_uid: int, exporter_gid: int) -> bool:
    info = _directory_info(path)
    if info is None:
        return False
    mode = stat.S_IMODE(info.st_mode)
    return (
        info.st_uid == service_uid
        and info.st_gid == exporter_gid
        and (mode & 0o200) != 0
        and (mode & 0o040) != 0
        and (mode & 0o020) != 0
        and (mode & 0o100) != 0
        and (mode & 0o010) != 0
    )


def _backup_directory_ready(path: Path, service_uid: int, service_groups: set[int]) -> bool:
    info = _directory_info(path)
    if info is None:
        return False
    mode = stat.S_IMODE(info.st_mode)
    if info.st_uid == service_uid:
        access_bits = (mode >> 6) & 0o7
    elif info.st_gid in service_groups:
        access_bits = (mode >> 3) & 0o7
    else:
        access_bits = mode & 0o7
    return (access_bits & 0o5) == 0o5

def _metrics_target_safe(path: Path, exporter_gid: int) -> bool:
    try:
        if path.is_symlink():
            return False
        if not path.exists():
            return True
        info = path.stat(follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            return False
        mode = stat.S_IMODE(info.st_mode)
        return info.st_gid == exporter_gid and mode == 0o640
    except OSError:
        return False


def _check_database(database_url: str) -> bool:
    if not database_url:
        return False
    try:
        with psycopg.connect(database_url, connect_timeout=5, options="-c default_transaction_read_only=on") as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                return cur.fetchone() == (1,)
    except Exception:
        return False


def _verify_systemd_units(analyzer: str, service: Path, timer: Path) -> bool:
    try:
        result = subprocess.run(
            [analyzer, "verify", str(service), str(timer)],
            check=False, capture_output=True, text=True, timeout=20,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def collect_preflight(environment: dict[str, str] | None = None) -> dict:
    """Return only fixed check names and pass/fail states; never echo configuration."""
    env = dict(os.environ if environment is None else environment)
    checks: list[dict] = []

    try:
        service_user = pwd.getpwnam("sam2")
        exporter_group = grp.getgrnam("node-exporter")
        service_group = grp.getgrnam("sam2")
        service_groups = {service_user.pw_gid, service_group.gr_gid}
        service_groups.update(
            group.gr_gid for group in grp.getgrall()
            if "sam2" in group.gr_mem
        )
        identities_ok = True
    except KeyError:
        service_user = None
        exporter_group = None
        service_groups = set()
        identities_ok = False
    checks.append(_result("service_user_and_groups", identities_ok))

    env_file = Path(env.get("SAM_PREFLIGHT_ENV_FILE", "/etc/sam2/runtime.env"))
    checks.append(_result(
        "runtime_environment_file_permissions",
        _secure_env_file(env_file, service_user.pw_uid) if service_user is not None else False,
    ))

    backup_dir = Path(env.get("SAM_BACKUP_DIR", "/var/lib/sam2/backups"))
    backup_ok = (
        _backup_directory_ready(backup_dir, service_user.pw_uid, service_groups)
        if service_user is not None else False
    )
    checks.append(_result("backup_directory_read_access", backup_ok))

    output_path = Path(env.get(
        "SAM_METRICS_OUTPUT_FILE",
        "/var/lib/node_exporter/textfile_collector/sam2.prom",
    ))
    if exporter_group is not None and service_user is not None:
        output_dir_ok = _metrics_directory_ready(
            output_path.parent, service_user.pw_uid, exporter_group.gr_gid
        )
        target_ok = _metrics_target_safe(output_path, exporter_group.gr_gid)
    else:
        output_dir_ok = target_ok = False
    checks.append(_result("metrics_textfile_directory_permissions", output_dir_ok))
    checks.append(_result("metrics_textfile_target_safety", target_ok))

    venv = Path(env.get("SAM2_VENV", "/opt/sam2/venv"))
    executable = venv / "bin" / "sam2-metrics-file"
    try:
        executable_info = executable.stat(follow_symlinks=False)
        executable_ok = stat.S_ISREG(executable_info.st_mode) and bool(executable_info.st_mode & 0o111)
    except OSError:
        executable_ok = False
    checks.append(_result("metrics_writer_executable", executable_ok))

    unit_dir = Path(env.get("SAM_PREFLIGHT_SYSTEMD_DIR", "/etc/systemd/system"))
    service_unit = unit_dir / "sam2-metrics.service"
    timer_unit = unit_dir / "sam2-metrics.timer"
    units_present = (
        service_unit.is_file() and not service_unit.is_symlink()
        and timer_unit.is_file() and not timer_unit.is_symlink()
    )
    checks.append(_result("metrics_systemd_units_installed", units_present))
    analyzer_ok = (
        _verify_systemd_units(
            env.get("SAM_PREFLIGHT_SYSTEMD_ANALYZE", "systemd-analyze"),
            service_unit, timer_unit,
        ) if units_present else False
    )
    checks.append(_result("metrics_systemd_unit_validation", analyzer_ok))

    database_ok = _check_database(env.get("SAM_DATABASE_URL", "").strip())
    checks.append(_result("database_read_only_connectivity", database_ok))

    failed = [item["name"] for item in checks if item["status"] == "fail"]
    return {
        "status": "blocked" if failed else "ready",
        "checks": checks,
        "failed_checks": failed,
    }


def main() -> None:
    try:
        result = collect_preflight()
    except Exception:
        print(json.dumps({"status": "unavailable", "error": "preflight_failed"}))
        raise SystemExit(2)
    print(json.dumps(result, separators=(",", ":")))
    raise SystemExit(1 if result["status"] == "blocked" else 0)


if __name__ == "__main__":
    main()
