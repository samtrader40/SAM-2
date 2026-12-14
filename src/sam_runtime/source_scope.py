"""Machine-readable enforcement of the approved geographic discovery scope."""
from __future__ import annotations
import json
from pathlib import Path

_SCOPE_PATH=Path(__file__).resolve().parents[2]/"config"/"source_coverage_scope.json"
def load_scope(path: Path=_SCOPE_PATH) -> dict:
    data=json.loads(path.read_text(encoding="utf-8"))
    members=data.get("arab_league_members",[])
    codes=[x.get("iso2") for x in members]
    if len(members)!=22 or len(set(codes))!=22 or any(not isinstance(c,str) or len(c)!=2 for c in codes):
        raise ValueError("Arab League scope must contain 22 unique ISO-2 entries")
    if set(data.get("approved_regions",[]))!={"all_arab_league_members","east_asia","south_asia","all_europe"}:
        raise ValueError("Unexpected geographic scope expansion or contraction")
    return data

def is_excluded_data_family(value: str) -> bool:
    return value in set(load_scope()["excluded_data_families"])
