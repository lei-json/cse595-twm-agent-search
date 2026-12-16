"""Extra analyses for the final report, computed only from the committed logs in runs/.

Writes paper/analysis/report_extras.json. Run from the repo root:

    uv run python paper/analysis/report_extras.py

Pools the 360 paired (design, seed) games of Angle 1 (search seeds 2000-2014) and Angle 2 (fresh seeds
3000-3014): both runs play the same 12 designs with the same agent, simulator and constants.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from stats.metrics import (Paired, disagreement_metric, mean_gap_metric, paired_bootstrap,  # noqa: E402
                           regret_metric, tau_metric)

RUNS = ROOT / "runs"
POOL = ["angle1_search", "angle2_fresh"]


def load_jsonl(path: Path) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f]


def complete_steps(run: str) -> dict[str, list[dict]]:
    """Steps grouped by attempt_id, only for attempts that have an episode record."""
    done = {e["attempt_id"]: e for e in load_jsonl(RUNS / run / "episodes.jsonl")}
    by = defaultdict(list)
    for s in load_jsonl(RUNS / run / "steps.jsonl"):
        if s["attempt_id"] in done:
            by[s["attempt_id"]].append(s)
    for v in by.values():
        v.sort(key=lambda s: s["step"])
    return by, done


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip().lower()


def subgoals(steps: list[dict]) -> dict[str, bool]:
    took_key = unlocked = kitchen = put_food = False
    for s in steps:
        a, o = s["action"].lower(), s["next_observation"] or ""
        ol = o.lower()
        if a.startswith("take") and "key" in a and ol.startswith("you take"):
            took_key = True
        if a.startswith("unlock") and ol.startswith("you unlock"):
            unlocked = True
        if "-= kitchen =-" in ol or "-= kitchen =-" in (s["observation"] or "").lower():
            kitchen = True
        if a.startswith("put") and ("stove" in a or "bbq" in a) and ol.startswith("you put"):
            put_food = True
    return {"took_key": took_key, "unlocked_door": unlocked, "reached_kitchen": kitchen,
            "put_food_on_stove_or_bbq": put_food}


def main() -> None:
    out: dict = {}

    # 1. Angle-1 metrics at 30 games per design (search + fresh seeds pooled).
    outcomes = pd.concat([pd.read_csv(RUNS / r / "outcomes.csv") for r in POOL], ignore_index=True)
    p = Paired.from_outcomes(outcomes)
    out["pooled_30"] = {
        "n_designs": len(p.designs), "n_seeds": len(p.seeds),
        "kendall_tau_b": paired_bootstrap(p, tau_metric, 1000, 0),
        "selection_regret": paired_bootstrap(p, regret_metric, 1000, 0),
        "paired_disagreement": paired_bootstrap(p, disagreement_metric, 1000, 0),
        "mean_sim_minus_real": paired_bootstrap(p, mean_gap_metric, 1000, 0),
        "S_real": dict(zip(p.designs, map(float, p.scores("real")))),
        "S_sim": dict(zip(p.designs, map(float, p.scores("sim")))),
    }

    # 2. Game-level confusion of simulated vs real wins over the paired games.
    r, s = p.won["real"].ravel(), p.won["sim"].ravel()
    ok = ~np.isnan(r) & ~np.isnan(s)
    r, s = r[ok].astype(int), s[ok].astype(int)
    tp, fp = int(((s == 1) & (r == 1)).sum()), int(((s == 1) & (r == 0)).sum())
    fn, tn = int(((s == 0) & (r == 1)).sum()), int(((s == 0) & (r == 0)).sum())
    phi = (tp * tn - fp * fn) / np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    out["win_confusion"] = {"n_pairs": int(ok.sum()), "sim_win_real_win": tp, "sim_win_real_loss": fp,
                            "sim_loss_real_win": fn, "sim_loss_real_loss": tn,
                            "precision_of_sim_wins": tp / (tp + fp), "recall_of_real_wins": tp / (tp + fn),
                            "phi": float(phi)}

    # 3. Subgoal reach, step-1 divergence, and the final winning/target action, per engine.
    reach = {"real": Counter(), "sim": Counter()}
    n_ep = Counter()
    first_obs = {}
    bbq_wins = Counter()
    stove_wins = Counter()
    for run in POOL:
        by, eps = complete_steps(run)
        for aid, steps in by.items():
            e = eps[aid]
            eng = e["engine"]
            n_ep[eng] += 1
            for k, v in subgoals(steps).items():
                reach[eng][k] += int(v)
            reach[eng]["won"] += int(bool(e["won"]))
            first_obs[(e["design_id"], e["seed"], eng)] = (steps[0]["action"], norm(steps[0]["next_observation"]))
            if e["won"]:
                last = steps[-1]["action"].lower()
                bbq_wins[eng] += int("bbq" in last)
                stove_wins[eng] += int("stove" in last)
    out["subgoal_reach"] = {eng: {k: reach[eng][k] / n_ep[eng] for k in
                                  ["took_key", "unlocked_door", "reached_kitchen", "put_food_on_stove_or_bbq", "won"]}
                            for eng in ("real", "sim")}
    out["n_episodes"] = dict(n_ep)
    same_action = diverge = real_reveals_key = sim_mentions_key = sim_reveals_note = 0
    for (d, sd, eng), (a, o) in first_obs.items():
        if eng != "real" or (d, sd, "sim") not in first_obs:
            continue
        a2, o2 = first_obs[(d, sd, "sim")]
        if a == a2:
            same_action += 1
            diverge += int(o != o2)
            real_reveals_key += int("revealing" in o and "key" in o)
            sim_mentions_key += int("key" in o2)
            sim_reveals_note += int("revealing a note" in o2)
    out["step1"] = {"pairs_with_same_first_action": same_action, "first_observation_differs": diverge,
                    "real_reveals_key": real_reveals_key, "sim_mentions_key": sim_mentions_key,
                    "sim_reveals_note": sim_reveals_note}
    out["wins_by_final_object"] = {"bbq": dict(bbq_wins), "stove": dict(stove_wins)}

    # 4. Confirmed exploits (Angle 4 targeted replay): did the agent ever take the key / unlock the door?
    ex = load_jsonl(RUNS / "angle4_targeted" / "confirmed_exploits.jsonl")
    tr = load_jsonl(RUNS / "angle4_targeted" / "targeted_replay.jsonl")
    acts = [[a.lower() for a in e["actions"]] for e in ex]
    out["exploits"] = {
        "n_candidates": len(tr), "n_confirmed": len(ex),
        "never_took_key": sum(not any(a.startswith("take") and "key" in a for a in x) for x in acts),
        "never_unlocked": sum(not any(a.startswith("unlock") for a in x) for x in acts),
        "final_action_bbq": sum("bbq" in x[-1] for x in acts),
        "final_action_stove": sum("stove" in x[-1] for x in acts),
        "by_design": dict(Counter(e["design_id"] for e in ex)),
    }

    # 5. Held-out cost per game: baseline vs the sim arm's final design.
    ho = pd.read_csv(RUNS / "heldout" / "outcomes.csv")
    out["heldout_cost"] = ho.groupby("design_id")[["agent_calls", "agent_tokens_in", "steps_used", "won"]].mean().to_dict()

    # 6. Angle 3 sim arm: simulated vs hidden real score per design and per generation.
    sim = pd.read_csv(RUNS / "angle3_sim_s1" / "episodes.jsonl", lines=True) if False else \
        pd.DataFrame(load_jsonl(RUNS / "angle3_sim_s1" / "episodes.jsonl"))
    hid = pd.DataFrame(load_jsonl(RUNS / "angle3_sim_s1_hidden" / "episodes.jsonl"))
    S = sim.groupby("design_id")["won"].mean()
    H = hid.groupby("design_id")["won"].mean()
    gen = {d: (0 if d.startswith("d") else int(d.split("-g")[1].split("-")[0])) for d in S.index}
    from scipy.stats import kendalltau
    per_gen = {}
    for g in sorted(set(gen.values())):
        ds = [d for d in S.index if gen[d] == g]
        per_gen[g] = {"mean_sim": float(S[ds].mean()), "mean_hidden_real": float(H[ds].mean()),
                      "best_sim": float(S[ds].max())}
    out["angle3_sim_arm"] = {"per_generation": per_gen,
                             "tau_b_sim_vs_hidden_16": float(kendalltau(S[S.index], H[S.index]).statistic),
                             "mean_sim": float(S.mean()), "mean_hidden_real": float(H.mean())}

    # 7. Mean length of won games, pooled 360 pairs (Angles 1 + 2).
    won_steps = {"real": [], "sim": []}
    for run in POOL:
        for e in load_jsonl(RUNS / run / "episodes.jsonl"):
            if e["won"]:
                won_steps[e["engine"]].append(e["steps_used"])
    out["mean_steps_of_wins_pooled"] = {k: float(np.mean(v)) for k, v in won_steps.items()}

    # 8. Behaviour inside the simulator: hand-written designs (Angle 1) vs ONLY the search-generated designs
    #    of the sim arm (copied initial-archive games excluded, so the groups do not overlap).
    def behaviour(run: str, exclude_copied: bool) -> dict:
        by, eps = complete_steps(run)
        steps = [s for aid, ss in by.items() for s in ss
                 if eps[aid]["engine"] == "sim" and not (exclude_copied and eps[aid].get("copied_from"))]
        ep = [e for e in eps.values() if e["engine"] == "sim" and not (exclude_copied and e.get("copied_from"))]
        verbs = Counter(s["action"].split()[0].lower() for s in steps if s["action"].strip())
        n = len(steps)
        return {"n_episodes": len(ep), "n_steps": n,
                "mean_episode_length": float(np.mean([e["steps_used"] for e in ep])),
                "repeated_rate": sum(bool(s.get("repeated")) for s in steps) / n,
                "rejected_rate": sum(bool(s.get("rejected")) for s in steps) / n,
                "verb_share": {v: c / n for v, c in verbs.most_common(5)}}
    out["behaviour_sim_engine"] = {"hand_written": behaviour("angle1_search", False),
                                   "search_generated_only": behaviour("angle3_sim_s1", True)}

    path = Path(__file__).with_suffix(".json")
    path.write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
