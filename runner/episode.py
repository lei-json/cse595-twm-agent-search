"""Play one game: agent <-> env loop with per-step and per-episode logging."""

from __future__ import annotations

import time
import uuid

from agent.base import STEP_INFO_DEFAULTS
from env.common import is_rejected, normalize_action


class EpisodeAborted(RuntimeError):
    """The batch was stopped (Ctrl-C or an error in another game) while this game was being played.
    Its steps stay in steps.jsonl without an episode record, so analysis drops them and a resume replays it."""


def run_episode(
    env,
    agent,
    *,
    run_id: str,
    design_id: str,
    seed: int,
    split: str,
    logger=None,
    stop=None,
) -> dict:
    """Run one episode and return its episode record (also logged if `logger` is given).

    `env` follows env.base.Env, `agent` follows agent.base.Agent. Optional TWM cost
    stats are read from `env.last_step_stats` (dict with twm_calls / twm_tokens_in /
    twm_tokens_out) if the environment provides it. `stop` (a threading.Event) is checked before
    every step; once it is set the game is abandoned with EpisodeAborted.
    """
    attempt_id = uuid.uuid4().hex
    engine = env.engine
    keys = {"run_id": run_id, "attempt_id": attempt_id, "design_id": design_id, "seed": int(seed), "engine": engine}
    t_start = time.perf_counter()

    obs, goal = env.reset(seed)
    agent.reset(obs, goal)

    totals = dict(agent_calls=0, agent_tokens_in=0, agent_tokens_out=0, twm_calls=0, twm_tokens_in=0,
                  twm_tokens_out=0, n_parse_failures=0, n_action_rewrites=0, n_rejected_actions=0,
                  n_repeated_actions=0)
    agent_time = 0.0
    prev_action = None
    hard_limit = getattr(env, "step_budget", 10_000) + 1  # guard against an env that never ends
    step, done, won, lost = 0, False, False, False

    while not done:
        step += 1
        if step > hard_limit:
            raise RuntimeError(f"env did not terminate within its step budget (design={design_id}, seed={seed})")
        if stop is not None and stop.is_set():
            raise EpisodeAborted(f"stopped during design={design_id} seed={seed} {engine} at step {step}")

        t0 = time.perf_counter()
        action, info = agent.act(obs)
        agent_latency = time.perf_counter() - t0
        agent_time += agent_latency
        info = {**STEP_INFO_DEFAULTS, **(info or {})}

        t1 = time.perf_counter()
        next_obs, won, lost, done = env.step(action)
        env_latency = time.perf_counter() - t1
        twm = getattr(env, "last_step_stats", None) or {}

        norm = normalize_action(action)
        repeated = norm == prev_action
        rejected = is_rejected(next_obs)
        prev_action = norm

        totals["agent_calls"] += int(info["llm_calls"])
        totals["agent_tokens_in"] += int(info["agent_tokens_in"])
        totals["agent_tokens_out"] += int(info["agent_tokens_out"])
        totals["twm_calls"] += int(twm.get("twm_calls", 0))
        totals["twm_tokens_in"] += int(twm.get("twm_tokens_in", 0))
        totals["twm_tokens_out"] += int(twm.get("twm_tokens_out", 0))
        totals["n_parse_failures"] += int(bool(info["parse_failed"]))
        totals["n_action_rewrites"] += int(bool(info["action_rewritten"]))
        totals["n_rejected_actions"] += int(rejected)
        totals["n_repeated_actions"] += int(repeated)

        if logger is not None:
            logger.log_step({
                **keys,
                "step": step,
                "observation": obs,
                "agent_raw_output": info["agent_raw_output"],
                "action": action,
                "next_observation": next_obs,
                "won": won,
                "lost": lost,
                "done": done,
                "module_calls": info["module_calls"],
                "module_outputs": info["module_outputs"],
                "agent_llm_calls": info["llm_calls"],
                "agent_tokens_in": info["agent_tokens_in"],
                "agent_tokens_out": info["agent_tokens_out"],
                "twm_tokens_in": twm.get("twm_tokens_in", 0),
                "twm_tokens_out": twm.get("twm_tokens_out", 0),
                "agent_latency_s": round(agent_latency, 4),
                "env_latency_s": round(env_latency, 4),
                "parse_failed": bool(info["parse_failed"]),
                "action_rewritten": bool(info["action_rewritten"]),
                "rejected": rejected,
                "repeated": repeated,
            })
        obs = next_obs

    record = {
        **keys,
        "split": split,
        "won": bool(won),  # the ONLY success signal
        "lost": bool(lost),
        "steps_used": env.steps_used,
        "end_reason": env.end_reason,
        **totals,
        "wall_clock_s": round(time.perf_counter() - t_start, 4),
        "env_time_s": round(env.env_time_s, 4),
        "agent_time_s": round(agent_time, 4),
    }
    if logger is not None:
        logger.log_episode(record)
    return record
