"""Angle 2 (RQ2): best-of-N selection bias, and Figure 2.

Inputs (all produced by scripts/run_eval.py; no games are played here):
  --search-runs  runs whose SIM episodes on the search split give A (Angle 1's run + the extra designs' run)
  --fresh-run    run with BOTH engines on the fresh split, giving B (sim) and C (real)

  uv run python scripts/analyze_angle2.py --search-runs angle1_search angle2_search_extra --fresh-run angle2_fresh
Outputs runs/<fresh-run>/angle2_results.csv (+ .json with the draw seed) and figures/figure2.png/.pdf.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import ROOT, RUNS_DIR  # noqa: E402
from stats.metrics import Paired  # noqa: E402
from stats.selection import angle2_table  # noqa: E402


def load_outcomes(run_ids: list[str]) -> pd.DataFrame:
    return pd.concat([pd.read_csv(RUNS_DIR / r / "outcomes.csv") for r in run_ids], ignore_index=True)


def plot(table: pd.DataFrame, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    styles = {"A": ("#d9480f", "A: sim, search games (what the optimizer sees)"),
              "B": ("#2a6fdb", "B: sim, fresh games"),
              "C": ("#2b8a3e", "C: real, fresh games")}
    for k, (color, label) in styles.items():
        ax.plot(table["N"], table[k], marker="o", color=color, label=label)
        ax.fill_between(table["N"], table[f"{k}_lo"], table[f"{k}_hi"], color=color, alpha=0.12, lw=0)
    ax.set_xticks(table["N"])
    ax.set_xlabel("N (pool subset size; winner = best A)")
    ax.set_ylabel("winner's mean success rate")
    ax.set_title("Figure 2: best-of-N inflation")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out.with_suffix(f".{ext}"), dpi=200)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--search-runs", nargs="+", required=True)
    ap.add_argument("--fresh-run", required=True)
    ap.add_argument("--Ns", type=int, nargs="+", default=[2, 4, 8, 12])
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--B", type=int, default=200, help="bootstrap replicates")
    ap.add_argument("--seed", type=int, default=0, help="random-subset draw seed (recorded)")
    ap.add_argument("--out-fig", type=Path, default=ROOT / "figures" / "figure2")
    args = ap.parse_args()

    search = load_outcomes(args.search_runs)
    search = search[search["engine"] == "sim"]
    fresh = load_outcomes([args.fresh_run])
    designs = sorted(set(search["design_id"]) & set(fresh["design_id"]))
    dropped = sorted(set(search["design_id"]) ^ set(fresh["design_id"]))
    if dropped:
        print(f"WARNING: designs missing from one input are excluded: {dropped}")
    if max(args.Ns) > len(designs):
        raise SystemExit(f"pool has {len(designs)} designs; largest N is {max(args.Ns)}")

    table = angle2_table(Paired.from_outcomes(search), Paired.from_outcomes(fresh), designs, Ns=args.Ns,
                         draws=args.draws, seed=args.seed, B=args.B)
    run_dir = RUNS_DIR / args.fresh_run
    table.to_csv(run_dir / "angle2_results.csv", index=False)
    (run_dir / "angle2_results.json").write_text(json.dumps({
        "search_runs": args.search_runs, "fresh_run": args.fresh_run, "pool": designs, "draws": args.draws,
        "bootstrap_B": args.B, "draw_seed": args.seed, "results": table.to_dict(orient="records")}, indent=2) + "\n")
    plot(table, args.out_fig)
    cols = ["N", "A", "B", "C", "A_minus_B", "A_minus_B_lo", "A_minus_B_hi", "B_minus_C", "B_minus_C_lo", "B_minus_C_hi"]
    print(table[cols].to_string(index=False, float_format=lambda x: f"{x:+.3f}"))
    print(f"wrote {run_dir}/angle2_results.csv and {args.out_fig}.png")


if __name__ == "__main__":
    main()
