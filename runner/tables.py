"""Derived tables (never hand-entered), computed only from runs/<run_id>/episodes.jsonl.

outcomes.csv       one row per (design, seed, engine): the table handed to Member B
design_summary.csv long format: design_id, split, engine, n_games, n_won, success_rate
design_scores.csv  wide format for Figure 1: design_id, S_real, S_sim, n_real, n_sim
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

OUTCOME_COLUMNS = ["design_id", "seed", "engine", "split", "won", "steps_used", "end_reason",
                   "wall_clock_s", "env_time_s", "agent_calls", "agent_tokens_in", "agent_tokens_out",
                   "twm_calls", "twm_tokens_in", "twm_tokens_out", "n_rejected_actions", "n_repeated_actions"]


def load_episodes(run_dir: str | Path) -> pd.DataFrame:
    path = Path(run_dir) / "episodes.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    df = pd.DataFrame(rows, columns=None if rows else OUTCOME_COLUMNS)
    if df.empty:
        return df
    dup = df.duplicated(["design_id", "seed", "engine"], keep=False)
    if dup.any():
        raise ValueError(f"duplicate (design, seed, engine) episodes in {path}:\n{df[dup]}")
    return df


def build_tables(run_dir: str | Path) -> dict[str, pd.DataFrame]:
    run_dir = Path(run_dir)
    ep = load_episodes(run_dir)
    if ep.empty:
        raise ValueError(f"no episodes in {run_dir}")
    outcomes = ep[[c for c in OUTCOME_COLUMNS if c in ep.columns]].sort_values(["design_id", "engine", "seed"])
    outcomes = outcomes.assign(won=outcomes["won"].astype(int))

    summary = (outcomes.groupby(["design_id", "split", "engine"], as_index=False)
               .agg(n_games=("won", "size"), n_won=("won", "sum")))
    summary["success_rate"] = summary["n_won"] / summary["n_games"]

    wide = summary.pivot_table(index="design_id", columns="engine", values=["success_rate", "n_games"])
    scores = pd.DataFrame(index=wide.index)
    for eng in ("real", "sim"):
        scores[f"S_{eng}"] = wide["success_rate"][eng] if ("success_rate", eng) in wide.columns else float("nan")
        scores[f"n_{eng}"] = wide["n_games"][eng] if ("n_games", eng) in wide.columns else 0
    scores = scores.reset_index()

    outcomes.to_csv(run_dir / "outcomes.csv", index=False)
    summary.to_csv(run_dir / "design_summary.csv", index=False)
    scores.to_csv(run_dir / "design_scores.csv", index=False)
    return {"outcomes": outcomes, "summary": summary, "scores": scores}


def unpaired_seeds(outcomes: pd.DataFrame) -> pd.DataFrame:
    """(design, seed) pairs that were played in only one engine (Angle 1 needs both)."""
    engines = outcomes.groupby(["design_id", "seed"])["engine"].nunique()
    n_engines = outcomes["engine"].nunique()
    return engines[engines < n_engines].reset_index()
