"""Angle 1 (RQ1, Member A): fixed-pool ranking.

Every design in --designs is played on every seed of --split in each engine (same
seeds for both). Writes runs/<run_id>/{manifest.json, steps.jsonl, episodes.jsonl}
and the derived outcomes.csv / design_summary.csv / design_scores.csv for Member B.
Resumable: (design, seed, engine) triples already logged are skipped.

Plug-ins (loaded by import path "package.module:attr"):
  --agent   callable(design: dict) -> Agent         (Member C, e.g. agent.llm_agent:make_agent)
            or the built-in "scripted-walkthrough"  (oracle, SMOKE TESTS ONLY)
  --twm-env callable(step_budget: int) -> Env       (Member D, e.g. env.twm_env:TWMEnv)

Examples:
  uv run python scripts/run_angle1.py --split dev --engines real --agent scripted-walkthrough --run-id smoke_real
  uv run python scripts/run_angle1.py --agent agent.llm_agent:make_agent --twm-env env.twm_env:TWMEnv \\
      --agent-model gemma4:12b --run-id angle1_search
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.designs import load_designs  # noqa: E402
from agent.scripted import walkthrough_agent  # noqa: E402
from env.common import GAMES_DIR, RUNS_DIR, load_constants, load_seeds, seeds_file_hash  # noqa: E402
from env.real_env import RealEnv  # noqa: E402
from runner.episode import run_episode  # noqa: E402
from runner.logger import RunLogger  # noqa: E402
from runner.tables import build_tables, unpaired_seeds  # noqa: E402

DEFAULT_TWM = "X1AOX1A/WorldModel-Textworld-Qwen2.5-7B"


def load_object(spec: str):
    module, _, attr = spec.partition(":")
    if not attr:
        raise SystemExit(f"plug-in spec must look like 'package.module:attr', got {spec!r}")
    obj = importlib.import_module(module)
    for part in attr.split("."):
        obj = getattr(obj, part)
    return obj


def designs_hash(designs: list[dict]) -> str:
    blob = json.dumps(designs, sort_keys=True).encode()
    return "sha1:" + hashlib.sha1(blob).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--designs", type=Path, default=Path("configs/designs/angle1"))
    ap.add_argument("--split", default="search")
    ap.add_argument("--limit-seeds", type=int, default=None, help="use only the first N seeds (debugging)")
    ap.add_argument("--engines", default="real,sim", help="comma list from {real, sim}")
    ap.add_argument("--agent", required=True, help="'scripted-walkthrough' or 'module:callable'")
    ap.add_argument("--twm-env", default=None, help="'module:callable' building Member D's TWMEnv")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--games-dir", type=Path, default=GAMES_DIR)
    ap.add_argument("--agent-model", default=None, help="recorded in the manifest, e.g. gemma4:12b")
    ap.add_argument("--twm-model", default=DEFAULT_TWM)
    ap.add_argument("--dtype", default=None, help="e.g. bf16 (manifest only)")
    ap.add_argument("--serving-stack", default=None, help="e.g. 'vLLM 0.x' (manifest only)")
    ap.add_argument("--gpu-type", default=None, help="e.g. A40 (manifest only)")
    args = ap.parse_args()

    consts = load_constants()
    budget = consts["step_budget"]
    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    if not set(engines) <= {"real", "sim"} or not engines:
        raise SystemExit(f"--engines must be a comma list from real,sim; got {args.engines!r}")
    if "sim" in engines and not args.twm_env:
        raise SystemExit("engine 'sim' needs --twm-env module:callable (Member D's TWMEnv). "
                         "Use --engines real until it exists.")

    designs = load_designs(args.designs)
    seeds = load_seeds()[args.split]
    if args.limit_seeds:
        seeds = seeds[: args.limit_seeds]
    missing = [s for s in seeds if not (args.games_dir / f"{s}.z8").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} games missing (e.g. {missing[:3]}). Run: "
                         f"uv run python scripts/generate_games.py --split {args.split}")

    oracle = args.agent == "scripted-walkthrough"
    if oracle:
        print("WARNING: scripted-walkthrough is an oracle agent for smoke tests; its scores are meaningless.")
        make_agent = lambda design, seed: walkthrough_agent(args.games_dir, seed)  # noqa: E731
    else:
        factory = load_object(args.agent)
        make_agent = lambda design, seed: factory(design)  # noqa: E731  (seed is NOT given to real agents)

    envs = {}
    if "real" in engines:
        envs["real"] = RealEnv(args.games_dir, step_budget=budget)
    if "sim" in engines:
        envs["sim"] = load_object(args.twm_env)(step_budget=budget)

    run_id = args.run_id or f"angle1_{args.split}"
    logger = RunLogger(RUNS_DIR / run_id)
    logger.start({
        "run_id": run_id,
        "angle": 1,
        "arm": None,
        "search_seed": None,
        "agent": args.agent,
        "agent_model": "oracle-walkthrough" if oracle else args.agent_model,
        "twm_env": args.twm_env,
        "twm_model": args.twm_model if "sim" in engines else None,
        "meta_model": None,
        "dtype": args.dtype,
        "serving_stack": args.serving_stack,
        "gpu_type": args.gpu_type,
        "temperature": consts["temperature"],
        "step_budget": budget,
        "history_window": consts["history_window"],
        "seeds_file_hash": seeds_file_hash(),
        "split": args.split,
        "seeds": seeds,
        "engines": engines,
        "design_ids": [d["id"] for d in designs],
        "designs_hash": designs_hash(designs),
    })

    done = logger.completed()
    todo = [(d, s, e) for d in designs for s in seeds for e in engines if (d["id"], s, e) not in done]
    print(f"run {run_id}: {len(designs)} designs x {len(seeds)} seeds x {engines} "
          f"-> {len(todo)} episodes to play ({len(done)} already logged)")

    t0 = time.perf_counter()
    for i, (design, seed, engine) in enumerate(todo, 1):
        rec = run_episode(envs[engine], make_agent(design, seed), run_id=run_id, design_id=design["id"],
                          seed=seed, split=args.split, logger=logger)
        print(f"[{i}/{len(todo)}] {design['id']} seed={seed} {engine}: won={rec['won']} "
              f"end={rec['end_reason']} steps={rec['steps_used']} ({rec['wall_clock_s']:.2f}s)")
    for env in envs.values():
        getattr(env, "close", lambda: None)()

    tables = build_tables(logger.run_dir)
    logger.finish(n_episodes=len(tables["outcomes"]), session_seconds=round(time.perf_counter() - t0, 1))
    unpaired = unpaired_seeds(tables["outcomes"])
    if len(engines) > 1 and not unpaired.empty:
        print(f"WARNING: {len(unpaired)} (design, seed) pairs were played in only one engine")
    print(tables["scores"].to_string(index=False))
    print(f"tables written to {logger.run_dir}/(outcomes|design_summary|design_scores).csv")


if __name__ == "__main__":
    main()
