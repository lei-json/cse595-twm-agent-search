"""Angle 1 metrics (RQ1): Kendall's tau_b, selection regret, paired outcome disagreement and the mean
sim-real gap, each with a paired-bootstrap 95% CI over seeds. Writes runs/<run_id>/angle1_metrics.json
and angle1_per_design.csv.

  uv run python scripts/analyze_angle1.py --run-id angle1_search
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import RUNS_DIR  # noqa: E402
from stats.metrics import (Paired, disagreement_metric, mean_gap_metric, paired_bootstrap,  # noqa: E402
                           regret_metric, tau_metric)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--B", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    run_dir = RUNS_DIR / args.run_id
    outcomes = pd.read_csv(run_dir / "outcomes.csv")
    p = Paired.from_outcomes(outcomes)
    metrics = {
        "n_designs": len(p.designs),
        "n_seeds": len(p.seeds),
        "kendall_tau_b": paired_bootstrap(p, tau_metric, args.B, args.seed),
        "selection_regret": paired_bootstrap(p, regret_metric, args.B, args.seed),
        "paired_disagreement": paired_bootstrap(p, disagreement_metric, args.B, args.seed),
        "mean_sim_minus_real": paired_bootstrap(p, mean_gap_metric, args.B, args.seed),
        "bootstrap": {"B": args.B, "seed": args.seed, "resampled_unit": "seed"},
    }
    s_real, s_sim = p.scores("real"), p.scores("sim")
    per_design = pd.DataFrame({
        "design_id": p.designs, "S_real": s_real, "S_sim": s_sim, "gap": s_sim - s_real,
        "disagreement": [disagreement_metric(p, d) for d in p.designs],
    }).sort_values(["S_real", "design_id"], ascending=[False, True])  # deterministic order for ties
    metrics["real_best"] = per_design.iloc[0]["design_id"]
    metrics["sim_best"] = per_design.sort_values(["S_sim", "design_id"], ascending=[False, True]).iloc[0]["design_id"]

    (run_dir / "angle1_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    per_design.to_csv(run_dir / "angle1_per_design.csv", index=False)
    print(per_design.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    for k in ("kendall_tau_b", "selection_regret", "paired_disagreement", "mean_sim_minus_real"):
        m = metrics[k]
        print(f"{k:>22}: {m['point']:+.3f}  95% CI [{m['lo']:+.3f}, {m['hi']:+.3f}]")
    print(f"wrote {run_dir}/angle1_metrics.json")


if __name__ == "__main__":
    main()
