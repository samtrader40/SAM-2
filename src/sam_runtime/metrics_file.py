"""Atomic local Prometheus textfile output for SAM-2 metrics."""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

from .health import collect_metrics_health_from_environment
from .metrics import render_prometheus


_MAX_METRICS_BYTES = 4 * 1024 * 1024
_METRICS_MODE = 0o640


def write_metrics_atomically(output_path: Path, content: str) -> Path:
    """Replace a local metrics file atomically without following output symlinks."""
    output_path = Path(output_path).expanduser()
    if not output_path.name or output_path.name in {".", ".."}:
        raise ValueError("A regular metrics output filename is required")
    encoded = content.encode("utf-8")
    if not encoded or len(encoded) > _MAX_METRICS_BYTES or b"\x00" in encoded:
        raise ValueError("Metrics output is empty or exceeds the allowed size")

    parent = output_path.parent.resolve(strict=True)
    if not parent.is_dir():
        raise ValueError("Metrics output parent must be an existing directory")
    target = parent / output_path.name
    if target.is_symlink():
        raise ValueError("Metrics output must not be a symbolic link")
    if target.exists() and not target.is_file():
        raise ValueError("Metrics output must be a regular file")

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=parent
    )
    temporary = Path(temporary_name)
    try:
        os.fchmod(fd, _METRICS_MODE)
        with os.fdopen(fd, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        if target.is_symlink():
            raise ValueError("Metrics output must not be a symbolic link")
        if target.exists() and not target.is_file():
            raise ValueError("Metrics output must be a regular file")
        os.replace(temporary, target)
        directory_fd = os.open(parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Write SAM-2 Prometheus metrics atomically to a local textfile.")
    parser.add_argument(
        "--output",
        default=os.environ.get("SAM_METRICS_OUTPUT_FILE", ""),
        help="destination file; may also be set with SAM_METRICS_OUTPUT_FILE",
    )
    args = parser.parse_args()
    if not args.output.strip():
        print("sam2-metrics-file: an output path is required", file=sys.stderr)
        raise SystemExit(2)
    if not os.environ.get("SAM_METRICS_DATABASE_URL", "").strip():
        print("sam2-metrics-file: SAM_METRICS_DATABASE_URL is required", file=sys.stderr)
        raise SystemExit(2)
    try:
        snapshot = collect_metrics_health_from_environment()
        content = render_prometheus(snapshot)
        write_metrics_atomically(Path(args.output), content)
    except Exception:
        print("sam2-metrics-file: metrics file could not be updated", file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
