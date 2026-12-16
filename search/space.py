"""The typed design space the search moves in, and the random-arm sampler."""

from __future__ import annotations

import json
import random

from agent.designs import BOOL_FIELDS, FIELDS, MAX_STRATEGY_CHARS, module_key
from env.common import CONFIGS_DIR

SCHEMA_TEXT = f"""Each design is a JSON object with exactly these fields:
- "planning": true/false. One LLM call before the first move writes a short plan that stays in the prompt.
- "react": true/false. The agent writes "Thought: ..." before every "Action: ...".
- "reflection": true/false. After a failed action, one LLM call writes a one-line lesson that stays in the prompt.
- "memory": true/false. A notepad of current location and inventory, updated by an LLM call after every step.
- "validity_check": true/false. Each action is checked against the command grammar; an invalid one is rewritten.
- "strategy": a string of at most {MAX_STRATEGY_CHARS} characters of general advice added to the agent's system prompt."""


def load_strategies() -> list[str]:
    return json.loads((CONFIGS_DIR / "strategies.json").read_text())["strategies"]


def design_key(d: dict) -> tuple:
    """Identity for duplicate detection: module switches + normalised strategy text."""
    k = list(module_key({**{f: d.get(f) for f in FIELDS}, "id": ""}))
    k[-1] = " ".join(str(k[-1]).lower().split())
    return tuple(k)


class RandomProposer:
    """Random arm: modules uniformly at random, strategy uniformly from the fixed list."""

    def __init__(self, rng: random.Random, strategies: list[str] | None = None, max_tries: int = 1000):
        self.rng = rng
        self.strategies = strategies if strategies is not None else load_strategies()
        self.max_tries = max_tries

    def sample(self) -> dict:
        d = {f: self.rng.random() < 0.5 for f in BOOL_FIELDS}
        d["strategy"] = self.rng.choice(self.strategies)
        return d

    def propose(self, archive: list[dict], n: int, generation: int) -> list[dict]:
        seen = {design_key(e["design"]) for e in archive}
        out = []
        for _ in range(self.max_tries):
            d = self.sample()
            if design_key(d) not in seen:
                seen.add(design_key(d))
                out.append(d)
                if len(out) == n:
                    return out
        raise RuntimeError("design space exhausted")
