"""Figures for the report (vector PDF) and the poster/slides (large-type PNG).

    uv run python deliverables/analysis/make_figures.py

Reads deliverables/analysis/results.json (from extra_analysis.py) plus runs/ for per-game data.
Colour follows meaning everywhere: REAL engine = blue, SIMULATOR (Qwen TWM) = orange, third series = aqua.
Every series also has its own marker/texture and a direct label, so nothing relies on colour alone.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats as sps  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)
R = json.load(open(HERE / "results.json"))

REAL, SIM, THIRD = "#257de0", "#f47230", "#00b894"
GRAY, INK, INK2, GRID = "#9c9c9c", "#191919", "#666666", "#e6e6e6"


def style(mode: str) -> dict:
    """mode 'paper' -> small type for an ACL column; 'big' -> slides/poster."""
    base = {"paper": 8, "big": 17, "poster": 22}[mode]
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": base, "axes.titlesize": base + (0.5 if mode == "paper" else 2), "axes.labelsize": base,
        "xtick.labelsize": base - 1, "ytick.labelsize": base - 1, "legend.fontsize": base - 1,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42,
        "lines.linewidth": 1.6 if mode == "paper" else 3, "savefig.dpi": 200,
    })
    return {"ms": 4.5 if mode == "paper" else 11, "lw": 1.6 if mode == "paper" else 3,
            "ann": base - 1, "mode": mode}


POSTER_SIZE = {"fig_ranking": (8.2, 7.2), "fig_confusion": (9.6, 7.9), "fig_bestofn": (10.9, 7.0),
               "fig_funnel": (10.9, 6.6), "fig_headline": (10.9, 5.8), "fig_validation": (10.9, 6)}


def sz(paper, big, mode):
    if mode == "poster":
        import inspect
        return POSTER_SIZE.get(inspect.stack()[1].function, tuple(v * 1.3 for v in big))
    return paper if mode == "paper" else big


def save(fig, name: str, mode: str):
    if mode == "paper":
        fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    elif mode == "poster":
        fig.savefig(FIG / f"{name}_poster.pdf", bbox_inches="tight", pad_inches=0.05)
    else:
        fig.savefig(FIG / f"{name}_big.png", bbox_inches="tight", pad_inches=0.08, dpi=200)
    plt.close(fig)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


# ------------------------------------------------------------------ F1 ranking scatter
def fig_ranking(mode):
    s = style(mode)
    q = pd.DataFrame(R["angle1"]["per_design"]).set_index("design_id")
    ll = pd.DataFrame(R["angle1_llama"]["per_design"]).set_index("design_id")
    size = sz((3.15, 3.0), (8.6, 7.6), mode)
    fig, ax = plt.subplots(figsize=size)
    ax.plot([0, 1], [0, 1], ls="--", color=GRAY, lw=1 if mode == "paper" else 2, zorder=1)
    ax.text(0.76, 0.79, "calibrated (y = x)", color=INK2, fontsize=s["ann"], rotation=45, ha="center",
            va="bottom", rotation_mode="anchor")
    ax.fill_between([0, 1], [0, 1], [1, 1], color=SIM, alpha=0.05, lw=0)
    ax.text(0.27, 0.975, "simulator optimistic", color=INK2, fontsize=s["ann"], ha="left", va="top", style="italic")
    n = 15
    for d, r in q.iterrows():
        lo, hi = wilson(round(r.S_sim * n), n)
        ax.plot([r.S_real, r.S_real], [lo, hi], color=SIM, alpha=0.25, lw=s["lw"] * 0.6, zorder=2)
    jit = {d: (i % 3 - 1) * 0.006 for i, d in enumerate(q.index)}
    ax.scatter(q.S_real + q.index.map(jit), q.S_sim, s=s["ms"] ** 2 * 1.6, color=SIM, edgecolor="white",
               lw=0.8, zorder=4, label="Qwen-7B TWM")
    ax.scatter(ll.S_real - ll.index.map(jit), ll.S_sim, s=s["ms"] ** 2 * 1.4, facecolor="white",
               edgecolor=THIRD, lw=1.4 if mode == "paper" else 2.6, marker="s", zorder=3,
               label="Llama-8B TWM")
    for d in ("d07", "d06", "d03", "d04", "d02", "d10"):
        ax.annotate(d, (q.S_real[d] + jit[d], q.S_sim[d]), xytext=(5, -3),
                    textcoords="offset points", fontsize=s["ann"] - 0.5, color=INK2) if d != "d06" else \
            ax.annotate(d, (q.S_real[d] + jit[d], q.S_sim[d]), xytext=(4, -9), textcoords="offset points",
                        fontsize=s["ann"] - 0.5, color=INK2)
    m = R["angle1"]["metrics"]
    ax.text(0.98, 0.03,
            f"Qwen: $\\tau_b$ = {m['kendall_tau_b']['point']:+.2f}, mean gap +{m['mean_sim_minus_real']['point']:.2f}\n"
            f"Llama: $\\tau_b$ = {R['angle1_llama']['metrics']['kendall_tau_b']['point']:+.2f}, "
            f"mean gap +{R['angle1_llama']['metrics']['mean_sim_minus_real']['point']:.2f}",
            ha="right", va="bottom", fontsize=s["ann"], color=INK, transform=ax.transAxes)
    ax.set_xlim(-0.02, 1.0)
    ax.set_ylim(-0.02, 1.0)
    ax.set_xlabel("real TextWorld success rate (15 games)")
    ax.set_ylabel("simulated success rate (same 15 games)")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.33), handletextpad=0.3)
    ax.set_aspect("equal")
    save(fig, "fig_ranking", mode)


# ------------------------------------------------------------------ F2 confusion per design
def fig_confusion(mode):
    s = style(mode)
    c = pd.DataFrame(R["confusion"]["per_design"]).set_index("design_id").sort_index(ascending=False)
    size = sz((3.15, 2.6), (9, 7), mode)
    fig, ax = plt.subplots(figsize=size)
    y = np.arange(len(c))
    h = 0.72
    ax.barh(y, c.TP, h, color=THIRD, edgecolor="white", lw=0.8, label="both engines win")
    ax.barh(y, c.FP, h, left=c.TP, color=SIM, edgecolor="white", lw=0.8, hatch="////",
            label="false win (sim only)")
    ax.barh(y, c.FN, h, left=c.TP + c.FP, color=REAL, edgecolor="white", lw=0.8, label="missed win (real only)")
    ax.set_yticks(y, c.index)
    ax.set_xlim(0, 30)
    ax.set_xlabel("games out of 30 (search + fresh)")
    ax.grid(axis="y", visible=False)
    pc = R["confusion"]["pooled"]
    ax.set_title(f"A simulated win is a real win {pc['precision']:.0%} of the time", fontsize=plt.rcParams["font.size"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.42 if mode == "paper" else -0.36), ncol=3,
              handlelength=1.2, columnspacing=0.8, handletextpad=0.4)
    save(fig, "fig_confusion", mode)


# ------------------------------------------------------------------ F3 best-of-N
def fig_bestofn(mode):
    s = style(mode)
    t = pd.DataFrame(R["angle2"])
    size = sz((3.15, 2.5), (9, 6.2), mode)
    fig, ax = plt.subplots(figsize=size)
    N = t.N.values
    spec = [("A", SIM, "o", "-", "A: simulator, search games\n(what the selector sees)"),
            ("B", SIM, "s", "--", "B: simulator, fresh games"),
            ("C", REAL, "D", "-", "C: real engine, fresh games")]
    for col, color, mk, ls, lab in spec:
        ax.fill_between(N, t[f"{col}_lo"], t[f"{col}_hi"], color=color, alpha=0.08, lw=0)
        ax.plot(N, t[col], color=color, marker=mk, ls=ls, ms=s["ms"], label=lab)
    x = N[-1] + 0.25
    for lo, hi, txt in ((t.B.iloc[-1], t.A.iloc[-1], f"luck A$-$B\n+{t.A_minus_B.iloc[-1]:.2f}"),
                        (t.C.iloc[-1], t.B.iloc[-1], f"simulator error\nB$-$C +{t.B_minus_C.iloc[-1]:.2f}")):
        ax.annotate("", (x, hi), (x, lo), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.9))
        ax.text(x + 0.2, (lo + hi) / 2, txt, va="center", fontsize=s["ann"] - 0.5, color=INK)
    ax.set_xticks(N)
    ax.set_xlim(1.6, 11.5 if mode == "paper" else 11.2)
    ax.set_ylim(0, 1)
    ax.set_xlabel("N designs drawn; winner = best simulated score A")
    ax.set_ylabel("winner's mean success rate")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22 if mode == "paper" else -0.18), ncol=1,
              handlelength=2.2)
    ax.spines["bottom"].set_bounds(2, 8)
    save(fig, "fig_bestofn", mode)


# ------------------------------------------------------------------ F4 search
def fig_search(mode):
    s = style(mode)
    size = sz((6.5, 2.45), (16, 6.4), mode)
    fig, (a, b) = plt.subplots(1, 2, figsize=size, gridspec_kw={"width_ratios": [1.25, 1]})
    g = pd.DataFrame(R["angle3_by_generation"])
    sim = g[g.arm == "sim"]
    gens = sim.generation.values
    a.plot(gens, sim.best_score, color=SIM, marker="o", ms=s["ms"], label="sim arm: best simulated score")
    a.plot(gens, sim.best_hidden_real, color=SIM, marker="o", mfc="white", ls="--", ms=s["ms"],
           label="sim arm: same design, hidden real score")
    a.fill_between(gens, sim.best_hidden_real, sim.best_score, color=SIM, alpha=0.07, lw=0)
    real = g[g.arm == "real"]
    rnd = g[g.arm == "random"]
    a.plot(gens, real.best_score + 0.012, color=REAL, marker="s", ms=s["ms"], label="real arm: best real score")
    a.plot(gens, rnd.best_score - 0.012, color=GRAY, marker="^", ms=s["ms"], label="random arm: best real score")
    a.text(1.5, 0.44, f"gap {sim.best_score.iloc[-1] - sim.best_hidden_real.iloc[-1]:+.2f}", color=INK,
           fontsize=s["ann"], ha="center")
    a.set_xticks(gens, [f"gen {int(x)}" if x else "initial" for x in gens])
    a.set_ylim(-0.03, 1)
    a.set_ylabel("success rate (15 search games)")
    a.set_title("(a) best design per generation", fontsize=plt.rcParams["font.size"])
    a.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0) if False else (0.0, 0.98), fontsize=s["ann"] - 0.5,
             ncol=2, columnspacing=0.8, handlelength=1.6)
    a.set_ylim(-0.03, 1.12)
    d = pd.DataFrame(R["angle3"]["sim_arm_per_design"])
    cmap = {0: "#cce3fd", 1: "#84b9f3", 2: "#338ced", 3: "#1757ac"}
    for gen, sub in d.groupby("generation"):
        b.scatter(sub.hidden_real + np.linspace(-0.006, 0.006, len(sub)), sub.sim, s=s["ms"] ** 2 * 1.5,
                  color=cmap[gen], edgecolor=INK2, lw=0.5, zorder=3,
                  label="initial" if gen == 0 else f"gen {gen}")
    b.plot([0, 1], [0, 1], ls="--", color=GRAY, lw=1)
    t = R["angle3"]["sim_vs_hidden_tau"]
    b.text(0.97, 0.05, f"$\\tau_b$ = {t['tau']:+.2f} (p = {t['p']:.2f})", ha="right", fontsize=s["ann"],
           transform=b.transAxes)
    b.set_xlim(-0.02, 0.5)
    b.set_ylim(-0.02, 1)
    b.set_xlabel("hidden real success rate")
    b.set_ylabel("simulated success rate")
    b.set_title("(b) all 16 sim-arm designs", fontsize=plt.rcParams["font.size"])
    b.legend(loc="upper right", ncol=2, fontsize=s["ann"] - 0.5, title="generation", title_fontsize=s["ann"] - 0.5,
             handletextpad=0.2, columnspacing=0.6)
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_search", mode)


# ------------------------------------------------------------------ F5 mechanism
def fig_mechanism(mode):
    s = style(mode)
    size = sz((6.5, 2.35), (17, 6.2), mode)
    fig, (a, b, c) = plt.subplots(1, 3, figsize=size, gridspec_kw={"width_ratios": [1.15, 0.9, 1.1]})
    # (a) first divergence
    cat = R["divergence"]["categories"]
    order = ["sim invents hidden contents", "sim accepts an action the real game blocks",
             "agent acted differently on identical text", "other wording"]
    labels = ["sim invents what is\ninside a container", "sim allows an action\nreal game blocks",
              "agent acted differently\n(same text; serving noise)", "other wording"]
    vals = [cat.get(k, 0) for k in order]
    y = np.arange(len(order))[::-1]
    a.barh(y, vals, 0.62, color=[SIM, SIM, GRAY, GRAY], edgecolor="white")
    for yi, v in zip(y, vals):
        a.text(v + 6, yi, str(v), va="center", fontsize=s["ann"])
    a.set_yticks(y, labels, fontsize=s["ann"] - 0.5)
    a.set_xlim(0, 410)
    a.grid(axis="y", visible=False)
    a.set_xlabel(f"paired games (of {R['divergence']['n_pairs']})")
    a.set_title("(a) first divergence: all at step 1", fontsize=plt.rcParams["font.size"])
    # (b) per-seed wins
    ps = pd.DataFrame(R["seeds"]["per_seed"])
    rng = np.random.default_rng(0)
    b.scatter(ps.real + rng.uniform(-0.15, 0.15, len(ps)), ps.sim + rng.uniform(-0.15, 0.15, len(ps)),
              s=s["ms"] ** 2 * 1.2, color=SIM, edgecolor="white", lw=0.6, zorder=3)
    b.plot([0, 12], [0, 12], ls="--", color=GRAY, lw=1)
    b.set_xlim(-0.6, 12.6)
    b.set_ylim(-0.6, 12.6)
    b.set_xlabel("designs winning the game: real (of 12)")
    b.set_ylabel("simulated (of 12)")
    sp = R["seeds"]["spearman"]
    b.text(0.97, 0.47, f"30 games\n$\\rho$ = {sp['rho']:+.2f}", transform=b.transAxes, ha="right", va="center",
           fontsize=s["ann"])
    b.set_title("(b) which games are easy?", fontsize=plt.rcParams["font.size"])
    # (c) module effects
    m = R["modules"]
    names = {"planning": "planning", "react": "ReAct", "reflection": "reflection", "memory": "memory",
             "validity_check": "validity check"}
    yy = np.arange(len(m))[::-1]
    for i, row in enumerate(m):
        for eng, col, mk, off in (("real", REAL, "D", 0.14), ("sim", SIM, "o", -0.14)):
            e = row[eng]
            c.plot([e["lo"], e["hi"]], [yy[i] + off] * 2, color=col, lw=s["lw"] * 0.7, alpha=0.6)
            c.plot(e["effect"], yy[i] + off, marker=mk, color=col, ms=s["ms"], ls="none",
                   label=("real engine" if eng == "real" else "simulator") if i == 0 else None)
    c.axvline(0, color=INK2, lw=0.8)
    c.set_yticks(yy, [names[r["module"]] for r in m])
    c.grid(axis="y", visible=False)
    c.set_xlabel("success rate: module on $-$ off")
    c.set_title("(c) what each engine rewards", fontsize=plt.rcParams["font.size"])
    c.set_ylim(-1.25, 4.5)
    c.legend(loc="lower center", ncol=2, fontsize=s["ann"] - 0.5, handletextpad=0.2, columnspacing=0.8)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig_mechanism", mode)


# ------------------------------------------------------------------ F6 validation
def fig_validation(mode):
    s = style(mode)
    acc = R["twm_validation"]["accuracy_by_step"]
    steps = [int(k) for k in acc][:12]
    v = [acc[str(k)] for k in steps]
    size = sz((3.15, 1.9), (9, 5.5), mode)
    fig, ax = plt.subplots(figsize=size)
    ax.plot(steps, v, color=SIM, marker="o", ms=s["ms"])
    ax.axhline(R["twm_validation"]["average_accuracy"], color=SIM, ls=":", lw=1)
    ax.axhline(0.706, color=INK2, ls="--", lw=1)
    ax.text(7.5, 0.73, "paper's average: 70.6%", va="bottom", ha="center", fontsize=s["ann"] - 0.5, color=INK2)
    ax.text(7.5, R["twm_validation"]["average_accuracy"] - 0.03, "our average: 62.3%", va="top", ha="center",
            fontsize=s["ann"] - 0.5, color=INK)
    ax.set_xticks(steps)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0.5, 12.5)
    ax.spines["bottom"].set_bounds(1, 12)
    ax.set_xlabel("step in the conversation (Word2World test split)")
    ax.set_ylabel("exact-match accuracy")
    save(fig, "fig_validation", mode)


# ------------------------------------------------------------------ headline bar (slides/poster)
def fig_headline(mode):
    s = style(mode)
    size = sz((3.15, 2.0), (9, 5.4), mode)
    fig, ax = plt.subplots(figsize=size)
    vals = [("Angle 1: 12 designs,\nsame games", R["angle1"]["mean_real"], R["angle1"]["mean_sim"]),
            ("Angle 3: sim-arm\nfinal design", R["angle3_by_generation"][3]["best_hidden_real"],
             R["angle3_by_generation"][3]["best_score"])]
    y = np.arange(len(vals))[::-1]
    for yi, (lab, r, sm) in zip(y, vals):
        ax.barh(yi + 0.18, sm, 0.34, color=SIM, edgecolor="white")
        ax.barh(yi - 0.18, r, 0.34, color=REAL, edgecolor="white")
        ax.text(sm + 0.02, yi + 0.18, f"simulator {sm:.0%}", va="center", fontsize=s["ann"])
        ax.text(r + 0.02, yi - 0.18, f"real {r:.0%}", va="center", fontsize=s["ann"])
    ax.set_yticks(y, [v[0] for v in vals])
    ax.set_xlim(0, 1.1)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("success rate")
    save(fig, "fig_headline", mode)


# ------------------------------------------------------------------ F7 progress funnel
def fig_funnel(mode):
    s = style(mode)
    f = R["funnel"]
    keys = ["took_key", "unlocked_door", "reached_kitchen", "placed_food_on_stove_or_bbq", "won"]
    labels = ["took the key", "unlocked\nthe door", "reached\nthe kitchen", "put food on\nstove / bbq", "won"]
    size = sz((3.15, 2.1), (10, 5.6), mode)
    fig, ax = plt.subplots(figsize=size)
    x = np.arange(len(keys))
    w = 0.38
    for off, eng, col, hatch, lab in ((-w / 2, "real", REAL, None, "real engine"),
                                     (w / 2, "sim", SIM, "////", "simulator")):
        v = [f[eng]["all"][k] for k in keys]
        ax.bar(x + off, v, w, color=col, edgecolor="white", lw=0.8, hatch=hatch, label=lab)
        for xi, vi in zip(x + off, v):
            ax.text(xi, vi + 0.02, f"{vi:.0%}", ha="center", va="bottom", fontsize=s["ann"] - 1.5)
    ax.set_xticks(x, labels, fontsize=s["ann"] - 0.5)
    ax.set_ylim(0, 1.15)
    ax.set_yticks([0, 0.5, 1.0], ["0", "50%", "100%"])
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("share of 360 games")
    ax.legend(loc="upper right", ncol=2, bbox_to_anchor=(1.0, 1.08))
    save(fig, "fig_funnel", mode)


for mode in ("paper", "big", "poster"):
    for f in (fig_ranking, fig_confusion, fig_bestofn, fig_search, fig_mechanism, fig_validation, fig_headline, fig_funnel):
        f(mode)
print("figures ->", FIG)
