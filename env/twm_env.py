"""TWMEnv: the Word2World text world model behind the frozen Env interface (Member D, Part 1).

Prompt format copied from Word2World (scripts/interact_with_world_model/run.py and the
released init contexts, data/init_contexts/textworld/wm_instruct_*.json):

  system    = <raw TextWorld opening text: banner, objective, room, status bar>
              + "\\nAVAILABLE ACTIONS: " + ", ".join(sorted admissible commands at the start)
  user      = the action string, verbatim
  assistant = the raw next observation (status bar included); the model appends " [SUCCESS]"
              when the game is won. There is no "lost" marker in the TextWorld format.
  Decoding: temperature 0, top_p 1, max_tokens 512, full history re-sent on every call;
  the assistant turn is stored with " [SUCCESS]" removed.

The initial context comes from the real game file, exactly as Word2World builds it. The
AVAILABLE ACTIONS list is part of the SIMULATOR's input only; the agent receives the same
cleaned observation and goal as from RealEnv and never sees it.

Termination uses the shared rules in env.common, so quit / budget behave as in RealEnv.
"""

from __future__ import annotations

import time
from pathlib import Path

from env.common import GAMES_DIR, QUIT_OBSERVATION, TEXTWORLD_LOCK, classify_end, is_quit_action, load_constants
from env.games import game_path
from env.real_env import clean_initial_observation, clean_observation

SUCCESS_MARKER = " [SUCCESS]"
TWM_MAX_TOKENS = 512


def build_system_message(raw_initial_observation: str, admissible_commands: list[str]) -> str:
    return raw_initial_observation + "\nAVAILABLE ACTIONS: " + ", ".join(sorted(admissible_commands))


def parse_twm_output(text: str) -> tuple[str, bool]:
    """Return (raw observation without the marker, won) the way Word2World's WorldModel.done() does."""
    if SUCCESS_MARKER in text:
        return text.split(SUCCESS_MARKER)[0], True
    return text, False


def initial_context(games_dir: Path, seed: int) -> tuple[str, str, list[str]]:
    """(raw opening text, objective, admissible commands) from the real game file (TWM input only)."""
    import textworld
    import textworld.gym

    path = game_path(games_dir, seed)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found; run scripts/generate_games.py --seeds {seed}")
    infos = textworld.EnvInfos(objective=True, admissible_commands=True)
    with TEXTWORLD_LOCK:
        env = textworld.gym.make(textworld.gym.register_game(str(path), request_infos=infos, asynchronous=False))
        try:
            raw, info = env.reset()
        finally:
            env.close()
    return raw, (info.get("objective") or "").strip(), list(info["admissible_commands"])


class TWMEnv:
    engine = "sim"

    def __init__(self, llm, games_dir: str | Path = GAMES_DIR, step_budget: int | None = None,
                 max_tokens: int = TWM_MAX_TOKENS):
        """`llm` follows llm.client.LLM (chat(messages, temperature=, max_tokens=) -> ChatResult)."""
        self.llm = llm
        self.games_dir = Path(games_dir)
        self.step_budget = int(step_budget if step_budget is not None else load_constants()["step_budget"])
        self.max_tokens = max_tokens
        self._context_cache: dict[int, tuple[str, str, list[str]]] = {}
        self.messages: list[dict] = []
        self.seed: int | None = None
        self.goal: str | None = None
        self.steps_used = 0
        self.end_reason: str | None = None
        self.env_time_s = 0.0
        self.last_raw_observation: str | None = None
        self.last_step_stats: dict = {}
        self._done = True

    def reset(self, seed: int) -> tuple[str, str]:
        seed = int(seed)
        if seed not in self._context_cache:
            self._context_cache[seed] = initial_context(self.games_dir, seed)
        raw, objective, admissible = self._context_cache[seed]
        self.messages = [{"role": "system", "content": build_system_message(raw, admissible)}]
        self.seed, self.goal = seed, objective
        self.steps_used, self.end_reason, self.env_time_s = 0, None, 0.0
        self.last_raw_observation = raw
        self.last_step_stats = {}
        self._done = False
        return clean_initial_observation(raw, objective), objective

    def step(self, action: str) -> tuple[str, bool, bool, bool]:
        if self.seed is None:
            raise RuntimeError("call reset(seed) before step()")
        if self._done:
            raise RuntimeError(f"episode already finished ({self.end_reason}); call reset()")
        self.steps_used += 1
        quit = is_quit_action(action)
        if quit:
            obs, won = QUIT_OBSERVATION, False
            self.last_raw_observation = None
            self.last_step_stats = {"twm_calls": 0, "twm_tokens_in": 0, "twm_tokens_out": 0}
        else:
            self.messages.append({"role": "user", "content": action})
            t0 = time.perf_counter()
            res = self.llm.chat(self.messages, temperature=0, max_tokens=self.max_tokens)
            self.env_time_s += time.perf_counter() - t0
            raw, won = parse_twm_output(res.text)
            self.messages.append({"role": "assistant", "content": raw})
            self.last_raw_observation = raw
            self.last_step_stats = {"twm_calls": 1, "twm_tokens_in": res.tokens_in, "twm_tokens_out": res.tokens_out}
            obs = clean_observation(raw)
        done, self.end_reason = classify_end(won, False, quit, self.steps_used, self.step_budget)
        self._done = done
        return obs, won, False, done

    @property
    def done(self) -> bool:
        return self._done

    def close(self) -> None:
        pass


_DEFAULT_LLM = None


def make_twm_env(step_budget: int | None = None, llm=None, games_dir: str | Path = GAMES_DIR) -> TWMEnv:
    """Factory used by the runners (TWM_MODEL / TWM_BASE_URL env vars; vLLM on :8000 by default)."""
    global _DEFAULT_LLM
    if llm is None:
        if _DEFAULT_LLM is None:
            from llm.client import build_llm

            _DEFAULT_LLM = build_llm("TWM", temperature=0, max_tokens=TWM_MAX_TOKENS)
        llm = _DEFAULT_LLM
    return TWMEnv(llm, games_dir=games_dir, step_budget=step_budget)
