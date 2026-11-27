"""The frozen design-config schema (Step 0, item 5).

One JSON file per design, e.g.
  {"id": "d07", "planning": true, "react": true, "reflection": false,
   "memory": true, "validity_check": true, "strategy": "Open containers before leaving a room."}
"""

from __future__ import annotations

import json
import re
from pathlib import Path

BOOL_FIELDS = ("planning", "react", "reflection", "memory", "validity_check")
FIELDS = ("id", *BOOL_FIELDS, "strategy")
MAX_STRATEGY_CHARS = 300
_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


class DesignError(ValueError):
    pass


def validate_design(d: dict) -> dict:
    if not isinstance(d, dict):
        raise DesignError(f"design must be a JSON object, got {type(d).__name__}")
    keys = set(d)
    if keys != set(FIELDS):
        missing, extra = set(FIELDS) - keys, keys - set(FIELDS)
        raise DesignError(f"bad keys: missing={sorted(missing)} extra={sorted(extra)}")
    if not isinstance(d["id"], str) or not _ID_RE.match(d["id"]):
        raise DesignError(f"id must match {_ID_RE.pattern}: {d['id']!r}")
    for f in BOOL_FIELDS:
        if not isinstance(d[f], bool):
            raise DesignError(f"{d['id']}: {f} must be true/false, got {d[f]!r}")
    if not isinstance(d["strategy"], str) or len(d["strategy"]) > MAX_STRATEGY_CHARS:
        raise DesignError(f"{d['id']}: strategy must be a string of <= {MAX_STRATEGY_CHARS} chars")
    return d


def module_key(d: dict) -> tuple:
    """Everything except the id: two designs with the same key are duplicates."""
    return tuple(d[f] for f in FIELDS if f != "id")


def load_design(path: str | Path, require_name_match: bool = True) -> dict:
    """require_name_match=False allows files like runs/<id>/final_design.json."""
    path = Path(path)
    d = validate_design(json.loads(path.read_text()))
    if require_name_match and path.stem != d["id"]:
        raise DesignError(f"{path.name}: file name must equal id ({d['id']})")
    return d


def load_designs(directory: str | Path) -> list[dict]:
    designs = [load_design(p) for p in sorted(Path(directory).glob("*.json"))]
    if not designs:
        raise DesignError(f"no design files in {directory}")
    ids = [d["id"] for d in designs]
    if len(set(ids)) != len(ids):
        raise DesignError(f"duplicate ids in {directory}")
    if len({module_key(d) for d in designs}) != len(designs):
        raise DesignError(f"two designs in {directory} are identical apart from their id")
    return designs
