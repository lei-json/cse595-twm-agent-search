"""Archive-based search (Angle 3): G generations x K new designs, scored by the arm's scorer.

Arms (equal budget: 4 initial + G*K designs, each on the same search seeds):
  real    meta-agent proposes, real engine scores
  sim     meta-agent proposes, TWM scores; every design is ALSO played in the real engine through
          `hidden_scorer`, whose results go to a separate run directory that this code never reads
  random  no meta-agent: designs sampled uniformly from the design space, scored by the real engine

On disk (out_dir): archive_gen{g}.json after each generation, proposals_gen{g}.json (so a resumed run
re-uses the same proposals), meta_log.jsonl, final_design.json.

A generation's designs are scored together (one batch, so `--workers` can play all of their games at
once), and with `concurrent_hidden` the hidden real-engine games run at the same time as the arm's own.
The next generation is proposed only after both have finished, as before.
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from agent.designs import validate_design
from runner.batch import evaluate, stop_all
from runner.episode import EpisodeAborted
from runner.logger import RunLogger


class EpisodeScorer:
    """score(design) = success rate over `seeds` in one engine; episodes logged (resumable).

    `make_env(engine) -> Env` builds a fresh environment (one per worker thread)."""

    def __init__(self, engine: str, make_env: Callable[[str], object], agent_factory, logger: RunLogger,
                 seeds: list[int], split: str, log: Callable[[str], None] = print, workers: int = 1):
        self.engine, self.make_env, self.agent_factory, self.logger = engine, make_env, agent_factory, logger
        self.seeds, self.split, self.log, self.workers = list(seeds), split, log, workers

    def score_many(self, designs: list[dict]) -> list[float]:
        """Play every design on every seed in one batch (up to `workers` games at once)."""
        evaluate(designs, self.seeds, [self.engine], self.make_env, self.agent_factory, self.logger, self.split,
                 log=self.log, workers=self.workers)
        episodes, seeds = self.logger.read_episodes(), set(self.seeds)
        scores = []
        for d in designs:
            rows = [r for r in episodes if r["design_id"] == d["id"] and r["engine"] == self.engine
                    and int(r["seed"]) in seeds]
            scores.append(sum(bool(r["won"]) for r in rows) / len(rows))
        return scores

    def __call__(self, design: dict) -> float:
        return self.score_many([design])[0]


def score_designs(scorer, designs: list[dict]) -> list:
    """A scorer with score_many() scores the batch at once; a plain callable one design at a time."""
    if hasattr(scorer, "score_many"):
        return list(scorer.score_many(designs))
    return [scorer(d) for d in designs]


class Search:
    def __init__(self, arm: str, search_seed: int, proposer, scorer: Callable[[dict], float], out_dir: Path,
                 generations: int = 5, per_gen: int = 4, hidden_scorer: Callable[[dict], object] | None = None,
                 log: Callable[[str], None] = print, concurrent_hidden: bool = False):
        self.arm, self.search_seed = arm, search_seed
        self.proposer, self.scorer, self.hidden_scorer = proposer, scorer, hidden_scorer
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.generations, self.per_gen, self.log = generations, per_gen, log
        self.concurrent_hidden = concurrent_hidden

    def design_id(self, generation: int, k: int) -> str:
        return f"{self.arm}-s{self.search_seed}-g{generation}-{k}"

    def _score(self, designs: list[dict], generation: int) -> list[dict]:
        """Score one generation's designs with the arm's scorer (and the hidden scorer, whose results are
        deliberately discarded: the optimizer never sees real scores in the sim arm)."""
        if self.hidden_scorer is None:
            scores = score_designs(self.scorer, designs)
        elif not self.concurrent_hidden:
            scores = score_designs(self.scorer, designs)
            score_designs(self.hidden_scorer, designs)
        else:
            with ThreadPoolExecutor(1, thread_name_prefix="hidden-scorer") as ex:
                hidden = ex.submit(score_designs, self.hidden_scorer, designs)
                try:
                    scores = score_designs(self.scorer, designs)
                except EpisodeAborted:
                    # stopped because the hidden games failed? Then report their error, not the abort.
                    exc = hidden.exception()
                    if exc is not None and not isinstance(exc, EpisodeAborted):
                        raise exc from None
                    raise
                except BaseException:
                    stop_all()  # stop the hidden games too, then wait for them in the executor's exit
                    raise
                hidden.result()  # re-raises the hidden scorer's error, if any; the scores are discarded
        return [{"design": d, "score": s, "generation": generation} for d, s in zip(designs, scores)]

    def _save(self, name: str, obj) -> None:
        (self.out_dir / name).write_text(json.dumps(obj, indent=2) + "\n")

    def _load(self, name: str):
        p = self.out_dir / name
        return json.loads(p.read_text()) if p.exists() else None

    def run(self, initial_designs: list[dict]) -> dict:
        archive = None
        start = 0
        for g in range(self.generations, -1, -1):  # resume from the latest saved generation
            archive = self._load(f"archive_gen{g}.json")
            if archive is not None:
                start = g + 1
                break
        if archive is None:
            archive = self._score([validate_design(d) for d in initial_designs], 0)
            self._save("archive_gen0.json", archive)
            start = 1
        for g in range(start, self.generations + 1):
            proposals = self._load(f"proposals_gen{g}.json")
            if proposals is None:
                raw = self.proposer.propose(archive, self.per_gen, g)
                proposals = [validate_design({"id": self.design_id(g, k), **d}) for k, d in enumerate(raw, 1)]
                self._save(f"proposals_gen{g}.json", proposals)
            archive += self._score(proposals, g)
            self._save(f"archive_gen{g}.json", archive)
            best = max(archive, key=lambda e: e["score"])
            self.log(f"[{self.arm} s{self.search_seed}] generation {g}: best {best['design']['id']} = {best['score']:.3f}")
        final = max(archive, key=lambda e: (e["score"], -e["generation"]))  # ties -> earliest
        self._save("final_design.json", final["design"])
        return {"archive": archive, "final": final}
