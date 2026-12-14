"""Read-only host preflight for the complete SAM-2 systemd unit inventory."""
from __future__ import annotations

import json
import os
from pathlib import Path
import stat
import subprocess


_UNIT_FILES = (
    "sam2-scheduler.service",
    "sam2-worker.service",
    "sam2-review-api.service",
    "sam2-backup.service",
    "sam2-backup.timer",
    "sam2-metrics.service",
    "sam2-metrics.timer",
)


def _result(name: str, passed: bool) -> dict:
    return {"name": name, "status": "pass" if passed else "fail"}


def _unit_is_safely_disabled(systemctl: str, unit: str) -> bool:
    """Return true only for explicitly disabled or masked units; never change state."""
    try:
        result = subprocess.run(
            [systemctl, "is-enabled", unit],
            check=False, capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    state = result.stdout.strip().lower()
    return result.returncode == 1 and state in {"disabled", "masked"}


def _unit_is_inactive(systemctl: str, unit: str) -> bool:
    """Return true only for explicitly inactive units; never change state."""
    try:
        result = subprocess.run(
            [systemctl, "is-active", unit],
            check=False, capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 3 and result.stdout.strip().lower() == "inactive"


def collect_staging_preflight(environment: dict[str, str] | None = None) -> dict:
    """Check installed unit files and syntax without starting or changing services."""
    env = dict(os.environ if environment is None else environment)
    unit_dir = Path(env.get("SAM_STAGING_SYSTEMD_DIR", "/etc/systemd/system"))
    checks: list[dict] = []
    unit_paths: list[Path] = []

    for filename in _UNIT_FILES:
        path = unit_dir / filename
        try:
            info = path.stat(follow_symlinks=False)
            installed = stat.S_ISREG(info.st_mode) and not path.is_symlink()
        except OSError:
            installed = False
        checks.append(_result(f"unit_{filename.replace('.', '_')}_installed", installed))
        if installed:
            unit_paths.append(path)

    all_installed = len(unit_paths) == len(_UNIT_FILES)
    syntax_ok = False
    if all_installed:
        analyzer = env.get("SAM_STAGING_SYSTEMD_ANALYZE", "systemd-analyze")
        try:
            result = subprocess.run(
                [analyzer, "verify", *(str(path) for path in unit_paths)],
                check=False, capture_output=True, text=True, timeout=30,
            )
            syntax_ok = result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            syntax_ok = False
    checks.append(_result("complete_systemd_unit_inventory_validation", syntax_ok))

    protected_units = (
        "sam2-scheduler.service",
        "sam2-worker.service",
        "sam2-backup.timer",
        "sam2-metrics.timer",
    )
    systemctl = env.get("SAM_STAGING_SYSTEMCTL", "systemctl")
    disabled_ok = all(
        _unit_is_safely_disabled(systemctl, unit) for unit in protected_units
    ) if all_installed else False
    checks.append(_result("collection_and_optional_timer_units_disabled", disabled_ok))
    inactive_ok = all(
        _unit_is_inactive(systemctl, unit) for unit in protected_units
    ) if all_installed else False
    checks.append(_result("collection_and_optional_timer_units_inactive", inactive_ok))

    failed = [item["name"] for item in checks if item["status"] == "fail"]
    return {
        "status": "blocked" if failed else "ready",
        "checks": checks,
        "failed_checks": failed,
    }


def main() -> None:
    try:
        result = collect_staging_preflight()
    except Exception:
        print(json.dumps({"status": "unavailable", "error": "preflight_failed"}))
        raise SystemExit(2)
    print(json.dumps(result, separators=(",", ":")))
    raise SystemExit(1 if result["status"] == "blocked" else 0)


if __name__ == "__main__":
    main()
