"""Frozen configs: seed splits, constants, and the 12 Angle-1 designs."""

import pytest

from agent.designs import FIELDS, DesignError, load_designs, validate_design
from env.common import CONFIGS_DIR, load_constants, load_seeds


def test_seed_splits_disjoint_and_sized():
    splits = load_seeds()
    assert set(splits) == {"dev", "search", "fresh", "test"}
    assert len(splits["dev"]) >= 20 and len(splits["search"]) == 30
    assert len(splits["fresh"]) == 30 and len(splits["test"]) >= 100
    all_seeds = [s for v in splits.values() for s in v]
    assert len(all_seeds) == len(set(all_seeds))


def test_constants():
    c = load_constants()
    assert c["step_budget"] == 20 and c["temperature"] == 0
    assert c["tw_make"] == {"challenge": "tw-simple", "rewards": "balanced", "goal": "brief"}


def test_tw_make_args():
    from pathlib import Path

    from env.games import tw_make_args
    simple = tw_make_args(7, Path("g/7.z8"), {"challenge": "tw-simple", "rewards": "balanced", "goal": "brief"})
    assert simple == ["tw-simple", "--rewards", "balanced", "--goal", "brief", "--seed", "7", "--output", "g/7.z8",
                      "-f", "--silent"]
    custom = tw_make_args(7, Path("g/7.z8"), {"world_size": 5, "nb_objects": 10, "quest_length_min": 3,
                                              "quest_length_max": 5, "theme": "house"})
    assert custom[0] == "custom" and 3 <= int(custom[custom.index("--quest-length") + 1]) <= 5


def test_angle1_designs():
    designs = load_designs(CONFIGS_DIR / "designs" / "angle1")
    assert len(designs) == 12
    by_id = {d["id"]: d for d in designs}
    # plain ReAct baseline and "everything on" must be present
    assert by_id["d01"] == {"id": "d01", "planning": False, "react": True, "reflection": False,
                            "memory": False, "validity_check": False, "strategy": ""}
    assert all(by_id["d03"][f] for f in FIELDS if f != "id")


@pytest.mark.parametrize("bad", [
    {"id": "x"},
    {"id": "x", "planning": 1, "react": True, "reflection": False, "memory": False,
     "validity_check": False, "strategy": ""},
    {"id": "x y", "planning": True, "react": True, "reflection": False, "memory": False,
     "validity_check": False, "strategy": ""},
    {"id": "x", "planning": True, "react": True, "reflection": False, "memory": False,
     "validity_check": False, "strategy": "s" * 301},
    {"id": "x", "planning": True, "react": True, "reflection": False, "memory": False,
     "validity_check": False, "strategy": "", "admissible_commands": True},
])
def test_invalid_designs_rejected(bad):
    with pytest.raises(DesignError):
        validate_design(bad)
