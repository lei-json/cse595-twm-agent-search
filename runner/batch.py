"""Score a set of designs on a set of seeds in one or more engines (shared by every angle)."""

from __future__ import annotations

from typing import Callable

from runner.episode import run_episode
from runner.logger import RunLogger


def evaluate(designs: list[dict], seeds: list[int], engines: list[str], envs: dict, agent_factory: Callable,
             logger: RunLogger, split: str, log: Callable[[str], None] = print) -> list[dict]:
    """Play every (design, seed, engine) triple not already in the logger's episodes.jsonl.
    Returns the new episode records."""
    done = logger.completed()
    todo = [(d, s, e) for d in designs for s in seeds for e in engines if (d["id"], int(s), e) not in done]
    log(f"{logger.run_dir.name}: {len(designs)} designs x {len(seeds)} seeds x {engines} "
        f"-> {len(todo)} episodes to play ({len(done)} already logged)")
    run_id = logger.run_dir.name
    out = []
    for i, (design, seed, engine) in enumerate(todo, 1):
        rec = run_episode(envs[engine], agent_factory(design, seed), run_id=run_id, design_id=design["id"],
                          seed=seed, split=split, logger=logger)
        out.append(rec)
        log(f"[{i}/{len(todo)}] {design['id']} seed={seed} {engine}: won={rec['won']} end={rec['end_reason']} "
            f"steps={rec['steps_used']} ({rec['wall_clock_s']:.1f}s)")
    return out


def success_rate(records: list[dict], design_id: str, engine: str, seeds: list[int] | None = None) -> float:
    rows = [r for r in records if r["design_id"] == design_id and r["engine"] == engine
            and (seeds is None or int(r["seed"]) in set(seeds))]
    if not rows:
        raise ValueError(f"no episodes for {design_id} in {engine}")
    return sum(bool(r["won"]) for r in rows) / len(rows)
