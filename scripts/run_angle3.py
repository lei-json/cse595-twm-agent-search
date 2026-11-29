"""Angle 3 (RQ3): ADAS-style archive search, one arm x one search seed per call.

  uv run python scripts/run_angle3.py --arm real   --search-seed 1
  uv run python scripts/run_angle3.py --arm sim    --search-seed 1      # + hidden real scoring
  uv run python scripts/run_angle3.py --arm random --search-seed 1
  # offline smoke test (no LLMs): oracle agent + oracle TWM, random proposals stand in for the meta-agent
  uv run python scripts/run_angle3.py --arm sim --search-seed 1 --split dev --limit-seeds 3 --generations 2 \\
      --agent noisy-walkthrough --twm oracle --meta random --run-id zz_angle3
Add --reuse-initial-from angle1_search to copy the initial designs' episodes from Angle 1 (same games, same
models) instead of replaying them; the settings must match or it refuses.
Add --workers N to play N games at the same time: a generation's designs x seeds are scored in one batch,
and the sim arm's hidden real games run alongside its simulated ones (up to 2N games in flight).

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
from runner.cli import Models, add_model_args, designs_hash, session_stats  # noqa: E402
from runner.logger import RunLogger  # noqa: E402
from search.loop import EpisodeScorer, Search  # noqa: E402
from search.meta import MetaProposer  # noqa: E402
from search.reuse import check_source, copy_episodes  # noqa: E402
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
    ap.add_argument("--reuse-initial-from", default=None, metavar="RUN",
                    help="copy the initial designs' episodes from this run (e.g. angle1_search) instead of replaying")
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
                    meta_temperature=args.meta_temperature if meta_llm else None,
                    reuse_initial_from=args.reuse_initial_from)
    src_dir = None
    if args.reuse_initial_from:  # check before anything is written
        src_dir = RUNS_DIR / args.reuse_initial_from
        if not (src_dir / "manifest.json").exists():
            raise SystemExit(f"--reuse-initial-from: {src_dir} has no manifest.json")
        src_manifest = json.loads((src_dir / "manifest.json").read_text())
        src_ids = src_manifest.get("design_ids") or []
        designs_ok = all(i in pool for i in src_ids) and \
            designs_hash([pool[i] for i in src_ids]) == src_manifest.get("designs_hash")
        check_source(src_manifest, manifest, [scorer_engine] + (["real"] if args.arm == "sim" else []),
                     designs_ok and set(args.initial) <= set(src_ids))
    logger.start(manifest)

    agent_factory = models.agent_factory()
    scorer = EpisodeScorer(scorer_engine, models.env, agent_factory, logger, seeds, args.split, workers=args.workers)
    hidden = None
    if args.arm == "sim":
        hidden_logger = RunLogger(RUNS_DIR / f"{run_id}_hidden")
        hidden_logger.start({**manifest, "run_id": f"{run_id}_hidden", "engines": ["real"],
                             "hidden_real_scores_for": run_id})
        hidden = EpisodeScorer("real", models.env, agent_factory, hidden_logger, seeds, args.split,
                               workers=args.workers)

    if src_dir is not None:
        targets = [(logger, scorer_engine)] + ([(hidden_logger, "real")] if hidden else [])
        for lg, engine in targets:
            n = copy_episodes(src_dir, lg, args.initial, seeds, engine)
            print(f"{lg.run_dir.name}: copied {n} {engine} episodes of {args.initial} from {src_dir.name}")

    rng = random.Random(args.search_seed)
    if args.arm == "random" or args.meta == "random":
        proposer = RandomProposer(rng)
    else:
        meta_log = logger.run_dir / "meta_log.jsonl"

        def log_meta(rec: dict) -> None:
            with meta_log.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        proposer = MetaProposer(meta_llm, args.search_seed, args.meta_temperature, log=log_meta)

    n_before = len(logger.read_episodes()) + (len(hidden_logger.read_episodes()) if hidden else 0)
    t0 = time.perf_counter()
    result = Search(args.arm, args.search_seed, proposer, scorer, logger.run_dir, args.generations, args.per_gen,
                    hidden_scorer=hidden, concurrent_hidden=args.workers > 1).run(initial)
    session_s = time.perf_counter() - t0
    n_new = len(logger.read_episodes()) + (len(hidden_logger.read_episodes()) if hidden else 0) - n_before
    logger.finish(n_designs=len(result["archive"]), final_design=result["final"]["design"]["id"],
                  final_score=result["final"]["score"], **session_stats(n_new, session_s, args.workers))
    if hidden is not None:
        hidden_logger.finish(played_during_session_of=run_id)
    print(f"final design ({args.arm} arm, seed {args.search_seed}): {result['final']['design']} "
          f"score={result['final']['score']:.3f}")
    print(f"wrote {logger.run_dir}/final_design.json")


if __name__ == "__main__":
    main()
