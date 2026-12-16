"""Member B's statistics, checked on data where the answer is known."""

import numpy as np
import pandas as pd
import pytest

from stats.metrics import (Paired, kendall_tau_b, paired_bootstrap, paired_difference, paired_disagreement,
                           regret_metric, selection_regret, success_rate, tau_metric)
from stats.selection import angle2_table, best_of_n


def test_tau_b_worked_example():
    # "Explained from Scratch", Metric 1: tau_b = 3 / sqrt(5 * 6) ~= 0.55
    assert kendall_tau_b([0.8, 0.6, 0.4, 0.4], [0.7, 0.75, 0.5, 0.3]) == pytest.approx(3 / np.sqrt(30))


def test_regret_worked_example_and_ties():
    assert selection_regret([0.8, 0.6, 0.4, 0.4], [0.7, 0.75, 0.5, 0.3]) == pytest.approx(0.2)
    # sim ties between the real-best (0.8) and a 0.4 design -> expected regret 0.2
    assert selection_regret([0.8, 0.6, 0.4], [0.9, 0.1, 0.9]) == pytest.approx(0.2)


def outcomes_from(real: dict, sim: dict) -> pd.DataFrame:
    rows = []
    for eng, table in (("real", real), ("sim", sim)):
        for d, wins in table.items():
            rows += [{"design_id": d, "seed": s, "engine": eng, "won": w} for s, w in enumerate(wins)]
    return pd.DataFrame(rows)


def test_success_rate_and_disagreement():
    o = outcomes_from({"a": [1, 1, 0, 0]}, {"a": [1, 0, 1, 0]})
    assert success_rate(o, "a", "real") == 0.5 and success_rate(o, "a", "sim") == 0.5
    assert paired_disagreement(o) == 0.5  # same rates, half the games disagree


def test_bootstrap_identical_engines():
    rng = np.random.default_rng(1)
    wins = {f"d{i}": (rng.random(30) < p).astype(int) for i, p in enumerate(np.linspace(0.1, 0.9, 6))}
    p = Paired.from_outcomes(outcomes_from(wins, wins))
    assert tau_metric(p) == pytest.approx(1.0)
    r = paired_bootstrap(p, regret_metric, B=200)
    assert r["point"] == 0 and r["lo"] == 0 and r["hi"] == 0


def test_best_of_8_inflation_is_about_13_points():
    """Execution Plan, Member B Part 1 step 2: 8 designs with p=0.5, 30 games -> about +13 points."""
    rng = np.random.default_rng(0)
    gains = []
    for _ in range(2000):
        A = rng.binomial(30, 0.5, 8) / 30
        B = rng.binomial(30, 0.5, 8) / 30
        r = best_of_n(A, B, B, 8, 1, rng)
        gains.append(r["A"] - r["B"])
    assert 0.11 < np.mean(gains) < 0.15


def test_angle2_table_shapes_and_luck():
    rng = np.random.default_rng(3)
    designs = [f"d{i:02d}" for i in range(12)]
    search = outcomes_from({}, {d: rng.binomial(1, 0.5, 30) for d in designs})
    fresh_w = {d: rng.binomial(1, 0.5, 30) for d in designs}
    fresh = outcomes_from(fresh_w, fresh_w)
    t = angle2_table(Paired.from_outcomes(search), Paired.from_outcomes(fresh), designs, Ns=(2, 4, 8, 12),
                     draws=500, B=30, boot_draws=50)
    assert list(t["N"]) == [2, 4, 8, 12]
    assert (t["A"].diff().dropna() > -0.005).all()  # the winner's search score rises with N
    assert (t["A_minus_B"] > 0).all()  # and is optimistic relative to fresh games (luck)
    assert np.allclose(t["B_minus_C"], 0)  # perfect simulator: no simulator error


def test_paired_difference():
    rows = [{"design_id": d, "seed": s, "engine": "real", "won": w}
            for s in range(100) for d, w in (("base", s % 2), ("new", 1))]
    r = paired_difference(pd.DataFrame(rows), "new", "base", B=300)
    assert r["diff"] == pytest.approx(0.5) and r["lo"] > 0.35 and r["n"] == 100
