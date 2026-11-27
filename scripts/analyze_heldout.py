"""Held-out tests (Member B, Part 3): each design's real success rate on the test seeds and its paired
difference from the ReAct baseline, with a paired-bootstrap 95% CI.

  uv run python scripts/analyze_heldout.py --run-id heldout --baseline d01
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import RUNS_DIR  # noqa: E402
from stats.metrics import paired_difference, success_rate  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--baseline", default="d01")
    ap.add_argument("--B", type=int, default=1000)
    args = ap.parse_args()

    run_dir = RUNS_DIR / args.run_id
    out = pd.read_csv(run_dir / "outcomes.csv")
    out = out[out["engine"] == "real"]
    if args.baseline not in set(out["design_id"]):
        raise SystemExit(f"baseline {args.baseline} not in {run_dir}")
    rows = []
    for d in sorted(out["design_id"].unique()):
        n = int((out["design_id"] == d).sum())
        row = {"design_id": d, "n": n, "success_rate": success_rate(out, d, "real")}
        if d != args.baseline:
            diff = paired_difference(out, d, args.baseline, B=args.B)
            row.update(diff_vs_baseline=diff["diff"], lo=diff["lo"], hi=diff["hi"], n_paired=diff["n"])
        rows.append(row)
    table = pd.DataFrame(rows)
    table.to_csv(run_dir / "heldout_results.csv", index=False)
    print(table.to_string(index=False, float_format=lambda x: f"{x:+.3f}"))
    print(f"wrote {run_dir}/heldout_results.csv")


if __name__ == "__main__":
    main()
