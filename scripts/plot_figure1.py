"""Figure 1 (Angle 1): S_sim (y) against S_real (x), one dot per design, with the y = x line.

Dots above the line mean the simulator is optimistic. Error bars are Wilson 95% intervals
per axis (per-design binomial uncertainty; B's paired bootstrap is reported separately).

    uv run python scripts/plot_figure1.py --run-id angle1_search
    uv run python scripts/plot_figure1.py --scores path/to/design_scores.csv --out figures/figure1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import ROOT, RUNS_DIR  # noqa: E402


def wilson(p: np.ndarray, n: np.ndarray, z: float = 1.96) -> tuple[np.ndarray, np.ndarray]:
    """Return (lower, upper) Wilson score bounds."""
    p, n = np.asarray(p, float), np.asarray(n, float)
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--run-id")
    src.add_argument("--scores", type=Path, help="a design_scores.csv (design_id, S_real, S_sim, n_real, n_sim)")
    ap.add_argument("--out", type=Path, default=ROOT / "figures" / "figure1", help="path without extension")
    args = ap.parse_args()

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = args.scores or RUNS_DIR / args.run_id / "design_scores.csv"
    df = pd.read_csv(path)
    df = df.dropna(subset=["S_real", "S_sim"])
    if df.empty:
        raise SystemExit(f"{path} has no design with both S_real and S_sim; run both engines first.")

    x, y = df["S_real"].to_numpy(), df["S_sim"].to_numpy()
    xl, xu = wilson(x, df["n_real"].to_numpy())
    yl, yu = wilson(y, df["n_sim"].to_numpy())

    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.plot([0, 1], [0, 1], ls="--", lw=1, color="0.5", label="y = x (calibrated)", zorder=1)
    ax.errorbar(x, y, xerr=[x - xl, xu - x], yerr=[y - yl, yu - y], fmt="none", ecolor="0.75", lw=0.8, zorder=2)
    ax.scatter(x, y, s=36, color="#2a6fdb", edgecolor="white", linewidth=0.6, zorder=3)
    for _, r in df.iterrows():
        ax.annotate(r["design_id"], (r["S_real"], r["S_sim"]), xytext=(4, 3), textcoords="offset points", fontsize=8)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_aspect("equal")
    ax.set_xlabel("S_real (success rate, real TextWorld)")
    ax.set_ylabel("S_sim (success rate, TWM)")
    ax.set_title("Figure 1: simulated vs. real success per design")
    ax.text(0.04, 0.95, "above the line: simulator optimistic", transform=ax.transAxes, fontsize=8,
            color="0.4", va="top")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    fig.tight_layout()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(args.out.with_suffix(f".{ext}"), dpi=200)
    print(f"saved {args.out}.png / .pdf ({len(df)} designs)")


if __name__ == "__main__":
    main()
