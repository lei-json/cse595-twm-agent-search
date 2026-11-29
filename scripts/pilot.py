"""The pilot (Member C, Part 2), which gates every experiment.

1. backbones: run the ReAct baseline (d01) on the 20 dev seeds in the REAL engine for each candidate
   backbone; report success rate and games/hour; recommend the backbone(s) in the 40-70% band.
2. paired:    run one backbone's d01 on 5 dev seeds in BOTH engines and write a side-by-side log
   (runs/<run>/side_by_side.md) to read with Member D.

  uv run python scripts/pilot.py backbones --models gemma4:12b gpt-oss:20b gemma4:e4b
  uv run python scripts/pilot.py paired --agent-model gemma4:12b
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import RUNS_DIR  # noqa: E402
from scripts.run_eval import main as run_eval  # noqa: E402

BASELINE = "configs/designs/angle1/d01.json"
BAND = (0.40, 0.70)


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()


def passthrough(args) -> list[str]:
    out = []
    for flag in ("agent", "agent_base_url", "twm", "twm_model", "twm_base_url"):
        v = getattr(args, flag, None)
        if v:
            out += [f"--{flag.replace('_', '-')}", v]
    return out + ["--workers", str(args.workers)]


def cmd_backbones(args) -> None:
    rows = []
    for model in args.models:
        run_id = f"{args.run_prefix}{slug(model)}"
        run_eval(["--angle", "pilot", "--designs", BASELINE, "--split", "dev", "--engines", "real",
                  "--limit-seeds", str(args.seeds), "--agent-model", model, "--run-id", run_id, *passthrough(args)])
        eps = pd.read_csv(RUNS_DIR / run_id / "outcomes.csv")
        manifest = json.loads((RUNS_DIR / run_id / "manifest.json").read_text())
        rows.append({"model": model, "n_games": len(eps), "success_rate": eps["won"].mean(),
                     # throughput of this session at --workers (games/h); s_per_game is one game's latency
                     "games_per_hour": manifest.get("session_games_per_hour") or float("nan"),
                     "workers": args.workers,
                     "s_per_game": eps["wall_clock_s"].mean(),
                     "mean_steps": eps["steps_used"].mean(),
                     "agent_calls_per_game": eps["agent_calls"].mean(),
                     "in_band": BAND[0] <= eps["won"].mean() <= BAND[1]})
    table = pd.DataFrame(rows)
    out = RUNS_DIR / f"{args.run_prefix}backbones.csv"
    table.to_csv(out, index=False)
    print(table.to_string(index=False))
    ok = table[table["in_band"]]
    if ok.empty:
        print("No backbone in the 40-70% band: raise the quest length if all are too strong, lower it if too weak.")
    else:
        print(f"In band: {', '.join(ok['model'])}. Pick one, then run `pilot.py paired`.")
    print(f"wrote {out}")


def cmd_paired(args) -> None:
    run_id = args.run_id or f"pilot_paired_{slug(args.agent_model or 'agent')}"
    argv = ["--angle", "pilot", "--designs", BASELINE, "--split", "dev", "--engines", "real,sim",
            "--limit-seeds", str(args.seeds), "--run-id", run_id, *passthrough(args)]
    if args.agent_model:
        argv += ["--agent-model", args.agent_model]
    run_dir = run_eval(argv)

    steps = pd.DataFrame([json.loads(x) for x in (run_dir / "steps.jsonl").read_text().splitlines() if x.strip()])
    eps = pd.DataFrame([json.loads(x) for x in (run_dir / "episodes.jsonl").read_text().splitlines() if x.strip()])
    steps = steps[steps["attempt_id"].isin(set(eps["attempt_id"]))]
    lines = [f"# Pilot side-by-side ({run_id})", "",
             "Free-running games diverge after the first difference; read them for format bugs "
             "(e.g. the TWM failing on simple steps like `open fridge`).", ""]
    for seed in sorted(steps["seed"].unique()):
        lines.append(f"## seed {seed}")
        for engine in ("real", "sim"):
            ep = eps[(eps["seed"] == seed) & (eps["engine"] == engine)].iloc[0]
            lines.append(f"### {engine}: won={ep['won']} end={ep['end_reason']} steps={ep['steps_used']}")
            for _, s in steps[(steps["seed"] == seed) & (steps["engine"] == engine)].sort_values("step").iterrows():
                obs = s["next_observation"].replace("\n", " / ")
                lines.append(f"{s['step']:>2}. `> {s['action']}`  \n    {obs}")
            lines.append("")
    (run_dir / "side_by_side.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {run_dir}/side_by_side.md")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("backbones", "paired"):
        p = sub.add_parser(name)
        p.add_argument("--agent", default=None, help="default: llm")
        p.add_argument("--agent-base-url", default=None)
        p.add_argument("--twm", default=None, help="twm | oracle (paired only)")
        p.add_argument("--twm-model", default=None)
        p.add_argument("--twm-base-url", default=None)
        p.add_argument("--workers", type=int, default=1, help="games at the same time (games_per_hour scales with it)")
    b = sub.choices["backbones"]
    b.add_argument("--models", nargs="+", required=True)
    b.add_argument("--seeds", type=int, default=20)
    b.add_argument("--run-prefix", default="pilot_", help="run ids are <prefix><model>; table is <prefix>backbones.csv")
    pr = sub.choices["paired"]
    pr.add_argument("--agent-model", default=None)
    pr.add_argument("--seeds", type=int, default=5)
    pr.add_argument("--run-id", default=None)
    args = ap.parse_args()
    {"backbones": cmd_backbones, "paired": cmd_paired}[args.cmd](args)


if __name__ == "__main__":
    main()
