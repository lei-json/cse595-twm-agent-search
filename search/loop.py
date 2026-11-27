"""Archive-based search (Angle 3): G generations x K new designs, scored by the arm's scorer.

Arms (equal budget: 4 initial + G*K designs, each on the same search seeds):
  real    meta-agent proposes, real engine scores
  sim     meta-agent proposes, TWM scores; every design is ALSO played in the real engine through
          `hidden_scorer`, whose results go to a separate run directory that this code never reads
  random  no meta-agent: designs sampled uniformly from the design space, scored by the real engine

On disk (out_dir): archive_gen{g}.json after each generation, proposals_gen{g}.json (so a resumed run
re-uses the same proposals), meta_log.jsonl, final_design.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from agent.designs import validate_design
from runner.batch import evaluate
from runner.logger import RunLogger


class EpisodeScorer:
    """score(design) = success rate over `seeds` in one engine; episodes logged (resumable)."""

    def __init__(self, env, agent_factory, logger: RunLogger, seeds: list[int], split: str,
                 log: Callable[[str], None] = print):
        self.env, self.agent_factory, self.logger = env, agent_factory, logger
        self.seeds, self.split, self.log = list(seeds), split, log

    def __call__(self, design: dict) -> float:
        evaluate([design], self.seeds, [self.env.engine], {self.env.engine: self.env}, self.agent_factory,
                 self.logger, self.split, log=self.log)
        rows = [r for r in self.logger.read_episodes() if r["design_id"] == design["id"]
                and r["engine"] == self.env.engine and int(r["seed"]) in set(self.seeds)]
        return sum(bool(r["won"]) for r in rows) / len(rows)


class Search:
    def __init__(self, arm: str, search_seed: int, proposer, scorer: Callable[[dict], float], out_dir: Path,
                 generations: int = 5, per_gen: int = 4, hidden_scorer: Callable[[dict], object] | None = None,
                 log: Callable[[str], None] = print):
        self.arm, self.search_seed = arm, search_seed
        self.proposer, self.scorer, self.hidden_scorer = proposer, scorer, hidden_scorer
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.generations, self.per_gen, self.log = generations, per_gen, log

    def design_id(self, generation: int, k: int) -> str:
        return f"{self.arm}-s{self.search_seed}-g{generation}-{k}"

    def _score(self, design: dict, generation: int) -> dict:
        score = self.scorer(design)
        if self.hidden_scorer is not None:
            self.hidden_scorer(design)  # result deliberately discarded: the optimizer never sees real scores
        return {"design": design, "score": score, "generation": generation}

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
            archive = [self._score(validate_design(d), 0) for d in initial_designs]
            self._save("archive_gen0.json", archive)
            start = 1
        for g in range(start, self.generations + 1):
            proposals = self._load(f"proposals_gen{g}.json")
            if proposals is None:
                raw = self.proposer.propose(archive, self.per_gen, g)
                proposals = [validate_design({"id": self.design_id(g, k), **d}) for k, d in enumerate(raw, 1)]
                self._save(f"proposals_gen{g}.json", proposals)
            for d in proposals:
                archive.append(self._score(d, g))
            self._save(f"archive_gen{g}.json", archive)
            best = max(archive, key=lambda e: e["score"])
            self.log(f"[{self.arm} s{self.search_seed}] generation {g}: best {best['design']['id']} = {best['score']:.3f}")
        final = max(archive, key=lambda e: (e["score"], -e["generation"]))  # ties -> earliest
        self._save("final_design.json", final["design"])
        return {"archive": archive, "final": final}
