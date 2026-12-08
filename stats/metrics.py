"""Statistics pipeline (Member B, Part 1).

All metrics work on a table of per-game outcomes with columns (design_id, seed, engine, won),
e.g. runs/<run_id>/outcomes.csv. Confidence intervals come from a paired bootstrap that
resamples SEEDS (games) with replacement, so every design/engine in a replicate sees the same
games and game difficulty cancels out.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd
from scipy import stats as sps


# -- per-design scores ---------------------------------------------------------------------

def success_rate(outcomes: pd.DataFrame, design: str, engine: str, seeds=None) -> float:
    df = outcomes[(outcomes["design_id"] == design) & (outcomes["engine"] == engine)]
    if seeds is not None:
        df = df[df["seed"].isin(list(seeds))]
    if df.empty:
        return float("nan")
    return float(df["won"].astype(float).mean())


def success_rates(outcomes: pd.DataFrame, engine: str, seeds=None) -> pd.Series:
    df = outcomes[outcomes["engine"] == engine]
    if seeds is not None:
        df = df[df["seed"].isin(list(seeds))]
    return df.groupby("design_id")["won"].mean().astype(float)


# -- ranking metrics -------------------------------------------------------------------------

def kendall_tau_b(s_real, s_sim) -> float:
    """Kendall's tau-b (scipy's default variant) between two aligned score vectors."""
    a, b = np.asarray(s_real, float), np.asarray(s_sim, float)
    if len(a) < 2 or np.all(a == a[0]) or np.all(b == b[0]):
        return float("nan")  # undefined when one side is constant
    return float(sps.kendalltau(a, b).statistic)


def selection_regret(s_real, s_sim) -> float:
    """R = max_d S_real(d) - S_real(argmax_d S_sim(d)).

    Ties in S_sim are broken uniformly at random, so this returns the EXPECTED regret
    (mean of S_real over all designs tied for the best simulated score)."""
    a, b = np.asarray(s_real, float), np.asarray(s_sim, float)
    winners = np.flatnonzero(b == b.max())
    return float(a.max() - a[winners].mean())


# -- paired data container -------------------------------------------------------------------

@dataclass
class Paired:
    """won[engine] is a (designs x seeds) float array (NaN where a game is missing)."""
    designs: list[str]
    seeds: list[int]
    won: dict[str, np.ndarray]

    @classmethod
    def from_outcomes(cls, outcomes: pd.DataFrame, engines=("real", "sim")) -> "Paired":
        designs = sorted(outcomes["design_id"].unique())
        seeds = sorted(int(s) for s in outcomes["seed"].unique())
        won = {}
        for e in engines:
            piv = (outcomes[outcomes["engine"] == e].pivot_table(index="design_id", columns="seed", values="won",
                                                                aggfunc="first")
                   .reindex(index=designs, columns=seeds))
            won[e] = piv.to_numpy(dtype=float)
        return cls(designs, seeds, won)

    def take(self, seed_idx: np.ndarray) -> "Paired":
        return Paired(self.designs, [self.seeds[i] for i in seed_idx], {e: w[:, seed_idx] for e, w in self.won.items()})

    def scores(self, engine: str) -> np.ndarray:
        """Success rate per design (NaN for a design with no games in this engine)."""
        w = self.won[engine]
        n = (~np.isnan(w)).sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(n > 0, np.nansum(w, axis=1) / np.maximum(n, 1), np.nan)


def tau_metric(p: Paired) -> float:
    return kendall_tau_b(p.scores("real"), p.scores("sim"))


def regret_metric(p: Paired) -> float:
    return selection_regret(p.scores("real"), p.scores("sim"))


def disagreement_metric(p: Paired, design: str | None = None) -> float:
    """Share of (design, seed) pairs where real and sim outcomes differ."""
    r, s = p.won["real"], p.won["sim"]
    if design is not None:
        i = p.designs.index(design)
        r, s = r[i : i + 1], s[i : i + 1]
    both = ~np.isnan(r) & ~np.isnan(s)
    return float((r[both] != s[both]).mean()) if both.any() else float("nan")


def paired_disagreement(outcomes: pd.DataFrame, design: str | None = None) -> float:
    return disagreement_metric(Paired.from_outcomes(outcomes), design)


def mean_gap_metric(p: Paired) -> float:
    """Mean over designs of S_sim - S_real (positive = simulator optimistic)."""
    return float(np.nanmean(p.scores("sim") - p.scores("real")))


# -- bootstrap -------------------------------------------------------------------------------

def paired_bootstrap(p: Paired, metric: Callable[[Paired], float], B: int = 1000, seed: int = 0,
                     alpha: float = 0.05) -> dict:
    """Resample seeds with replacement B times; return point estimate and percentile CI."""
    rng = np.random.default_rng(seed)
    n = len(p.seeds)
    point = metric(p)
    samples = np.array([metric(p.take(rng.integers(0, n, n))) for _ in range(B)])
    samples = samples[~np.isnan(samples)]
    if len(samples) == 0:
        return {"point": point, "lo": float("nan"), "hi": float("nan"), "B": 0}
    lo, hi = np.quantile(samples, [alpha / 2, 1 - alpha / 2])
    return {"point": point, "lo": float(lo), "hi": float(hi), "B": int(len(samples))}


def paired_difference(outcomes: pd.DataFrame, design: str, baseline: str, engine: str = "real", B: int = 1000,
                      seed: int = 0) -> dict:
    """Success-rate difference design - baseline on the SAME seeds, with a paired bootstrap CI."""
    df = outcomes[outcomes["engine"] == engine]
    piv = df.pivot_table(index="seed", columns="design_id", values="won", aggfunc="first")[[design, baseline]].dropna()
    diff = piv[design].to_numpy(float) - piv[baseline].to_numpy(float)
    rng = np.random.default_rng(seed)
    n = len(diff)
    boots = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(B)])
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return {"design": design, "baseline": baseline, "n": n, "diff": float(diff.mean()), "lo": float(lo),
            "hi": float(hi)}
