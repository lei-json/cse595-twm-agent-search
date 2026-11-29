"""The proposal's cost comparison: what one game costs in the simulator vs the real engine (LLM calls, tokens,
wall-clock), per run and engine, plus the agent's module calls. Reads only runs/<run>/episodes.jsonl,
steps.jsonl and manifest.json. Episodes copied from another run (`copied_from`, Angle 3's initial archive) are
skipped, and so are derived runs (manifest `derived_from`, e.g. runs/angle1_llama, which pairs another run's
episodes), so nothing is counted twice. Simulated games are reported per simulator model.

  uv run python scripts/cost_summary.py                      # every run in runs/ except zz_* smoke runs
  uv run python scripts/cost_summary.py --runs angle1_search angle2_fresh

Writes runs/cost_summary.csv (one row per run x engine) and runs/cost_by_engine.csv (all runs pooled, with the
sim/real ratio, one row per simulator model). Per-game wall-clock includes queueing at the shared servers (games run in parallel), so it
measures latency under load; throughput is the manifests' session_games_per_hour.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import RUNS_DIR  # noqa: E402

PER_GAME = ["steps_used", "wall_clock_s", "env_time_s", "agent_time_s", "agent_calls", "agent_tokens_in",
            "agent_tokens_out", "twm_calls", "twm_tokens_in", "twm_tokens_out"]
MODULES = ["plan", "reflect", "memory", "validity"]


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def run_costs(run_dir: Path) -> pd.DataFrame:
    eps = pd.DataFrame(_jsonl(run_dir / "episodes.jsonl"))
    if eps.empty:
        return eps
    if "copied_from" in eps:
        eps = eps[eps["copied_from"].isna()]
    if eps.empty:
        return eps
    for c in PER_GAME:
        if c not in eps:
            eps[c] = float("nan")
    keep = set(eps["attempt_id"])
    mod = {m: {} for m in MODULES}
    for s in _jsonl(run_dir / "steps.jsonl"):
        if s.get("attempt_id") in keep:
            for m in MODULES:
                mod[m][s["attempt_id"]] = mod[m].get(s["attempt_id"], 0) + (s.get("module_calls") or {}).get(m, 0)
    for m in MODULES:
        eps[f"calls_{m}"] = eps["attempt_id"].map(mod[m]).fillna(0)
    manifest = json.loads((run_dir / "manifest.json").read_text()) if (run_dir / "manifest.json").exists() else {}
    eps["run"] = run_dir.name
    eps["simulator"] = manifest.get("twm_model", "") if "sim" in set(eps["engine"]) else ""
    eps.loc[eps["engine"] != "sim", "simulator"] = ""
    eps["games_per_hour_session"] = manifest.get("session_games_per_hour")
    eps["workers"] = manifest.get("workers")
    return eps


def summarize(eps: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    cols = PER_GAME + [f"calls_{m}" for m in MODULES]
    g = eps.groupby(by)
    out = g[cols].mean().add_prefix("mean_")
    out.insert(0, "n_games", g.size())
    out.insert(1, "success_rate", g["won"].mean())
    out["total_wall_clock_h"] = g["wall_clock_s"].sum() / 3600
    out["total_tokens"] = g[["agent_tokens_in", "agent_tokens_out", "twm_tokens_in", "twm_tokens_out"]].sum().sum(axis=1)
    return out.reset_index()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="*", default=None, help="run ids (default: every non-zz run with episodes)")
    ap.add_argument("--out-dir", type=Path, default=RUNS_DIR)
    args = ap.parse_args()

    def derived(d: Path) -> bool:
        m = d / "manifest.json"
        return m.exists() and "derived_from" in json.loads(m.read_text())

    run_dirs = ([RUNS_DIR / r for r in args.runs] if args.runs else
                sorted(d for d in RUNS_DIR.iterdir() if d.is_dir() and not d.name.startswith("zz_")
                       and (d / "episodes.jsonl").exists() and not derived(d)))
    eps = pd.concat([run_costs(d) for d in run_dirs], ignore_index=True)
    if eps.empty:
        sys.exit("no episodes found")
    per_run = summarize(eps, ["run", "engine", "simulator"])
    thr = eps.groupby(["run", "engine", "simulator"])[["games_per_hour_session", "workers"]].first().reset_index()
    per_run = per_run.merge(thr, on=["run", "engine", "simulator"])
    by_engine = summarize(eps, ["engine", "simulator"])
    real = by_engine[by_engine["engine"] == "real"]
    ratios = []
    if len(real) == 1:
        r = real.iloc[0]
        for _, s in by_engine[by_engine["engine"] == "sim"].iterrows():
            ratios.append({"engine": "sim/real", "simulator": s["simulator"]}
                          | {c: (s[c] / r[c] if r[c] else float("nan"))
                             for c in by_engine.columns if c not in ("engine", "simulator")})
    by_engine = pd.concat([by_engine, pd.DataFrame(ratios)], ignore_index=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    per_run.to_csv(args.out_dir / "cost_summary.csv", index=False)
    by_engine.to_csv(args.out_dir / "cost_by_engine.csv", index=False)
    show = ["engine", "simulator", "n_games", "success_rate", "mean_steps_used", "mean_wall_clock_s", "mean_env_time_s",
            "mean_agent_calls", "mean_agent_tokens_in", "mean_twm_calls", "mean_twm_tokens_in", "mean_twm_tokens_out"]
    print(by_engine[show].to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    print(f"wrote {args.out_dir / 'cost_summary.csv'} ({len(per_run)} rows) and {args.out_dir / 'cost_by_engine.csv'}")


if __name__ == "__main__":
    main()
