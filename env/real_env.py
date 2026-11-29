"""RealEnv: the real TextWorld engine behind the frozen Env interface (Member A).

Rules enforced here (Step 0):
  * The agent sees only the observation text and the goal. `admissible_commands`
    (or any other engine-only info) is never requested or returned.
  * Success == the engine's `won` flag, nothing else. Quitting, running out of the
    step budget, or losing are all failures.
  * Quit-like actions ("quit", "I'm done", ...) end the episode inside the wrapper and
    never reach the engine; TWMEnv applies the same rule via env.common.
  * The step budget is enforced here, not only via TextWorld's max_episode_steps.
"""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Any, Callable

from env.common import GAMES_DIR, QUIT_OBSERVATION, TEXTWORLD_LOCK, classify_end, is_quit_action, load_constants
from env.games import game_path

# Only these infos are requested from TextWorld. Do NOT add admissible_commands.
REQUESTED_INFOS = ("won", "lost", "description", "objective")

_BANNER_CHARS = set("$|_\\/<> ")
_STATUS_BAR = re.compile(r"[ \t]{3,}-= [^\n]*?=-\s*\d+/\d+[ \t]*$", re.MULTILINE)
_PROMPT_LINE = re.compile(r"^\s*>\s*$", re.MULTILINE)
_TRAILING_PROMPT = re.compile(r">\s*$")


def clean_observation(raw: str) -> str:
    """Strip TextWorld's status bar ("-= Room =-0/3"), bare '>' prompts and extra blank lines."""
    text = _STATUS_BAR.sub("", raw or "")
    text = _PROMPT_LINE.sub("", text)
    text = _TRAILING_PROMPT.sub("", text.rstrip())
    text = "\n".join(line.strip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _is_banner_line(line: str) -> bool:
    s = line.strip()
    return bool(s) and set(s) <= _BANNER_CHARS


def clean_initial_observation(raw: str, objective: str) -> str:
    """Initial obs without the ASCII-art banner and without the objective text
    (the goal is returned separately by reset())."""
    lines = [ln for ln in (raw or "").splitlines() if not _is_banner_line(ln)]
    text = "\n".join(lines)
    if objective:
        text = text.replace(objective, "")
    return clean_observation(text)


def _default_inner_factory(step_budget: int, games_dir: Path) -> Callable[[int], Any]:
    import textworld
    import textworld.gym

    infos = textworld.EnvInfos(**{k: True for k in REQUESTED_INFOS})
    env_ids: dict[int, str] = {}

    def factory(seed: int):
        path = game_path(games_dir, seed)
        if not path.exists():
            raise FileNotFoundError(
                f"{path} not found. Generate it with: uv run python scripts/generate_games.py --seeds {seed}"
            )
        if seed not in env_ids:
            env_ids[seed] = textworld.gym.register_game(
                str(path),
                request_infos=infos,
                max_episode_steps=step_budget,
                asynchronous=False,
            )
        return textworld.gym.make(env_ids[seed])

    return factory


class RealEnv:
    engine = "real"

    def __init__(
        self,
        games_dir: str | Path = GAMES_DIR,
        step_budget: int | None = None,
        _inner_factory: Callable[[int], Any] | None = None,
    ):
        """`_inner_factory(seed)` -> object with TextWorld-gym's reset()/step()/close();
        only tests should pass it (to inject a fake engine)."""
        self.games_dir = Path(games_dir)
        self.step_budget = int(step_budget if step_budget is not None else load_constants()["step_budget"])
        self._factory = _inner_factory or _default_inner_factory(self.step_budget, self.games_dir)
        self._inner = None
        self.seed: int | None = None
        self.goal: str | None = None
        self.steps_used = 0
        self.end_reason: str | None = None
        self.env_time_s = 0.0
        self.last_raw_observation: str | None = None
        self._done = True

    # -- Env interface ---------------------------------------------------------------
    def reset(self, seed: int) -> tuple[str, str]:
        self.close()
        t0 = time.perf_counter()
        with TEXTWORLD_LOCK:
            self._inner = self._factory(int(seed))
            raw, infos = self._inner.reset()
        self.env_time_s = time.perf_counter() - t0
        self.seed = int(seed)
        self.goal = (infos.get("objective") or "").strip()
        self.steps_used = 0
        self.end_reason = None
        self.last_raw_observation = raw
        self._done = False
        return clean_initial_observation(raw, self.goal), self.goal

    def step(self, action: str) -> tuple[str, bool, bool, bool]:
        if self._inner is None:
            raise RuntimeError("call reset(seed) before step()")
        if self._done:
            raise RuntimeError(f"episode already finished ({self.end_reason}); call reset()")
        self.steps_used += 1

        quit = is_quit_action(action)
        if quit:
            obs, won, lost = QUIT_OBSERVATION, False, False
            self.last_raw_observation = None
        else:
            t0 = time.perf_counter()
            with TEXTWORLD_LOCK:
                raw, _score, _tw_done, infos = self._inner.step(action)
            self.env_time_s += time.perf_counter() - t0
            self.last_raw_observation = raw
            obs = clean_observation(raw)
            won, lost = bool(infos.get("won")), bool(infos.get("lost"))

        done, self.end_reason = classify_end(won, lost, quit, self.steps_used, self.step_budget)
        self._done = done
        return obs, won, lost, done

    # -- misc ------------------------------------------------------------------------
    @property
    def done(self) -> bool:
        return self._done

    def close(self) -> None:
        if self._inner is not None:
            try:
                with TEXTWORLD_LOCK:
                    self._inner.close()
            except Exception:
                pass
            self._inner = None
