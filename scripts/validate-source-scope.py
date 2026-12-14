#!/usr/bin/env python3
"""Validate SAM-2's approved geographic discovery policy without activating sources."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sam_runtime.source_scope import country_codes_by_region, load_scope  # noqa: E402


def main() -> int:
    scope = load_scope()
    regions = country_codes_by_region()
    summary = {
        "policy_version": scope["policy_version"],
        "regions": {
            name: {"country_count": len(codes), "iso2": list(codes)}
            for name, codes in regions.items()
        },
        "arab_league_members": len(scope["arab_league_members"]),
        "source_domains": scope["source_domains"],
        "required_source_families": scope["required_source_families"],
        "collection_languages": scope["collection_languages"],
        "excluded_data_families": scope["excluded_data_families"],
        "source_activation": "disabled_until_source_specific_approval",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
