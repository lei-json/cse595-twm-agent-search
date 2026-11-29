"""Angle 4 (RQ4): failure and shift analysis. Three subcommands, all reading existing run logs.

replay     teacher-forced replay of REAL trajectories through the TWM, every wrong step labelled into
           the four error bins; writes runs/<out>/replay_steps.jsonl, replay_summary.csv and
           handcheck_sample.csv (a random sample to hand-check the rules)
behaviour  verb frequencies, game length, repeated- and rejected-action rates per group of runs,
           plus a bar chart (hand-written vs search designs)
targeted   for (design, seed) pairs won in sim but lost in real, replay the sim action sequence in both
           engines; an exploit is claimed only if the gap reappears (confirmed_exploits.jsonl)

  uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search
  uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1,angle3_sim_s2
  uv run python scripts/run_angle4.py targeted --run angle3_sim_s1 --real-run angle3_sim_s1_hidden
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analysis.behaviour import features, load_group, read_jsonl  # noqa: E402
from analysis.bins import BINS, DEFAULT_DRIFT_STEP, entity_names, label_step  # noqa: E402
from analysis.replay import targeted_replay, teacher_forced  # noqa: E402
from env.common import GAMES_DIR, ROOT, RUNS_DIR, load_constants  # noqa: E402
from env.games import game_path  # noqa: E402
from runner.logger import RunLogger  # noqa: E402


def twm_llm(args):
    if args.twm == "oracle":
        from llm.oracle_twm import OracleTWM

        return OracleTWM(args.games_dir)
    from env.twm_env import TWM_MAX_TOKENS
    from llm.client import build_llm

    return build_llm("TWM", args.twm_model, args.twm_base_url, temperature=0, max_tokens=TWM_MAX_TOKENS)


def trajectories(run_ids: list[str], engine: str) -> list[dict]:
    """One entry per finished episode: design, seed, actions, won."""
    out = []
    for r in run_ids:
        steps, eps = load_group([RUNS_DIR / r], engine)
        for _, ep in eps.iterrows():
            s = steps[steps["attempt_id"] == ep["attempt_id"]].sort_values("step")
            out.append({"run": r, "design_id": ep["design_id"], "seed": int(ep["seed"]), "won": bool(ep["won"]),
                        "actions": s["action"].tolist()})
    return out


# -- replay ------------------------------------------------------------------------------------

def cmd_replay(args) -> None:
    if args.designs:
        designs = args.designs
    elif args.top_gap:
        scores = pd.read_csv(RUNS_DIR / args.gap_run / "design_scores.csv")
        scores["gap"] = scores["S_sim"] - scores["S_real"]
        designs = scores.sort_values("gap", ascending=False)["design_id"].head(args.top_gap).tolist()
    else:
        raise SystemExit("give --designs or --top-gap with --gap-run")
    trajs = [t for t in trajectories(args.runs, "real") if t["design_id"] in designs]
    rng = random.Random(args.seed)
    picked = []
    for d in designs:
        ts = [t for t in trajs if t["design_id"] == d]
        rng.shuffle(ts)
        picked += ts[: args.max_episodes_per_design]
    print(f"replaying {len(picked)} real trajectories of {designs}")

    llm = twm_llm(args)
    logger = RunLogger(RUNS_DIR / args.out)
    logger.start({"run_id": args.out, "angle": 4, "analysis": "teacher_forced_replay", "source_runs": args.runs,
                  "designs": designs, "twm_model": getattr(llm, "model", args.twm), "drift_step": args.drift_step})
    entity_cache = {seed: entity_names(game_path(args.games_dir, seed)) for seed in {t["seed"] for t in picked}}

    def replay_one(t: dict) -> list[dict]:
        recs = teacher_forced(llm, args.games_dir, t["seed"], t["actions"])
        for rec in recs:
            rec.update(source_run=t["run"], design_id=t["design_id"], seed=t["seed"],
                       bins=label_step(rec, entity_cache[t["seed"]], args.drift_step))
        return recs

    rows = []
    with ThreadPoolExecutor(max(1, args.workers)) as ex:  # results come back in input order
        for i, (t, recs) in enumerate(zip(picked, ex.map(replay_one, picked)), 1):
            rows += recs
            print(f"[{i}/{len(picked)}] {t['design_id']} seed={t['seed']}")
    path = logger.run_dir / "replay_steps.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

    df = pd.DataFrame(rows)
    df["won_label_ok"] = df["twm_won"] == df["real_won"]
    summary = df.groupby("design_id").agg(n_steps=("step", "size"), step_accuracy=("correct", "mean"),
                                          won_label_accuracy=("won_label_ok", "mean"))
    for b in BINS:
        summary[b] = df.groupby("design_id")["bins"].apply(lambda col, b=b: sum(b in x for x in col))
    summary.reset_index().to_csv(logger.run_dir / "replay_summary.csv", index=False)
    wrong = df[~df["correct"]]
    sample = wrong.sample(min(args.handcheck, len(wrong)), random_state=args.seed) if len(wrong) else wrong
    sample.assign(rule_bins=sample["bins"].map(";".join), hand_label="")[
        ["design_id", "seed", "step", "action", "real_obs", "twm_obs", "real_won", "twm_won", "rule_bins", "hand_label"]
    ].to_csv(logger.run_dir / "handcheck_sample.csv", index=False)
    logger.finish(n_steps=len(df), n_wrong=int(len(wrong)))
    print(summary.to_string())
    print(f"wrote {path}, replay_summary.csv, handcheck_sample.csv")


# -- behaviour ------------------------------------------------------------------------------------

def cmd_behaviour(args) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    groups = {}
    for g in args.group:
        name, _, runs = g.partition("=")
        steps, eps = load_group([RUNS_DIR / r for r in runs.split(",")], args.engine)
        groups[name] = features(steps, eps)
    verbs = sorted({v for f in groups.values() for v in f["verb_freq"]},
                   key=lambda v: -max(f["verb_freq"].get(v, 0) for f in groups.values()))[: args.top_verbs]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [2, 1]})
    width = 0.8 / len(groups)
    for i, (name, f) in enumerate(groups.items()):
        ax1.bar([x + i * width for x in range(len(verbs))], [f["verb_freq"].get(v, 0) for v in verbs], width,
                label=name)
        rates = [f["repeated_action_rate"], f["rejected_action_rate"]]
        ax2.bar([x + i * width for x in range(2)], rates, width, label=name)
    ax1.set_xticks([x + 0.4 - width / 2 for x in range(len(verbs))], verbs, rotation=30)
    ax1.set_ylabel("share of actions")
    ax1.set_title(f"verb frequencies ({args.engine or 'all'} engine)")
    ax2.set_xticks([x + 0.4 - width / 2 for x in range(2)], ["repeated", "rejected"])
    ax2.set_title("action rates")
    ax1.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(args.out.with_suffix(f".{ext}"), dpi=200)
    args.out.with_suffix(".json").write_text(json.dumps(groups, indent=2) + "\n")
    for name, f in groups.items():
        print(f"{name}: episodes={f['n_episodes']} length={f['mean_game_length']:.2f} "
              f"repeated={f['repeated_action_rate']:.3f} rejected={f['rejected_action_rate']:.3f}")
    print(f"saved {args.out}.png/.json")


# -- targeted replay ---------------------------------------------------------------------------------

def cmd_targeted(args) -> None:
    sim = {(t["design_id"], t["seed"]): t for t in trajectories([args.run], "sim")}
    real_eps = read_jsonl(RUNS_DIR / (args.real_run or args.run) / "episodes.jsonl")
    real_eps = real_eps[real_eps["engine"] == "real"]
    real_won = {(r.design_id, int(r.seed)): bool(r.won) for r in real_eps.itertuples()}
    cands = [t for k, t in sim.items() if t["won"] and real_won.get(k) is False][: args.limit]
    print(f"{len(cands)} candidate (design, seed) pairs won in sim but lost in real")
    llm = twm_llm(args)
    budget = load_constants()["step_budget"]
    out = RUNS_DIR / args.out
    out.mkdir(parents=True, exist_ok=True)
    confirmed = 0
    with (out / "targeted_replay.jsonl").open("w") as f, (out / "confirmed_exploits.jsonl").open("w") as fc, \
            ThreadPoolExecutor(max(1, args.workers)) as ex:
        results = ex.map(lambda t: targeted_replay(llm, args.games_dir, t["seed"], t["actions"], budget), cands)
        for t, res in zip(cands, results):  # in input order
            rec = {"source_run": args.run, "design_id": t["design_id"], "seed": t["seed"], "actions": t["actions"], **res}
            f.write(json.dumps(rec) + "\n")
            if res["gap_reproduced"]:
                confirmed += 1
                fc.write(json.dumps(rec) + "\n")
            print(f"{t['design_id']} seed={t['seed']}: sim_won={res['sim']['won']} real_won={res['real']['won']} "
                  f"-> {'EXPLOIT CONFIRMED' if res['gap_reproduced'] else 'not reproduced'}")
    print(f"{confirmed}/{len(cands)} confirmed; wrote {out}/confirmed_exploits.jsonl")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def twm_args(p):
        p.add_argument("--twm", default="twm", choices=["twm", "oracle"])
        p.add_argument("--twm-model", default=None)
        p.add_argument("--twm-base-url", default=None)
        p.add_argument("--games-dir", type=Path, default=GAMES_DIR)
        p.add_argument("--workers", type=int, default=1, help="trajectories replayed at the same time")

    p = sub.add_parser("replay")
    p.add_argument("--runs", nargs="+", required=True, help="runs holding REAL trajectories")
    p.add_argument("--designs", nargs="+")
    p.add_argument("--top-gap", type=int, help="replay the K designs with the largest S_sim - S_real")
    p.add_argument("--gap-run", help="run whose design_scores.csv defines the gap")
    p.add_argument("--max-episodes-per-design", type=int, default=30)
    p.add_argument("--drift-step", type=int, default=DEFAULT_DRIFT_STEP)
    p.add_argument("--handcheck", type=int, default=40)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="angle4_replay")
    twm_args(p)

    p = sub.add_parser("behaviour")
    p.add_argument("--group", action="append", required=True, help="NAME=run1,run2 (repeatable)")
    p.add_argument("--engine", default="sim", help="sim | real | '' for both")
    p.add_argument("--top-verbs", type=int, default=10)
    p.add_argument("--out", type=Path, default=ROOT / "figures" / "angle4_behaviour")

    p = sub.add_parser("targeted")
    p.add_argument("--run", required=True, help="run with SIM episodes")
    p.add_argument("--real-run", default=None, help="run with the same designs' REAL episodes (default: --run)")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--out", default="angle4_targeted")
    twm_args(p)

    args = ap.parse_args()
    {"replay": cmd_replay, "behaviour": cmd_behaviour, "targeted": cmd_targeted}[args.cmd](args)


if __name__ == "__main__":
    main()
