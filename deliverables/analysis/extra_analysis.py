"""Extra analyses for the final report, poster and slides.

Reads ONLY the committed logs in runs/ (never writes there) and writes
deliverables/analysis/results.json, the single source of every number quoted in the deliverables.

    uv run python deliverables/analysis/extra_analysis.py

Sections:
  headline      the committed Angle 1-4 / held-out / cost numbers (cross-checked against runs/)
  confusion     game-level sim-vs-real win confusion matrix (Angles 1+2, paired games)
  reliability   split-half replication of design scores (search vs fresh) per engine, pooled 30-game tau
  variance      share of outcome variance explained by the game seed vs the design, per engine
  modules       marginal effect of each module (on minus off) per engine
  divergence    first step where a paired real/sim trajectory differs, and what differs
  wins          how simulated vs real wins end (final action, steps to win)
  seeds         per-game win counts, sim vs real
  angle3        per-design sim vs hidden-real scores of the sim arm; mean real score of new designs per arm
  replay        teacher-forced replay (Angle 4): bins, false-win / missed-win labels, first-error step
"""

from __future__ import annotations

import collections
import glob
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from env.common import is_rejected  # noqa: E402
from stats.metrics import (Paired, kendall_tau_b, mean_gap_metric, paired_bootstrap,  # noqa: E402
                           regret_metric, tau_metric, disagreement_metric)

RUNS = ROOT / "runs"
# Optional: a directory of generated games (scripts/generate_games.py --seeds 2000..2014 3000..3014 --games-dir DIR).
# Only used to read each game's walkthrough (where the food is) for the error analysis; never shown to any agent.
GAMES_DIR = Path(sys.argv[sys.argv.index("--games-dir") + 1]) if "--games-dir" in sys.argv else None
OUT = Path(__file__).resolve().parent / "results.json"
B = 1000


def jl(path: Path) -> list[dict]:
    return [json.loads(line) for line in open(path) if line.strip()]


def valid_episodes(run: str) -> pd.DataFrame:
    return pd.DataFrame(jl(RUNS / run / "episodes.jsonl"))


def ci(d: dict) -> dict:
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}


def gen_of(design_id: str) -> int:
    m = re.search(r"-g(\d+)-", design_id)
    return int(m.group(1)) if m else 0


R: dict = {}

# --------------------------------------------------------------------------- headline (cross-check)
a1 = pd.read_csv(RUNS / "angle1_search/outcomes.csv")
a2 = pd.read_csv(RUNS / "angle2_fresh/outcomes.csv")
llama = pd.read_csv(RUNS / "angle1_llama/outcomes.csv")
committed = json.load(open(RUNS / "angle1_search/angle1_metrics.json"))

p1 = Paired.from_outcomes(a1)
h1 = {
    "tau_b": paired_bootstrap(p1, tau_metric, B=B, seed=0),
    "regret": paired_bootstrap(p1, regret_metric, B=B, seed=0),
    "disagreement": paired_bootstrap(p1, disagreement_metric, B=B, seed=0),
    "mean_gap": paired_bootstrap(p1, mean_gap_metric, B=B, seed=0),
}
assert abs(h1["tau_b"]["point"] - committed["kendall_tau_b"]["point"]) < 1e-9
assert abs(h1["regret"]["point"] - committed["selection_regret"]["point"]) < 1e-9
assert abs(h1["disagreement"]["point"] - committed["paired_disagreement"]["point"]) < 1e-9
assert abs(h1["mean_gap"]["point"] - committed["mean_sim_minus_real"]["point"]) < 1e-9
per_design = pd.read_csv(RUNS / "angle1_search/angle1_per_design.csv")
R["angle1"] = {
    "metrics": {k: ci(v) for k, v in committed.items() if isinstance(v, dict) and "point" in v},
    "real_best": committed["real_best"], "sim_best": committed["sim_best"],
    "per_design": per_design.round(4).to_dict(orient="records"),
    "mean_real": float(per_design.S_real.mean()), "mean_sim": float(per_design.S_sim.mean()),
    "n_designs_sim_above_real": int((per_design.S_sim > per_design.S_real).sum()),
}
lm = json.load(open(RUNS / "angle1_llama/angle1_metrics.json"))
lpd = pd.read_csv(RUNS / "angle1_llama/angle1_per_design.csv")
R["angle1_llama"] = {
    "metrics": {k: ci(v) for k, v in lm.items() if isinstance(v, dict) and "point" in v},
    "per_design": lpd.round(4).to_dict(orient="records"),
    "mean_sim": float(lpd.S_sim.mean()), "mean_real": float(lpd.S_real.mean()),
}
a2res = pd.read_csv(RUNS / "angle2_fresh/angle2_results.csv")
R["angle2"] = a2res.round(4).to_dict(orient="records")
R["angle2_fresh_per_design"] = (a2.groupby(["design_id", "engine"]).won.mean().unstack().round(4)
                                .reset_index().to_dict(orient="records"))
ho = pd.read_csv(RUNS / "heldout/heldout_results.csv")
R["heldout"] = ho.round(4).to_dict(orient="records")
R["angle3_by_generation"] = pd.read_csv(ROOT / "figures/angle3_by_generation.csv").round(4).to_dict(orient="records")
R["angle4_replay_summary"] = pd.read_csv(RUNS / "angle4_replay/replay_summary.csv").round(4).to_dict(orient="records")
R["cost_by_engine"] = pd.read_csv(RUNS / "cost_by_engine.csv").round(4).to_dict(orient="records")
R["twm_validation"] = json.load(open(RUNS / "twm_validation/single_step_metrics.json"))
R["twm_validation"]["accuracy_by_step"] = {k: round(v, 4) for k, v in
                                           list(R["twm_validation"]["accuracy_by_step"].items())[:15]}

# --------------------------------------------------------------------------- confusion matrix
def confusion(df: pd.DataFrame) -> dict:
    p = df.pivot_table(index=["design_id", "seed"], columns="engine", values="won", aggfunc="first").dropna()
    s, r = p["sim"].astype(int), p["real"].astype(int)
    tp, fp = int(((s == 1) & (r == 1)).sum()), int(((s == 1) & (r == 0)).sum())
    fn, tn = int(((s == 0) & (r == 1)).sum()), int(((s == 0) & (r == 0)).sum())
    return {"n": len(p), "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "precision": tp / max(tp + fp, 1), "recall": tp / max(tp + fn, 1),
            "agreement": (tp + tn) / len(p), "real_rate": float(r.mean()), "sim_rate": float(s.mean()),
            "phi": float(np.corrcoef(s, r)[0, 1])}


both = pd.concat([a1, a2])
pboth = Paired.from_outcomes(both)  # 12 designs x 30 disjoint seeds


def prec_metric(p: Paired) -> float:
    s, r = p.won["sim"].ravel(), p.won["real"].ravel()
    return float(((s == 1) & (r == 1)).sum() / max((s == 1).sum(), 1))


def recall_metric(p: Paired) -> float:
    s, r = p.won["sim"].ravel(), p.won["real"].ravel()
    return float(((s == 1) & (r == 1)).sum() / max((r == 1).sum(), 1))


R["confusion"] = {
    "angle1_search": confusion(a1), "angle2_fresh": confusion(a2), "pooled": confusion(both),
    "pooled_precision_ci": ci(paired_bootstrap(pboth, prec_metric, B=B, seed=1)),
    "pooled_recall_ci": ci(paired_bootstrap(pboth, recall_metric, B=B, seed=1)),
    "per_design": [],
    "llama_angle1": confusion(llama),
}
for d in sorted(both.design_id.unique()):
    c = confusion(both[both.design_id == d])
    R["confusion"]["per_design"].append({"design_id": d, **{k: c[k] for k in ("TP", "FP", "FN", "TN")}})

# --------------------------------------------------------------------------- reliability / pooled tau
s_search = a1.groupby(["design_id", "engine"]).won.mean().unstack()
s_fresh = a2.groupby(["design_id", "engine"]).won.mean().unstack()
rel = {}
for eng in ("real", "sim"):
    t = sps.kendalltau(s_search[eng], s_fresh[eng])
    rel[f"{eng}_search_vs_fresh_tau"] = {"tau": float(t.statistic), "p": float(t.pvalue)}
t = sps.kendalltau(s_fresh["real"], s_fresh["sim"])
rel["fresh_sim_vs_real_tau"] = {"tau": float(t.statistic), "p": float(t.pvalue)}
pooled_scores = both.groupby(["design_id", "engine"]).won.mean().unstack()
t = sps.kendalltau(pooled_scores["real"], pooled_scores["sim"])
rel["pooled30_sim_vs_real_tau"] = {"tau": float(t.statistic), "p": float(t.pvalue),
                                   **{k: v for k, v in ci(paired_bootstrap(pboth, tau_metric, B=B, seed=2)).items()
                                      if k in ("lo", "hi", "B")}}
rel["pooled30_regret"] = ci(paired_bootstrap(pboth, regret_metric, B=B, seed=2))
rel["pooled30_mean_gap"] = ci(paired_bootstrap(pboth, mean_gap_metric, B=B, seed=2))
rel["pooled30_scores"] = pooled_scores.round(4).reset_index().to_dict(orient="records")
rel["real_score_range_pooled"] = [float(pooled_scores.real.min()), float(pooled_scores.real.max())]
rel["sim_score_range_pooled"] = [float(pooled_scores.sim.min()), float(pooled_scores.sim.max())]
# split-half reliability of design scores via seed halves, bootstrapped: how well does real rank itself?
R["reliability"] = rel


# --------------------------------------------------------------------------- variance decomposition
def var_share(df: pd.DataFrame) -> dict:
    y = df.won.astype(float)
    m = y.mean()
    tot = ((y - m) ** 2).sum()
    seed = (df.groupby("seed").won.transform("mean") - m).pow(2).sum()
    des = (df.groupby("design_id").won.transform("mean") - m).pow(2).sum()
    return {"seed": float(seed / tot), "design": float(des / tot), "residual": float(1 - (seed + des) / tot)}


R["variance"] = {eng: var_share(both[both.engine == eng]) for eng in ("real", "sim")}
# design-score spread (sd across designs) per engine, pooled 30 games
R["variance"]["design_sd"] = {eng: float(pooled_scores[eng].std(ddof=1)) for eng in ("real", "sim")}
R["variance"]["binomial_se_at_mean_30"] = {
    eng: float(np.sqrt(pooled_scores[eng].mean() * (1 - pooled_scores[eng].mean()) / 30)) for eng in ("real", "sim")}

# --------------------------------------------------------------------------- module effects
designs = {json.load(open(f))["id"]: json.load(open(f)) for f in glob.glob(str(ROOT / "configs/designs/angle1/*.json"))}
MODS = ["planning", "react", "reflection", "memory", "validity_check"]
mod = []
rng = np.random.default_rng(3)
seeds_all = sorted(both.seed.unique())
for mname in MODS:
    g = both.copy()
    g["on"] = g.design_id.map(lambda d: designs[d][mname])
    row = {"module": mname, "n_designs_on": int(sum(designs[d][mname] for d in pooled_scores.index))}
    for eng in ("real", "sim"):
        ge = g[g.engine == eng]
        eff = ge[ge.on].won.mean() - ge[~ge.on].won.mean()
        # seed bootstrap
        piv_on = ge[ge.on].groupby("seed").won.mean().reindex(seeds_all)
        piv_off = ge[~ge.on].groupby("seed").won.mean().reindex(seeds_all)
        boots = []
        for _ in range(B):
            idx = rng.integers(0, len(seeds_all), len(seeds_all))
            boots.append(piv_on.values[idx].mean() - piv_off.values[idx].mean())
        lo, hi = np.quantile(boots, [0.025, 0.975])
        row[eng] = {"effect": float(eff), "lo": float(lo), "hi": float(hi)}
    mod.append(row)
R["modules"] = mod

# --------------------------------------------------------------------------- divergence + wins
def load_steps(runs: list[str]) -> dict:
    by = collections.defaultdict(list)
    for run in runs:
        ok = set(valid_episodes(run).attempt_id)
        for s in jl(RUNS / run / "steps.jsonl"):
            if s["attempt_id"] in ok:
                by[(s["design_id"], s["seed"], s["engine"])].append(s)
    for k in by:
        by[k].sort(key=lambda s: s["step"])
    return by


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").strip().lower())


by = load_steps(["angle1_search", "angle2_fresh"])
cats = collections.Counter()
div_steps = []
examples = collections.defaultdict(list)
for (d, seed, eng), rs in by.items():
    if eng != "real" or (d, seed, "sim") not in by:
        continue
    ss = by[(d, seed, "sim")]
    for i, (r, s) in enumerate(zip(rs, ss)):
        if r["action"] != s["action"]:
            cats["agent acted differently on identical text"] += 1
            div_steps.append(i + 1)
            break
        if norm(r["next_observation"]) != norm(s["next_observation"]):
            ro, so = r["next_observation"], s["next_observation"]
            lo_, so_ = ro.lower(), so.lower()
            if is_rejected(ro) and not is_rejected(so):
                c = "sim accepts an action the real game blocks"
            elif is_rejected(so) and not is_rejected(ro):
                c = "sim blocks an action the real game accepts"
            elif any(w in lo_ or w in so_ for w in ("revealing", "empty", "you can see inside", "carrying")):
                c = "sim invents hidden contents"
            else:
                c = "other wording"
            cats[c] += 1
            div_steps.append(i + 1)
            if len(examples[c]) < 3:
                examples[c].append({"design": d, "seed": int(seed), "step": i + 1, "action": r["action"],
                                    "real": ro[:160], "sim": so[:160]})
            break
    else:
        cats["never diverged"] += 1
n_pairs = sum(cats.values())
R["divergence"] = {"n_pairs": n_pairs, "categories": dict(cats.most_common()),
                   "share_at_step1": float(np.mean(np.array(div_steps) == 1)) if div_steps else None,
                   "median_step": float(np.median(div_steps)), "examples": examples}

wins = {}
for eng in ("real", "sim"):
    ends = collections.Counter()
    lens = []
    for (d, seed, e), rs in by.items():
        if e == eng and rs and rs[-1]["won"]:
            a = rs[-1]["action"]
            m = re.match(r"put (.+) on (.+)$", a)
            ends[f"put X on {m.group(2)}" if m else a.split()[0]] += 1
            lens.append(len(rs))
    wins[eng] = {"n": len(lens), "mean_steps_to_win": float(np.mean(lens)), "final_action": dict(ends.most_common())}
# every 'put X on bbq|stove' attempt, per engine, and its outcome
puts = collections.Counter()
for k, rs in by.items():
    for s in rs:
        m = re.match(r"put .+ on (stove|bbq)$", s["action"])
        if m:
            puts[f"{k[2]}|{m.group(1)}|{'won' if s['won'] else 'not won'}"] += 1
wins["put_attempts"] = dict(puts)
R["wins"] = wins

# --------------------------------------------------------------------------- progress funnel (error analysis)
def progress(rs: list[dict]) -> dict:
    took_key = any(re.match(r"take .*key", s["action"]) and s["next_observation"].lower().startswith("you take")
                   for s in rs)
    unlocked = any(s["next_observation"].lower().startswith("you unlock") for s in rs)
    kitchen = any("-= kitchen =-" in s["next_observation"].lower() for s in rs)
    placed = any(re.match(r"put .+ on (stove|bbq)$", s["action"]) for s in rs)
    longest, run = 1, 1
    for a, b in zip(rs, rs[1:]):
        run = run + 1 if a["action"] == b["action"] else 1
        longest = max(longest, run)
    return {"took_key": took_key, "unlocked_door": unlocked, "reached_kitchen": kitchen,
            "placed_food_on_stove_or_bbq": placed, "won": bool(rs[-1]["won"]), "loop3": longest >= 3}


funnel = {}
for eng in ("real", "sim"):
    df = pd.DataFrame([progress(rs) for (d, seed, e), rs in by.items() if e == eng])
    funnel[eng] = {"n": len(df), "all": df.mean().round(4).to_dict(),
                   "losses": df[~df.won].mean().round(4).to_dict(), "wins": df[df.won].mean().round(4).to_dict()}
R["funnel"] = funnel

# P(win | the game contains a food placement), per engine
R["funnel"]["win_given_placement"] = {}
for eng in ("real", "sim"):
    placed = [rs for (d, seed, e), rs in by.items()
              if e == eng and any(re.match(r"put .+ on (stove|bbq)$", s["action"]) for s in rs)]
    R["funnel"]["win_given_placement"][eng] = {"games": len(placed), "won": sum(bool(rs[-1]["won"]) for rs in placed)}

# step 1: what the simulator puts in the first container, vs the real engine
key_swap = collections.Counter()
for (d, seed, e), rs in by.items():
    if e != "real" or (d, seed, "sim") not in by:
        continue
    r, sm = rs[0], by[(d, seed, "sim")][0]
    if r["action"] == sm["action"] and "revealing an old key" in r["next_observation"]:
        so = sm["next_observation"]
        key_swap["sim also reveals the key" if "key" in so else
                 "sim reveals a note" if "revealing a note" in so else
                 "sim reveals other (food)" if "revealing" in so else "other"] += 1
R["divergence"]["real_key_at_step1"] = dict(key_swap)

# where the food is (from the game walkthroughs), and success by location
if GAMES_DIR is not None:
    from env.games import load_walkthrough
    loc = {}
    for seed in sorted(both.seed.unique()):
        w = load_walkthrough(GAMES_DIR / f"{int(seed)}.z8")
        take = [a for a in w if a.startswith("take ") and "key" not in a][0]
        loc[int(seed)] = ("kitchen fridge" if "refrigerator" in take else
                          "living-room couch" if "couch" in take else "outside (garden/backyard)")
    o = both.assign(location=both.seed.map(lambda x: loc[int(x)]))
    tab = o.groupby(["location", "engine"]).won.mean().unstack()
    R["food_location"] = {lc: {"n_games": sum(v == lc for v in loc.values()), "real": float(tab.loc[lc, "real"]),
                               "sim": float(tab.loc[lc, "sim"])} for lc in tab.index}
    R["food_location"]["_by_seed"] = loc
elif OUT.exists():
    old = json.load(open(OUT))
    if "food_location" in old:
        R["food_location"] = old["food_location"]

# --------------------------------------------------------------------------- seeds
seed_tab = both.groupby(["seed", "engine"]).won.sum().unstack().astype(int)
t = sps.spearmanr(seed_tab["real"], seed_tab["sim"])
R["seeds"] = {"per_seed": seed_tab.reset_index().to_dict(orient="records"),
              "spearman": {"rho": float(t.statistic), "p": float(t.pvalue)},
              "real_never_won": int((seed_tab.real == 0).sum()), "n_seeds": len(seed_tab),
              "sim_never_won": int((seed_tab.sim == 0).sum()),
              "real_wins_top4_share": float(seed_tab.real.sort_values(ascending=False).head(4).sum()
                                            / seed_tab.real.sum())}

# --------------------------------------------------------------------------- angle 3
sim_e = valid_episodes("angle3_sim_s1")
hid_e = valid_episodes("angle3_sim_s1_hidden")
a3 = pd.DataFrame({"sim": sim_e.groupby("design_id").won.mean(), "hidden_real": hid_e.groupby("design_id").won.mean()})
a3["generation"] = [gen_of(d) for d in a3.index]
t = sps.kendalltau(a3.sim, a3.hidden_real)
arms = {}
for arm, run in (("sim (hidden real)", "angle3_sim_s1_hidden"), ("real", "angle3_real_s1"), ("random", "angle3_random_s1")):
    e = valid_episodes(run)
    e["gen"] = e.design_id.map(gen_of)
    arms[arm] = {"by_generation": {int(k): float(v) for k, v in e.groupby("gen").won.mean().items()},
                 "new_designs_mean": float(e[e.gen > 0].won.mean()), "n_new_games": int((e.gen > 0).sum())}
e = sim_e.copy()
e["gen"] = e.design_id.map(gen_of)
arms["sim (sim score)"] = {"by_generation": {int(k): float(v) for k, v in e.groupby("gen").won.mean().items()},
                           "new_designs_mean": float(e[e.gen > 0].won.mean())}
archives = {}
for arm in ("sim", "real", "random"):
    arc = json.load(open(RUNS / f"angle3_{arm}_s1/archive_gen3.json"))
    archives[arm] = [{"id": x["design"]["id"], "score": round(x["score"], 4), "generation": x["generation"],
                      "n_modules": sum(bool(x["design"][m]) for m in MODS),
                      **{m: bool(x["design"][m]) for m in MODS}, "strategy": x["design"]["strategy"]} for x in arc]
    archives[arm + "_final"] = json.load(open(RUNS / f"angle3_{arm}_s1/final_design.json"))
R["angle3"] = {"sim_arm_per_design": a3.round(4).reset_index(names="design_id").to_dict(orient="records"),
               "sim_vs_hidden_tau": {"tau": float(t.statistic), "p": float(t.pvalue)},
               "sim_arm_mean_gap": float((a3.sim - a3.hidden_real).mean()),
               "arms": arms, "archives": archives,
               "mean_modules_new": {arm: float(np.mean([x["n_modules"] for x in archives[arm] if x["generation"] > 0]))
                                    for arm in ("sim", "real", "random")}}

# --------------------------------------------------------------------------- angle 4 replay
rp = pd.DataFrame(jl(RUNS / "angle4_replay/replay_steps.jsonl"))
fw = int(((rp.twm_won) & (~rp.real_won)).sum())
mw = int(((~rp.twm_won) & (rp.real_won)).sum())
first_err = rp.groupby(["design_id", "seed"]).first_error_step.first()
step1 = rp[rp.step == 1]
bins = collections.Counter(b for bl in rp.bins for b in bl)
real_wins_replayed = int(rp.real_won.sum())
R["replay"] = {"n_steps": len(rp), "n_trajectories": int(rp.groupby(["design_id", "seed"]).ngroups),
               "step_accuracy": float(rp.correct.mean()), "obs_exact": float(rp.obs_match.mean()),
               "won_label_accuracy": float((rp.twm_won == rp.real_won).mean()),
               "false_win_labels": fw, "missed_win_labels": mw, "real_win_steps": real_wins_replayed,
               "first_error_step_median": float(first_err.median()),
               "first_error_at_step1_share": float((first_err == 1).mean()),
               "step1_accuracy": float(step1.correct.mean()),
               "bins_total": dict(bins.most_common()),
               "share_wrong_steps_with_object_error": float(
                   rp[~rp.correct].bins.map(lambda b: "object_inventory_error" in b).mean())}
tg = jl(RUNS / "angle4_targeted/targeted_replay.jsonl")
sim_arm_won = {(e["design_id"], e["seed"]): bool(e["won"]) for e in jl(RUNS / "angle3_sim_s1/episodes.jsonl")}
hid_won = {(e["design_id"], e["seed"]): bool(e["won"]) for e in jl(RUNS / "angle3_sim_s1_hidden/episodes.jsonl")}
R["targeted"] = {"n": len(tg), "confirmed": sum(bool(x["gap_reproduced"]) for x in tg),
                 "candidate_pool": sum(1 for k, w in sim_arm_won.items() if w and hid_won.get(k) is False),
                 "confirmed_final_actions": dict(collections.Counter(
                     re.sub(r"put .+ on ", "put X on ", x["actions"][-1]) for x in tg if x["gap_reproduced"]).most_common()),
                 "final_actions": dict(collections.Counter(
                     re.sub(r"put .+ on ", "put X on ", x["actions"][-1]) for x in tg).most_common())}

# --------------------------------------------------------------------------- behaviour (angle 4)
R["behaviour"] = json.load(open(ROOT / "figures/angle4_behaviour.json"))


def behaviour(run: str, keep) -> dict:
    eps = {e["attempt_id"] for e in jl(RUNS / run / "episodes.jsonl") if e["engine"] == "sim" and keep(e["design_id"])}
    st = [x for x in jl(RUNS / run / "steps.jsonl") if x["attempt_id"] in eps]
    verbs = collections.Counter((x["action"] or "").split(" ")[0] for x in st)
    return {"episodes": len(eps), "mean_length": len(st) / len(eps),
            "repeated": sum(bool(x["repeated"]) for x in st) / len(st),
            "rejected": sum(bool(x["rejected"]) for x in st) / len(st),
            "go": verbs["go"] / len(st), "take": verbs["take"] / len(st)}


# the committed figure's "search" group includes the 4 copied initial (hand-written) designs; this one doesn't
R["behaviour_clean"] = {"hand_written": behaviour("angle1_search", lambda d: True),
                        "search_generated": behaviour("angle3_sim_s1", lambda d: gen_of(d) > 0)}

# --------------------------------------------------------------------------- counts
games = 0
for run in ("angle1_search", "angle2_fresh", "angle3_real_s1", "angle3_sim_s1", "angle3_sim_s1_hidden",
            "angle3_random_s1", "heldout", "angle1_llama_sim"):
    e = valid_episodes(run)
    games += int((~e.get("copied_from", pd.Series([None] * len(e))).notna()).sum()) if "copied_from" in e else len(e)
R["n_games_played_total"] = games

def clean(o):
    """Strict JSON: numpy scalars -> Python, NaN/inf -> null."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if hasattr(o, "item"):
        o = o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


json.dump(clean(R), open(OUT, "w"), indent=1, allow_nan=False, default=str)
print(f"wrote {OUT}")
for k in ("confusion", "reliability", "variance", "divergence", "wins", "seeds", "replay", "targeted", "funnel"):
    v = R[k]
    print(k, json.dumps({kk: vv for kk, vv in v.items() if kk not in ("per_design", "per_seed", "examples",
                                                                     "pooled30_scores")}, default=str)[:900])
print("modules", [(m["module"], round(m["real"]["effect"], 3), round(m["sim"]["effect"], 3)) for m in R["modules"]])
print("angle3", R["angle3"]["sim_vs_hidden_tau"], R["angle3"]["mean_modules_new"],
      {a: round(v["new_designs_mean"], 3) for a, v in R["angle3"]["arms"].items()})
print("games total", R["n_games_played_total"])
