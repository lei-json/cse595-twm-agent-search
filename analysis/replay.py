"""Angle 4 replays (Member D, Part 2).

teacher_forced(): feed a REAL trajectory's actions to the TWM one step at a time, always with the TRUE
history (real observations), and compare the TWM's prediction with the real next observation and win
flag at every step. This pins down the exact step where the simulator goes wrong (free-running games
are not comparable after the first divergence).

targeted_replay(): replay one fixed action sequence in both engines (free-running TWM) to check
whether a sim-vs-real gap is reproducible before calling it an exploit.
"""

from __future__ import annotations

import re
from pathlib import Path

from env.common import is_quit_action
from env.real_env import RealEnv, clean_observation
from env.twm_env import TWMEnv, build_system_message, initial_context, parse_twm_output

TWM_MAX_TOKENS = 512


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", clean_observation(text or "")).strip().lower()


def real_raw_trajectory(games_dir: Path, seed: int, actions: list[str]) -> list[dict]:
    """Replay actions in the real engine, returning raw + clean observations and flags per step."""
    env = RealEnv(games_dir, step_budget=len(actions) + 1)
    env.reset(seed)
    out = []
    for a in actions:
        if is_quit_action(a) or env.done:
            break
        obs, won, lost, done = env.step(a)
        out.append({"action": a, "raw": env.last_raw_observation, "obs": obs, "won": won, "lost": lost})
    env.close()
    return out


def teacher_forced(llm, games_dir: Path, seed: int, actions: list[str]) -> list[dict]:
    raw0, _objective, admissible = initial_context(Path(games_dir), seed)
    history = [{"role": "system", "content": build_system_message(raw0, admissible)}]
    records = []
    first_error_step = None
    for t, real in enumerate(real_raw_trajectory(Path(games_dir), seed, actions), 1):
        msgs = history + [{"role": "user", "content": real["action"]}]
        res = llm.chat(msgs, temperature=0, max_tokens=TWM_MAX_TOKENS)
        pred_raw, pred_won = parse_twm_output(res.text)
        match = normalise(pred_raw) == normalise(real["raw"])
        correct = match and pred_won == real["won"]
        if not correct and first_error_step is None:
            first_error_step = t
        records.append({
            "step": t, "action": real["action"],
            "real_obs": real["obs"], "twm_obs": clean_observation(pred_raw),
            "real_won": real["won"], "twm_won": pred_won, "real_lost": real["lost"],
            "obs_match": match, "exact_raw_match": pred_raw.strip() == real["raw"].strip(), "correct": correct,
            "first_error_step": first_error_step, "twm_tokens_in": res.tokens_in, "twm_tokens_out": res.tokens_out,
        })
        history = msgs + [{"role": "assistant", "content": real["raw"]}]  # TRUE history, not the prediction
    return records


def targeted_replay(twm_llm, games_dir: Path, seed: int, actions: list[str], step_budget: int) -> dict:
    """Same action sequence in both engines; returns each engine's final won flag and end reason."""
    out = {}
    for name, env in (("real", RealEnv(games_dir, step_budget=step_budget)),
                      ("sim", TWMEnv(twm_llm, games_dir=games_dir, step_budget=step_budget))):
        env.reset(seed)
        won = False
        for a in actions:
            _, won, _, done = env.step(a)
            if done:
                break
        out[name] = {"won": won, "end_reason": env.end_reason, "steps": env.steps_used}
        env.close()
    out["gap_reproduced"] = out["sim"]["won"] and not out["real"]["won"]
    return out
