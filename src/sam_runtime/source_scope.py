"""Machine-readable enforcement of the approved geographic discovery scope."""
from __future__ import annotations

import json
from pathlib import Path

_SCOPE_PATH = Path(__file__).resolve().parent / "data" / "source_coverage_scope.json"
_EXPECTED_REGIONS = {"all_arab_league_members", "east_asia", "south_asia", "all_europe"}


def load_scope(path: Path = _SCOPE_PATH) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    members = data.get("arab_league_members", [])
    codes = [item.get("iso2") for item in members]
    if len(members) != 22 or len(set(codes)) != 22 or any(
        not isinstance(code, str) or len(code) != 2 for code in codes
    ):
        raise ValueError("Arab League scope must contain 22 unique ISO-2 entries")
    if set(data.get("approved_regions", [])) != _EXPECTED_REGIONS:
        raise ValueError("Unexpected geographic scope expansion or contraction")

    definitions = data.get("region_definitions", {})
    if set(definitions) != _EXPECTED_REGIONS:
        raise ValueError("Every approved region must have exactly one country definition")
    for region, definition in definitions.items():
        region_codes = definition.get("iso2", [])
        if not region_codes or len(region_codes) != len(set(region_codes)):
            raise ValueError(f"{region} must contain unique country codes")
        if any(not isinstance(code, str) or len(code) != 2 for code in region_codes):
            raise ValueError(f"{region} contains an invalid ISO-2 country code")
    if set(definitions["all_arab_league_members"]["iso2"]) != set(codes):
        raise ValueError("Arab League region definition differs from canonical member list")

    required_families = data.get("required_source_families", [])
    if len(required_families) < 7 or len(set(required_families)) != len(required_families):
        raise ValueError("Required source-family checklist is incomplete or duplicated")
    domains = data.get("source_domains", [])
    if len(domains) != 3 or len(set(domains)) != 3:
        raise ValueError("All three approved source domains must be present")
    return data


def is_excluded_data_family(value: str) -> bool:
    return value in set(load_scope()["excluded_data_families"])


def country_codes_by_region(path: Path = _SCOPE_PATH) -> dict[str, tuple[str, ...]]:
    scope = load_scope(path)
    return {
        region: tuple(definition["iso2"])
        for region, definition in scope["region_definitions"].items()
    }
