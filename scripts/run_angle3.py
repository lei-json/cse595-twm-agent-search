"""Angle 3 (RQ3): ADAS-style archive search, one arm x one search seed per call.

  uv run python scripts/run_angle3.py --arm real   --search-seed 1
  uv run python scripts/run_angle3.py --arm sim    --search-seed 1      # + hidden real scoring
  uv run python scripts/run_angle3.py --arm random --search-seed 1
  # offline smoke test (no LLMs): oracle agent + oracle TWM, random proposals stand in for the meta-agent
  uv run python scripts/run_angle3.py --arm sim --search-seed 1 --split dev --limit-seeds 3 --generations 2 \\
      --agent noisy-walkthrough --twm oracle --meta random --run-id zz_angle3

Outputs runs/angle3_<arm>_s<seed>/ (archive_gen*.json, proposals_gen*.json, meta_log.jsonl,
final_design.json, episodes) and, for the sim arm, runs/angle3_sim_s<seed>_hidden/ with the real
scores the search never sees. Then: plot_figure3.py, and the held-out test via run_eval.py.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.designs import load_designs  # noqa: E402
from env.common import CONFIGS_DIR, RUNS_DIR, load_seeds  # noqa: E402
from runner.cli import Models, add_model_args, designs_hash  # noqa: E402
from runner.logger import RunLogger  # noqa: E402
from search.loop import EpisodeScorer, Search  # noqa: E402
from search.meta import MetaProposer  # noqa: E402
from search.space import RandomProposer  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", required=True, choices=["real", "sim", "random"])
    ap.add_argument("--search-seed", type=int, required=True)
    ap.add_argument("--generations", type=int, default=5)
    ap.add_argument("--per-gen", type=int, default=4)
    ap.add_argument("--split", default="search")
    ap.add_argument("--limit-seeds", type=int, default=None)
    ap.add_argument("--initial", nargs="+", default=["d01", "d03", "d06", "d09"],
                    help="initial archive: the ReAct baseline + 3 of A's designs (same for every arm)")
    ap.add_argument("--random-scorer", default="real", choices=["real", "sim"], help="scorer for the random arm")
    ap.add_argument("--meta", default="llm", choices=["llm", "random"], help="'random' = smoke tests only")
    ap.add_argument("--meta-model", default=None)
    ap.add_argument("--meta-base-url", default=None)
    ap.add_argument("--meta-temperature", type=float, default=0.7)
    ap.add_argument("--run-id", default=None)
    add_model_args(ap)
    args = ap.parse_args()

    models = Models(args)
    seeds = load_seeds()[args.split][: args.limit_seeds]
    pool = {d["id"]: d for d in load_designs(CONFIGS_DIR / "designs" / "angle1")}
    initial = [pool[i] for i in args.initial]
    run_id = args.run_id or f"angle3_{args.arm}_s{args.search_seed}"
    scorer_engine = {"real": "real", "sim": "sim", "random": args.random_scorer}[args.arm]

    logger = RunLogger(RUNS_DIR / run_id)
    meta_llm = None
    if args.arm != "random" and args.meta == "llm":
        from llm.client import build_llm

        meta_llm = build_llm("META", args.meta_model, args.meta_base_url, temperature=args.meta_temperature)
    manifest = models.manifest([scorer_engine], split=args.split, seeds=seeds, arm=args.arm,
                               search_seed=args.search_seed, initial_design_ids=args.initial,
                               designs_hash=designs_hash(initial), generations=args.generations,
                               per_gen=args.per_gen)
    manifest.update(run_id=run_id, angle=3, meta_model=meta_llm.model if meta_llm else f"none ({args.meta})",
                    meta_temperature=args.meta_temperature if meta_llm else None)
    logger.start(manifest)

    agent_factory = models.agent_factory()
    scorer = EpisodeScorer(models.env(scorer_engine), agent_factory, logger, seeds, args.split)
    hidden = None
    if args.arm == "sim":
        hidden_logger = RunLogger(RUNS_DIR / f"{run_id}_hidden")
        hidden_logger.start({**manifest, "run_id": f"{run_id}_hidden", "engines": ["real"],
                             "hidden_real_scores_for": run_id})
        hidden = EpisodeScorer(models.env("real"), agent_factory, hidden_logger, seeds, args.split)

    rng = random.Random(args.search_seed)
    if args.arm == "random" or args.meta == "random":
        proposer = RandomProposer(rng)
    else:
        meta_log = logger.run_dir / "meta_log.jsonl"

        def log_meta(rec: dict) -> None:
            with meta_log.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        proposer = MetaProposer(meta_llm, args.search_seed, args.meta_temperature, log=log_meta)

    t0 = time.perf_counter()
    result = Search(args.arm, args.search_seed, proposer, scorer, logger.run_dir, args.generations, args.per_gen,
                    hidden_scorer=hidden).run(initial)
    logger.finish(n_designs=len(result["archive"]), final_design=result["final"]["design"]["id"],
                  final_score=result["final"]["score"], session_seconds=round(time.perf_counter() - t0, 1))
    if hidden is not None:
        hidden_logger.finish()
    print(f"final design ({args.arm} arm, seed {args.search_seed}): {result['final']['design']} "
          f"score={result['final']['score']:.3f}")
    print(f"wrote {logger.run_dir}/final_design.json")


if __name__ == "__main__":
    main()
