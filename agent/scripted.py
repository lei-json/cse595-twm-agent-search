"""Non-LLM agents for tests and pipeline smoke runs ONLY.

`walkthrough_agent` reads the game's reference solution, i.e. privileged information.
Never use it to produce numbers for the study.
"""

from __future__ import annotations

from pathlib import Path

from env.games import game_path, load_walkthrough


class ScriptedAgent:
    def __init__(self, actions: list[str], fallback: str = "look"):
        self.actions = list(actions)
        self.fallback = fallback
        self._i = 0

    def reset(self, observation: str, goal: str) -> None:
        self._i = 0

    def act(self, observation: str) -> tuple[str, dict]:
        action = self.actions[self._i] if self._i < len(self.actions) else self.fallback
        self._i += 1
        return action, {"agent_raw_output": action}


def walkthrough_agent(games_dir: str | Path, seed: int) -> ScriptedAgent:
    return ScriptedAgent(load_walkthrough(game_path(Path(games_dir), seed)))
