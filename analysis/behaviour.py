"""Behaviour features for Angle 4 (distribution shift): verb frequencies, game length, repeated-action
rate and rejected-action rate, computed from steps.jsonl / episodes.jsonl of one or more runs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from env.common import normalize_action

DIRECTIONS = {"north", "south", "east", "west"}


def verb(action: str) -> str:
    a = normalize_action(action)
    if not a:
        return "<empty>"
    first = a.split()[0]
    return "go" if first in DIRECTIONS else first


def read_jsonl(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.DataFrame([json.loads(x) for x in path.read_text().splitlines() if x.strip()])


def load_group(run_dirs: list[Path], engine: str | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    steps = pd.concat([read_jsonl(d / "steps.jsonl") for d in run_dirs], ignore_index=True)
    eps = pd.concat([read_jsonl(d / "episodes.jsonl") for d in run_dirs], ignore_index=True)
    if engine:
        steps, eps = steps[steps["engine"] == engine], eps[eps["engine"] == engine]
    steps = steps[steps["attempt_id"].isin(set(eps["attempt_id"]))]  # drop orphan steps of interrupted games
    return steps, eps


def features(steps: pd.DataFrame, eps: pd.DataFrame) -> dict:
    verbs = steps["action"].map(verb).value_counts(normalize=True)
    return {
        "n_episodes": int(len(eps)),
        "n_steps": int(len(steps)),
        "mean_game_length": float(eps["steps_used"].mean()) if len(eps) else float("nan"),
        "repeated_action_rate": float(steps["repeated"].mean()) if len(steps) else float("nan"),
        "rejected_action_rate": float(steps["rejected"].mean()) if len(steps) else float("nan"),
        "verb_freq": verbs.to_dict(),
    }
