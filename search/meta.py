"""The meta-agent (Angle 3): reads the archive (configs + scores, best first) and proposes new typed
designs as JSON. Output is validated against the schema; invalid or duplicate designs are rejected and
the meta-agent is re-asked for the missing ones. Every prompt, raw response, parsed config, rejection and
retry is logged (meta_log.jsonl).
"""

from __future__ import annotations

import json
import re
from typing import Callable

from agent.designs import BOOL_FIELDS, FIELDS, DesignError, validate_design
from search.space import SCHEMA_TEXT, design_key

SYSTEM = ("You are an expert designer of LLM agents for TextWorld, a family of short text-adventure games. "
          "You improve agent designs by studying the scores of designs that were already evaluated. "
          "Respond with ONLY valid JSON: no markdown fences, no commentary.")


def visible_archive(archive: list[dict]) -> list[dict]:
    """What the meta-agent sees: design fields + its arm's score, sorted best first. Nothing else."""
    rows = [{**{f: e["design"][f] for f in FIELDS if f != "id"}, "score": round(e["score"], 4)} for e in archive]
    return sorted(rows, key=lambda r: -r["score"])


def build_prompt(archive: list[dict], n: int) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": (
            "An agent plays short TextWorld quests (3-5 required actions, 20-step budget). Success is only ever "
            "winning the game. All designs share the same LLM backbone; they differ only in these modules.\n\n"
            f"{SCHEMA_TEXT}\n\n"
            "Archive of evaluated designs, best first (score = success rate over the same 30 games):\n"
            f"{json.dumps(visible_archive(archive), indent=1)}\n\n"
            f"Propose exactly {n} NEW designs that you expect to score higher than the archive's best. They must be "
            "distinct from each other and from every archive design (change at least one switch or substantially "
            "rewrite the strategy).\n"
            f'Return JSON exactly of the form {{"designs": [ ...{n} objects with the six fields above... ]}}')},
    ]


def parse_designs(text: str) -> list | None:
    """Extract the 'designs' list from the reply (tolerates fences and surrounding prose)."""
    if not isinstance(text, str):
        return None
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            if isinstance(obj, dict) and isinstance(obj.get("designs"), list):
                return obj["designs"]
        except json.JSONDecodeError:
            pass
    start, end = text.find("["), text.rfind("]")
    if start != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            return obj if isinstance(obj, list) else None
        except json.JSONDecodeError:
            return None
    return None


def check_designs(candidates: list, seen: set) -> tuple[list[dict], list[str]]:
    """Validate (id assigned later) and drop duplicates of `seen` or of each other."""
    ok, errors = [], []
    for i, c in enumerate(candidates):
        if not isinstance(c, dict):
            errors.append(f"design {i + 1}: not a JSON object")
            continue
        c = {k: v for k, v in c.items() if k != "id"}
        try:
            d = validate_design({"id": "candidate", **c})
        except DesignError as e:
            errors.append(f"design {i + 1}: {e}")
            continue
        d = {f: d[f] for f in (*BOOL_FIELDS, "strategy")}
        if design_key(d) in seen:
            errors.append(f"design {i + 1}: duplicates an archive design or another proposal")
            continue
        seen.add(design_key(d))
        ok.append(d)
    return ok, errors


class MetaProposer:
    def __init__(self, llm, search_seed: int, temperature: float = 0.7, max_attempts: int = 5,
                 log: Callable[[dict], None] | None = None, max_tokens: int = 2048):
        self.llm = llm
        self.search_seed = search_seed
        self.temperature = temperature
        self.max_attempts = max_attempts
        self.log = log or (lambda rec: None)
        self.max_tokens = max_tokens

    def propose(self, archive: list[dict], n: int, generation: int) -> list[dict]:
        seen = {design_key(e["design"]) for e in archive}
        accepted: list[dict] = []
        messages = build_prompt(archive, n)
        for attempt in range(1, self.max_attempts + 1):
            res = self.llm.chat(messages, temperature=self.temperature, max_tokens=self.max_tokens,
                                seed=self.search_seed * 1000 + generation * 10 + attempt)
            parsed = parse_designs(res.text)
            if parsed is None:
                ok, errors = [], ["reply was not valid JSON with a 'designs' list"]
            else:
                ok, errors = check_designs(parsed, seen)
            accepted += ok[: n - len(accepted)]
            self.log({"generation": generation, "attempt": attempt, "messages": messages, "raw_response": res.text,
                      "parsed": parsed, "accepted": ok, "errors": errors, "tokens_in": res.tokens_in,
                      "tokens_out": res.tokens_out, "latency_s": res.latency_s})
            if len(accepted) >= n:
                return accepted
            missing = n - len(accepted)
            messages = messages + [
                {"role": "assistant", "content": res.text},
                {"role": "user", "content": (
                    "Problems with your reply:\n- " + "\n- ".join(errors or ["too few designs"]) +
                    f"\nSend {missing} more NEW valid design(s), distinct from everything above, "
                    'as {"designs": [...]}.')},
            ]
        raise RuntimeError(f"meta-agent gave only {len(accepted)}/{n} valid designs after {self.max_attempts} attempts")
