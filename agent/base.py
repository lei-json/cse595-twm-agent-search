"""The agent interface the episode runner expects. Member C's Agent(config, llm) implements it."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

# Keys act() may put in its step_info dict. All optional; the runner fills defaults.
STEP_INFO_DEFAULTS = {
    "agent_raw_output": None,  # raw LLM text for this step (None for non-LLM agents)
    "llm_calls": 0,  # total agent LLM calls this step (action + modules)
    "module_calls": {"plan": 0, "reflect": 0, "memory": 0, "validity": 0},
    "module_outputs": {},  # raw text of module calls made this step (plan/reflect/memory/validity)
    "agent_tokens_in": 0,
    "agent_tokens_out": 0,
    "parse_failed": False,  # couldn't parse "Action: ..." -> fell back to "look"
    "action_rewritten": False,  # validity check rewrote the action
}


@runtime_checkable
class Agent(Protocol):
    def reset(self, observation: str, goal: str) -> None:
        """Start a new episode. Receives ONLY the initial observation and the goal."""
        ...

    def act(self, observation: str) -> tuple[str, dict]:
        """Return (action, step_info) for the current observation (see STEP_INFO_DEFAULTS)."""
        ...
