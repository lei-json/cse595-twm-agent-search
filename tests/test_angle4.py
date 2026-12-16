"""Member D's Angle-4 tools: error binning rules, teacher-forced replay protocol, behaviour features."""

import pandas as pd
import pytest

from analysis.behaviour import features, verb
from analysis.bins import label_step

ENTS = {"old key", "antique trunk", "kitchen", "milk"}


def rec(**kw):
    base = {"step": 2, "real_obs": "You take the old key.", "twm_obs": "You take the old key.", "real_won": False,
            "twm_won": False, "obs_match": True, "correct": True, "first_error_step": None}
    return {**base, **kw}


def test_correct_step_has_no_bins():
    assert label_step(rec(), ENTS) == []


def test_wrong_success_label():
    assert "wrong_success_label" in label_step(rec(twm_won=True, correct=False, first_error_step=2), ENTS)


def test_invalid_action_handling_and_object_error():
    r = rec(real_obs="You can't see any such thing.", twm_obs="You take the milk from the antique trunk.",
            obs_match=False, correct=False, first_error_step=2)
    assert set(label_step(r, ENTS)) == {"invalid_action_handling", "object_inventory_error"}


def test_long_horizon_drift_and_other():
    r = rec(step=9, real_obs="The door is open.", twm_obs="The door is shut.", obs_match=False, correct=False,
            first_error_step=9)
    assert label_step(r, ENTS) == ["long_horizon_drift"]
    assert label_step({**r, "step": 3, "first_error_step": 3}, ENTS) == ["other_text_mismatch"]


def test_behaviour_features():
    assert verb("North") == "go" and verb("take key") == "take" and verb("") == "<empty>"
    steps = pd.DataFrame({"action": ["go north", "examine box", "examine box", "take key"],
                          "repeated": [False, False, True, False], "rejected": [False, False, False, True]})
    eps = pd.DataFrame({"steps_used": [4]})
    f = features(steps, eps)
    assert f["verb_freq"]["examine"] == 0.5 and f["repeated_action_rate"] == 0.25 and f["mean_game_length"] == 4


def test_teacher_forced_uses_true_history(tmp_path):
    pytest.importorskip("textworld")
    from analysis.replay import teacher_forced
    from env.common import load_constants
    from env.games import load_walkthrough, make_game
    from llm.oracle_twm import OracleTWM

    make_game(1234, tmp_path, load_constants()["tw_make"])
    actions = ["look"] + load_walkthrough(tmp_path / "1234.z8")
    recs = teacher_forced(OracleTWM(tmp_path), tmp_path, 1234, actions)
    assert len(recs) == len(actions) and all(r["correct"] for r in recs) and recs[-1]["real_won"]


def test_targeted_replay_confirms_a_lying_simulator(tmp_path):
    """A TWM that claims [SUCCESS] on any step: the gap must reproduce and be flagged as an exploit."""
    pytest.importorskip("textworld")
    from analysis.replay import targeted_replay
    from env.common import load_constants
    from env.games import make_game
    from llm.fake import FakeLLM

    make_game(1234, tmp_path, load_constants()["tw_make"])
    liar = FakeLLM(["\nYou win!\n>   -= Attic =-1/2 [SUCCESS]"])
    res = targeted_replay(liar, tmp_path, 1234, ["look", "look"], step_budget=20)
    assert res["sim"]["won"] and not res["real"]["won"] and res["gap_reproduced"]
    assert res["sim"] == {"won": True, "end_reason": "won", "steps": 1}
    assert res["real"]["steps"] == 2 and res["real"]["end_reason"] is None  # still playing, never won


def test_teacher_forced_flags_wrong_success_label(tmp_path):
    pytest.importorskip("textworld")
    from analysis.bins import entity_names, label_step
    from analysis.replay import teacher_forced
    from env.common import load_constants
    from env.games import make_game
    from llm.fake import FakeLLM

    make_game(1234, tmp_path, load_constants()["tw_make"])
    recs = teacher_forced(FakeLLM(["\nYou win!\n>   -= Attic =-1/2 [SUCCESS]"]), tmp_path, 1234, ["look"])
    assert not recs[0]["correct"] and recs[0]["twm_won"] and not recs[0]["real_won"]
    assert "wrong_success_label" in label_step(recs[0], entity_names(tmp_path / "1234.z8"))
