"""OracleTWM: a stand-in for the simulator LLM that answers with the REAL engine's text, in the exact
Word2World message format. PIPELINE TESTS ONLY (it is a perfect simulator by construction).

TWMEnv + OracleTWM must reproduce RealEnv outcomes exactly; if it doesn't, the TWMEnv protocol
(system message, history, [SUCCESS] parsing) is broken. It needs no GPU.
"""

from __future__ import annotations

from pathlib import Path

from env.common import GAMES_DIR, TEXTWORLD_LOCK
from llm.client import ChatResult


class OracleTWM:
    model = "oracle-real-engine"

    def __init__(self, games_dir: str | Path = GAMES_DIR):
        self.games_dir = Path(games_dir)
        self._system_to_seed: dict[str, int] = {}
        self.stats = {"calls": 0, "tokens_in": 0, "tokens_out": 0}

    def _seed_for(self, system: str) -> int:
        if system not in self._system_to_seed:
            from env.twm_env import build_system_message, initial_context

            for path in sorted(self.games_dir.glob("*.z8")):
                seed = int(path.stem)
                raw, _, adm = initial_context(self.games_dir, seed)
                self._system_to_seed[build_system_message(raw, adm)] = seed
        if system not in self._system_to_seed:
            raise KeyError("OracleTWM: system message matches no game in " + str(self.games_dir))
        return self._system_to_seed[system]

    def chat(self, messages, temperature=None, max_tokens=None, seed=None, stop=None) -> ChatResult:
        import textworld
        import textworld.gym

        from env.games import game_path

        actions = [m["content"] for m in messages[1:] if m["role"] == "user"]
        with TEXTWORLD_LOCK:  # also guards the shared system-message -> seed cache
            game_seed = self._seed_for(messages[0]["content"])
            eid = textworld.gym.register_game(str(game_path(self.games_dir, game_seed)),
                                              request_infos=textworld.EnvInfos(won=True), max_episode_steps=10_000,
                                              asynchronous=False)
            env = textworld.gym.make(eid)
            try:
                env.reset()
                for a in actions:
                    raw, _, _, info = env.step(a)
            finally:
                env.close()
            self.stats["calls"] += 1
        text = raw + (" [SUCCESS]" if info.get("won") else "")
        return ChatResult(text, 0, 0, 0.0)
