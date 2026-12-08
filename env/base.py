"""The frozen environment interface (Step 0, item 2). RealEnv and TWMEnv both implement it."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Env(Protocol):
    engine: str  # "real" or "sim"

    def reset(self, seed: int) -> tuple[str, str]:
        """Start the game for `seed`. Returns (observation, goal)."""
        ...

    def step(self, action: str) -> tuple[str, bool, bool, bool]:
        """Apply `action`. Returns (observation, won, lost, done).

        `won` is the only success signal. `done` without `won` is never a success.
        """
        ...

    # Read-only bookkeeping, valid after reset():
    steps_used: int
    end_reason: str | None  # one of env.common.END_REASONS once done, else None
    env_time_s: float  # time spent inside the engine (real: TextWorld; sim: TWM calls)
