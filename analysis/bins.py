"""Rule-based labelling of wrong TWM steps into the proposal's four bins (Angle 4). The rules are
deliberately simple; hand-check a random sample of 30-50 labelled steps (see run_angle4.py replay).

  wrong_success_label     the won flag differs
  object_inventory_error  the TWM text mentions a game entity (object/room/container) the real text doesn't, or vice versa
  invalid_action_handling the real engine rejects the command but the TWM accepts it
  long_horizon_drift      the episode's FIRST error appears late (step >= drift_step) after only correct steps
  other_text_mismatch     the text differs in some other way
"""

from __future__ import annotations

from pathlib import Path

from env.common import is_rejected

BINS = ("wrong_success_label", "object_inventory_error", "invalid_action_handling", "long_horizon_drift",
        "other_text_mismatch")
DEFAULT_DRIFT_STEP = 8


def entity_names(z8_path: Path) -> set[str]:
    """Lower-cased names of every entity (objects, containers, doors, rooms) in the game."""
    import textworld

    from env.common import TEXTWORLD_LOCK

    with TEXTWORLD_LOCK:
        game = textworld.Game.load(str(Path(z8_path).with_suffix(".json")))
    names = {(info.name or "").strip().lower() for info in game.infos.values()}
    return {n for n in names if len(n) > 2}


def mentioned(text: str, entities: set[str]) -> set[str]:
    t = (text or "").lower()
    return {e for e in entities if e in t}


def label_step(rec: dict, entities: set[str], drift_step: int = DEFAULT_DRIFT_STEP) -> list[str]:
    """Bins for one teacher-forced step record (empty list if the step is correct)."""
    if rec["correct"]:
        return []
    bins = []
    if rec["twm_won"] != rec["real_won"]:
        bins.append("wrong_success_label")
    if not rec["obs_match"]:
        if is_rejected(rec["real_obs"]) and not is_rejected(rec["twm_obs"]):
            bins.append("invalid_action_handling")
        if mentioned(rec["real_obs"], entities) != mentioned(rec["twm_obs"], entities):
            bins.append("object_inventory_error")
    if rec["first_error_step"] == rec["step"] and rec["step"] >= drift_step:
        bins.append("long_horizon_drift")
    if not bins:
        bins.append("other_text_mismatch")
    return bins
