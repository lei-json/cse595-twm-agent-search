"""Angle 2 (Member B, Part 2): best-of-N selection over a frozen pool of designs.

For each design three numbers are computed once, then everything is lookups:
  A = TWM score on the search seeds     (what the optimizer sees)
  B = TWM score on fresh seeds           (same simulator, fresh luck)
  C = real score on the same fresh seeds (the truth)
A - B is selection luck (error ii); B - C is simulator error (error i).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from stats.metrics import Paired


def best_of_n(A: np.ndarray, B: np.ndarray, C: np.ndarray, n: int, draws: int, rng: np.random.Generator) -> dict:
    """Draw `draws` random n-subsets of the pool, pick argmax A (random tie-break), average the winners' A, B, C."""
    k = len(A)
    if not 1 <= n <= k:
        raise ValueError(f"N={n} must be in [1, {k}]")
    subsets = np.argsort(rng.random((draws, k)), axis=1)[:, :n]  # uniform n-subsets
    a = A[subsets] + rng.random((draws, n)) * 1e-9  # random tie-break among equal A
    win = subsets[np.arange(draws), a.argmax(axis=1)]
    return {"N": n, "A": float(A[win].mean()), "B": float(B[win].mean()), "C": float(C[win].mean()),
            "winners": win}


def abc_scores(search_sim: Paired, fresh: Paired, designs: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    def pick(p: Paired, engine: str) -> np.ndarray:
        s = pd.Series(p.scores(engine), index=p.designs)
        missing = [d for d in designs if d not in s.index or np.isnan(s[d])]
        if missing:
            raise ValueError(f"no {engine} scores for {missing}")
        return s[designs].to_numpy(float)

    return pick(search_sim, "sim"), pick(fresh, "sim"), pick(fresh, "real")


def angle2_table(search_sim: Paired, fresh: Paired, designs: list[str], Ns=(2, 4, 8, 12), draws: int = 1000,
                 seed: int = 0, B: int = 200, boot_draws: int = 200) -> pd.DataFrame:
    """Per N: mean A, B, C of the winners, the gaps A-B and B-C, and paired-bootstrap 95% CIs.

    Each bootstrap replicate resamples search seeds (for A) and fresh seeds (shared by B and C,
    which keeps B vs C paired), recomputes the pool's scores, and repeats the draws."""
    rng = np.random.default_rng(seed)
    A, Bv, C = abc_scores(search_sim, fresh, designs)
    point = {n: best_of_n(A, Bv, C, n, draws, rng) for n in Ns}

    boot = {n: [] for n in Ns}
    ns, nf = len(search_sim.seeds), len(fresh.seeds)
    for _ in range(B):
        s_b = search_sim.take(rng.integers(0, ns, ns))
        f_b = fresh.take(rng.integers(0, nf, nf))
        Ab, Bb, Cb = abc_scores(s_b, f_b, designs)
        for n in Ns:
            r = best_of_n(Ab, Bb, Cb, n, boot_draws, rng)
            boot[n].append((r["A"], r["B"], r["C"]))

    rows = []
    for n in Ns:
        arr = np.array(boot[n])
        a, b, c = arr[:, 0], arr[:, 1], arr[:, 2]
        q = lambda x: np.quantile(x, [0.025, 0.975])  # noqa: E731
        row = {"N": n, "A": point[n]["A"], "B": point[n]["B"], "C": point[n]["C"],
               "A_minus_B": point[n]["A"] - point[n]["B"], "B_minus_C": point[n]["B"] - point[n]["C"]}
        for name, x in (("A", a), ("B", b), ("C", c), ("A_minus_B", a - b), ("B_minus_C", b - c)):
            row[f"{name}_lo"], row[f"{name}_hi"] = q(x)
        rows.append(row)
    return pd.DataFrame(rows)
