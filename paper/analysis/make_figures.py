"""Figures for the final report, drawn from the committed logs in runs/ (and report_extras.json).

    uv run python paper/analysis/report_extras.py   # first
    uv run python paper/analysis/make_figures.py    # writes paper/figures/*.pdf

Colours: real engine = blue (circles), simulator = orange (squares), third series = aqua (triangles);
validated with the dataviz palette checker (all-pairs CVD dE >= 12.6). Shapes carry identity too.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
INK, INK2 = "#191919", "#666666"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "axes.axisbelow": True,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})


def load_jsonl(p: Path) -> list[dict]:
    with open(p) as f:
        return [json.loads(x) for x in f]


def angle1_dumbbells() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.35), sharey=True)
    qwen = pd.read_csv(RUNS / "angle1_search" / "angle1_per_design.csv").set_index("design_id")
    order = qwen.sort_values(["S_sim", "S_real"], ascending=[False, False]).index.tolist()
    for ax, run, name in [(axes[0], "angle1_search", "Qwen2.5-7B simulator"),
                          (axes[1], "angle1_llama", "Llama-3.1-8B simulator")]:
        df = pd.read_csv(RUNS / run / "angle1_per_design.csv").set_index("design_id").loc[order]
        x = np.arange(len(order))
        for i, d in enumerate(order):
            ax.plot([i, i], [df.S_real[d], df.S_sim[d]], color="#c8c8c8", lw=1.2, zorder=1)
        ax.scatter(x, df.S_sim, marker="s", s=22, color=ORANGE, edgecolor="white", lw=0.6, zorder=3,
                   label="simulated")
        ax.scatter(x, df.S_real, marker="o", s=24, color=BLUE, edgecolor="white", lw=0.6, zorder=3,
                   label="real engine")
        m = json.load(open(RUNS / run / "angle1_metrics.json"))
        t = m["kendall_tau_b"]["point"]
        g = m["mean_sim_minus_real"]["point"]
        ax.set_title(f"{name}:  $\\tau_b$ = {t:+.2f},  mean gap = {g:+.2f}", fontsize=8, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(order, rotation=0, fontsize=6.5)
        ax.set_ylim(-0.04, 1.0)
        ax.set_xlim(-0.6, len(order) - 0.4)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("success rate (15 games)")
    axes[0].legend(loc="upper right", frameon=False, handletextpad=0.3, borderaxespad=0.1)
    fig.tight_layout(w_pad=1.0)
    fig.savefig(OUT / "fig_angle1.pdf")
    plt.close(fig)


def angle2_best_of_n() -> None:
    df = pd.read_csv(RUNS / "angle2_fresh" / "angle2_results.csv")
    fig, ax = plt.subplots(figsize=(3.1, 2.6))
    Ns = df.N.to_numpy()
    xs = np.log2(Ns)
    spec = [("A", "A: simulated, search games", ORANGE, "s", -0.06),
            ("B", "B: simulated, fresh games", AQUA, "^", 0.0),
            ("C", "C: real engine, fresh games", BLUE, "o", 0.06)]
    for col, lab, c, mk, dx in spec:
        y = df[col].to_numpy()
        lo, hi = df[f"{col}_lo"].to_numpy(), df[f"{col}_hi"].to_numpy()
        ax.errorbar(xs + dx, y, yerr=[y - lo, hi - y], color=c, marker=mk, ms=5, lw=1.6, capsize=2,
                    elinewidth=0.8, mec="white", mew=0.5, label=lab)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"N = {n}" for n in Ns])
    ax.set_ylim(-0.02, 1.0)
    ax.set_xlim(xs[0] - 0.3, xs[-1] + 0.3)
    ax.set_ylabel("success rate of the selected design")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", frameon=False, ncol=1, bbox_to_anchor=(0.5, -0.13), handletextpad=0.4,
              labelspacing=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "fig_angle2.pdf")
    plt.close(fig)


def angle3_search() -> None:
    sim = pd.DataFrame(load_jsonl(RUNS / "angle3_sim_s1" / "episodes.jsonl")).groupby("design_id").won.mean()
    hid = pd.DataFrame(load_jsonl(RUNS / "angle3_sim_s1_hidden" / "episodes.jsonl")).groupby("design_id").won.mean()
    gen = lambda d: 0 if d.startswith("d") else int(d.split("-g")[1].split("-")[0])  # noqa: E731
    by = pd.read_csv(ROOT / "figures" / "angle3_by_generation.csv")
    fig, ax = plt.subplots(figsize=(3.1, 2.9))
    rng = np.random.default_rng(0)
    first = True
    for d in sim.index:
        g = gen(d) + rng.uniform(-0.13, 0.13)
        ax.plot([g, g], [hid[d], sim[d]], color="#d6d6d6", lw=0.8, zorder=1)
        ax.scatter(g, sim[d], marker="s", s=14, color=ORANGE, alpha=0.55, lw=0, zorder=2,
                   label="sim arm: each design, simulated" if first else None)
        ax.scatter(g, hid[d], marker="o", s=14, color=BLUE, alpha=0.55, lw=0, zorder=2,
                   label="sim arm: each design, hidden real" if first else None)
        first = False
    s = by[by.arm == "sim"].sort_values("generation")
    ax.plot(s.generation, s.best_score, color=ORANGE, lw=1.8, marker="s", ms=5, mec="white", mew=0.5, zorder=4,
            label="sim arm: selected design, simulated")
    ax.plot(s.generation, s.best_hidden_real, color=BLUE, lw=1.8, marker="o", ms=5, mec="white", mew=0.5,
            ls="--", zorder=4, label="sim arm: selected design, hidden real")
    r = by[by.arm == "real"].sort_values("generation")
    ax.plot(r.generation, r.best_score, color=GREY, lw=1.4, marker="D", ms=3.5, zorder=3,
            label="real and random arms: best real")
    ax.set_xticks([0, 1, 2, 3])
    ax.set_xticklabels(["0 (initial)", "1", "2", "3"])
    ax.set_xlabel("generation")
    ax.set_ylabel("success rate (15 search games)")
    ax.set_ylim(-0.03, 0.9)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", frameon=False, fontsize=6, ncol=2, handletextpad=0.3, columnspacing=0.8,
              labelspacing=0.25, bbox_to_anchor=(0.45, -0.2))
    fig.tight_layout()
    fig.savefig(OUT / "fig_angle3.pdf")
    plt.close(fig)


def angle4_subgoals() -> None:
    ex = json.load(open(ROOT / "paper" / "analysis" / "report_extras.json"))["subgoal_reach"]
    keys = ["took_key", "unlocked_door", "reached_kitchen", "put_food_on_stove_or_bbq", "won"]
    labels = ["took\nthe key", "unlocked\nthe door", "reached\nthe kitchen", "put food on\nstove/BBQ", "won"]
    fig, ax = plt.subplots(figsize=(3.1, 1.95))
    x = np.arange(len(keys))
    w = 0.38
    for off, eng, c, lab in [(-w / 2 - 0.01, "real", BLUE, "real engine"), (w / 2 + 0.01, "sim", ORANGE, "simulator")]:
        v = np.array([ex[eng][k] for k in keys])
        bars = ax.bar(x + off, v, width=w, color=c, label=lab, edgecolor="white", lw=0.5)
        for b, val in zip(bars, v):
            ax.text(b.get_x() + b.get_width() / 2, val + 0.02, f"{100 * val:.0f}", ha="center", va="bottom",
                    fontsize=6, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=6.5)
    ax.set_ylim(0, 1.22)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0", "25", "50", "75", "100"])
    ax.set_ylabel("% of 360 games")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right", frameon=False, ncol=2, borderaxespad=0.0, bbox_to_anchor=(1.0, 1.08))
    fig.tight_layout()
    fig.savefig(OUT / "fig_angle4_subgoals.pdf")
    plt.close(fig)


if __name__ == "__main__":
    angle1_dumbbells()
    angle2_best_of_n()
    angle3_search()
    angle4_subgoals()
    print("wrote", sorted(p.name for p in OUT.glob("*.pdf")))
