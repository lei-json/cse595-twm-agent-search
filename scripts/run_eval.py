"""Score designs on a seed split in the real engine and/or the TWM (used by Angles 1, 2 and the held-out tests).

Writes runs/<run_id>/{manifest.json, steps.jsonl, episodes.jsonl} and the derived
outcomes.csv / design_summary.csv / design_scores.csv. Resumable: (design, seed, engine)
triples already logged are skipped; frozen manifest fields must not change on resume.

  # Angle 1: A's 12 designs x 30 search seeds x both engines
  uv run python scripts/run_eval.py --angle 1 --designs configs/designs/angle1 --split search --engines real,sim --run-id angle1_search
  # Angle 2: the 12 extra designs in the TWM on search seeds; all 24 in both engines on fresh seeds
  uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle2 --split search --engines sim --run-id angle2_search_extra
  uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 configs/designs/angle2 --split fresh --engines real,sim --run-id angle2_fresh
  # Held-out test: each arm's final design + ReAct baseline, real engine, >= 100 test seeds
  uv run python scripts/run_eval.py --angle heldout --designs configs/designs/angle1/d01.json runs/angle3_*_s1/final_design.json --split test --engines real --run-id heldout
  # offline smoke test, no LLMs at all
  uv run python scripts/run_eval.py --split dev --engines real,sim --agent noisy-walkthrough --twm oracle --run-id smoke
Add --workers N to play N games at the same time (values per run: docs/GPU_SETUP.md step 7).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.designs import DesignError, load_design, load_designs, module_key  # noqa: E402
from env.common import RUNS_DIR, load_seeds  # noqa: E402
from runner.batch import evaluate  # noqa: E402
from runner.cli import SMOKE_AGENTS, Models, add_model_args, designs_hash, session_stats  # noqa: E402
from runner.logger import RunLogger  # noqa: E402
from runner.tables import build_tables, unpaired_seeds  # noqa: E402


def collect_designs(paths: list[Path]) -> list[dict]:
    designs: list[dict] = []
    for p in paths:
        designs += load_designs(p) if p.is_dir() else [load_design(p, require_name_match=False)]
    unique: dict[str, dict] = {}
    for d in designs:  # e.g. an Angle-3 arm whose final design IS the baseline d01
        if d["id"] in unique and unique[d["id"]] != d:
            raise DesignError(f"design id {d['id']} appears twice with different contents")
        if d["id"] in unique:
            print(f"note: design {d['id']} given more than once; evaluating it once")
        unique.setdefault(d["id"], d)
    designs = list(unique.values())
    if len({module_key(d) for d in designs}) != len(designs):
        print("WARNING: some designs are identical apart from their id")
    return designs


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--angle", default="1", help="1 | 2 | 3 | heldout | pilot (manifest grouping)")
    ap.add_argument("--designs", type=Path, nargs="+", default=[Path("configs/designs/angle1")],
                    help="design directories and/or JSON files")
    ap.add_argument("--split", default="search")
    ap.add_argument("--limit-seeds", type=int, default=None, help="use only the first N seeds (debugging)")
    ap.add_argument("--engines", default="real,sim", help="comma list from {real, sim}")
    ap.add_argument("--run-id", default=None)
    add_model_args(ap)
    return ap


def main(argv: list[str] | None = None, defaults: dict | None = None) -> Path:
    ap = build_parser()
    if defaults:
        ap.set_defaults(**defaults)
    args = ap.parse_args(argv)
    models = Models(args)

    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    if not engines or not set(engines) <= {"real", "sim"}:
        raise SystemExit(f"--engines must be a comma list from real,sim; got {args.engines!r}")
    designs = collect_designs(args.designs)
    seeds = load_seeds()[args.split]
    if args.limit_seeds:
        seeds = seeds[: args.limit_seeds]
    missing = [s for s in seeds if not (args.games_dir / f"{s}.z8").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} games missing (e.g. {missing[:3]}). Run: "
                         f"uv run python scripts/generate_games.py --split {args.split}")
    if args.agent in SMOKE_AGENTS or args.twm == "oracle":
        print("WARNING: oracle agent/simulator in use: SMOKE TEST ONLY, the numbers mean nothing.")

    run_id = args.run_id or f"angle{args.angle}_{args.split}"
    logger = RunLogger(RUNS_DIR / run_id)
    logger.start({"run_id": run_id, "angle": args.angle, "arm": None, "search_seed": None,
                  **models.manifest(engines, split=args.split, seeds=seeds,
                                    design_ids=[d["id"] for d in designs], designs_hash=designs_hash(designs))})
    t0 = time.perf_counter()
    new = evaluate(designs, seeds, engines, models.env, models.agent_factory(), logger, args.split,
                   workers=args.workers)
    session_s = time.perf_counter() - t0

    tables = build_tables(logger.run_dir)
    logger.finish(n_episodes=len(tables["outcomes"]), **session_stats(len(new), session_s, args.workers))
    if len(engines) > 1 and not unpaired_seeds(tables["outcomes"]).empty:
        print("WARNING: some (design, seed) pairs were played in only one engine")
    print(tables["scores"].to_string(index=False))
    print(f"tables written to {logger.run_dir}")
    return logger.run_dir


if __name__ == "__main__":
    main()
