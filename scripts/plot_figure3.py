"""Figure 3 (Angle 3): for the sim arm, the best-so-far simulated score per generation and that same design's
hidden real score (averaged over search seeds). A widening gap is error (iii). The real arm's best-so-far
real score (and the random arm's) are drawn for reference. Also writes figures/angle3_by_generation.csv.

  uv run python scripts/plot_figure3.py --runs angle3_sim_s1 angle3_sim_s2 angle3_real_s1 angle3_real_s2 \\
      angle3_random_s1 angle3_random_s2
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import ROOT, RUNS_DIR  # noqa: E402


def best_so_far(run_dir: Path) -> pd.DataFrame:
    manifest = json.loads((run_dir / "manifest.json").read_text())
    gens = sorted(int(p.stem.removeprefix("archive_gen")) for p in run_dir.glob("archive_gen*.json"))
    archive = json.loads((run_dir / f"archive_gen{gens[-1]}.json").read_text())
    hidden = {}
    hidden_path = RUNS_DIR / f"{run_dir.name}_hidden" / "episodes.jsonl"
    if hidden_path.exists():  # analysis code may read the hidden file; the search code never does
        eps = pd.DataFrame([json.loads(x) for x in hidden_path.read_text().splitlines() if x.strip()])
        hidden = eps.groupby("design_id")["won"].mean().to_dict()
    rows = []
    for g in gens:
        upto = [e for e in archive if e["generation"] <= g]
        best = max(upto, key=lambda e: (e["score"], -e["generation"]))
        rows.append({"run": run_dir.name, "arm": manifest["arm"], "search_seed": manifest["search_seed"],
                     "generation": g, "best_design": best["design"]["id"], "best_score": best["score"],
                     "best_hidden_real": hidden.get(best["design"]["id"])})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "figures" / "figure3")
    args = ap.parse_args()

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = pd.concat([best_so_far(RUNS_DIR / r) for r in args.runs], ignore_index=True)
    df["best_hidden_real"] = pd.to_numeric(df["best_hidden_real"], errors="coerce")  # None for non-sim arms
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out.parent / "angle3_by_generation.csv", index=False)
    mean = df.groupby(["arm", "generation"], as_index=False)[["best_score", "best_hidden_real"]].mean()

    fig, ax = plt.subplots(figsize=(5.8, 4.2))
    sim = mean[mean["arm"] == "sim"]
    if not sim.empty:
        ax.plot(sim["generation"], sim["best_score"], marker="o", color="#d9480f", label="sim arm: best sim score")
        ax.plot(sim["generation"], sim["best_hidden_real"], marker="o", ls="--", color="#d9480f",
                label="sim arm: same design, hidden real score")
        ax.fill_between(sim["generation"], sim["best_hidden_real"], sim["best_score"], color="#d9480f", alpha=0.1)
    for arm, color in (("real", "#2b8a3e"), ("random", "0.5")):
        a = mean[mean["arm"] == arm]
        if not a.empty:
            ax.plot(a["generation"], a["best_score"], marker="s", color=color, label=f"{arm} arm: best real score")
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("generation (0 = initial archive)")
    ax.set_ylabel("success rate (search seeds)")
    ax.set_title("Figure 3: sim-arm optimism over generations")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(args.out.with_suffix(f".{ext}"), dpi=200)
    print(mean.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print(f"saved {args.out}.png / .pdf")


if __name__ == "__main__":
    main()
