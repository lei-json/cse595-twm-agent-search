"""Shared CLI plumbing: every runner builds agents, environments and manifests the same way.

Agent specs (--agent):
  llm                    agent.llm_agent.Agent on the AGENT_* backbone (the real thing)
  scripted-walkthrough   oracle replaying the reference solution (SMOKE TESTS ONLY)
  noisy-walkthrough      oracle that fails with a design-dependent rate (SMOKE TESTS ONLY)
  package.module:attr    callable(design) -> Agent
Simulator specs (--twm):
  twm                    env.twm_env.TWMEnv on the TWM_* server (vLLM; the real thing)
  oracle                 TWMEnv driven by llm.oracle_twm.OracleTWM (SMOKE TESTS ONLY)
  package.module:attr    callable(step_budget=...) -> Env
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import threading
from pathlib import Path

from env.common import GAMES_DIR, load_constants, seeds_file_hash

SMOKE_AGENTS = ("scripted-walkthrough", "noisy-walkthrough")


def load_object(spec: str):
    module, _, attr = spec.partition(":")
    if not attr:
        raise SystemExit(f"plug-in spec must look like 'package.module:attr', got {spec!r}")
    obj = importlib.import_module(module)
    for part in attr.split("."):
        obj = getattr(obj, part)
    return obj


def add_model_args(ap: argparse.ArgumentParser, agent_default: str = "llm") -> None:
    g = ap.add_argument_group("models (flags override AGENT_*/TWM_* environment variables)")
    g.add_argument("--agent", default=agent_default, help="llm | scripted-walkthrough | noisy-walkthrough | mod:attr")
    g.add_argument("--agent-model", default=None)
    g.add_argument("--agent-base-url", default=None)
    g.add_argument("--twm", default="twm", help="twm | oracle | mod:attr")
    g.add_argument("--twm-model", default=None)
    g.add_argument("--twm-base-url", default=None)
    g.add_argument("--games-dir", type=Path, default=GAMES_DIR)
    g.add_argument("--dtype", default=None, help="manifest only, e.g. bf16")
    g.add_argument("--serving-stack", default=None, help="manifest only, e.g. 'vLLM 0.x'")
    g.add_argument("--gpu-type", default=None, help="manifest only, e.g. A40")
    ap.add_argument("--workers", type=int, default=1,
                    help="games played at the same time (threads; vLLM batches their requests). "
                         "Values per run: docs/GPU_SETUP.md step 7")


class Models:
    """Builds the agent factory and environments from parsed args; describes them for manifests."""

    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.consts = load_constants()
        self.budget = self.consts["step_budget"]
        self._agent_llm = None
        self._twm_llm = None
        self._oracle = None
        self._lock = threading.Lock()  # env() is called from worker threads

    # -- agent -------------------------------------------------------------------------
    def agent_llm(self):
        with self._lock:
            if self._agent_llm is None:
                from llm.client import build_llm

                self._agent_llm = build_llm("AGENT", self.args.agent_model, self.args.agent_base_url,
                                            temperature=self.consts["temperature"])
            return self._agent_llm

    def agent_factory(self):
        """Returns make(design, seed) -> Agent. Only smoke-test oracles ever use the seed."""
        spec, games_dir = self.args.agent, self.args.games_dir
        if spec == "llm":
            from agent.llm_agent import Agent

            llm = self.agent_llm()
            hw = self.consts["history_window"]
            return lambda design, seed: Agent(design, llm, history_window=hw)
        if spec == "scripted-walkthrough":
            from agent.scripted import walkthrough_agent

            return lambda design, seed: walkthrough_agent(games_dir, seed)
        if spec == "noisy-walkthrough":
            from agent.scripted import noisy_walkthrough_agent

            return lambda design, seed: noisy_walkthrough_agent(games_dir, seed, design)
        factory = load_object(spec)
        return lambda design, seed: factory(design)

    def agent_model_name(self) -> str:
        if self.args.agent in SMOKE_AGENTS:
            return f"oracle-{self.args.agent}"
        if self.args.agent == "llm":
            return self.agent_llm().model
        return self.args.agent

    # -- environments --------------------------------------------------------------------
    def env(self, engine: str):
        """A NEW environment for `engine` (runner.batch.evaluate builds one per worker thread).
        The simulator LLM client (or oracle) is shared by all of them."""
        if engine == "real":
            from env.real_env import RealEnv

            return RealEnv(self.args.games_dir, step_budget=self.budget)
        if engine != "sim":
            raise ValueError(engine)
        from env.twm_env import TWMEnv

        spec = self.args.twm
        if spec == "twm":
            return TWMEnv(self.twm_llm(), games_dir=self.args.games_dir, step_budget=self.budget)
        if spec == "oracle":
            from llm.oracle_twm import OracleTWM

            with self._lock:  # one oracle for all envs: building its seed index loads every game once
                if self._oracle is None:
                    self._oracle = OracleTWM(self.args.games_dir)
            return TWMEnv(self._oracle, games_dir=self.args.games_dir, step_budget=self.budget)
        return load_object(spec)(step_budget=self.budget)

    def twm_llm(self):
        with self._lock:
            if self._twm_llm is None:
                from env.twm_env import TWM_MAX_TOKENS
                from llm.client import build_llm

                self._twm_llm = build_llm("TWM", self.args.twm_model, self.args.twm_base_url, temperature=0,
                                          max_tokens=TWM_MAX_TOKENS)
            return self._twm_llm

    def twm_model_name(self) -> str:
        if self.args.twm == "oracle":
            return "oracle-real-engine"
        if self.args.twm == "twm":
            return self.twm_llm().model
        return self.args.twm

    # -- manifest ------------------------------------------------------------------------
    def manifest(self, engines: list[str], **extra) -> dict:
        m = {
            "agent": self.args.agent,
            "agent_model": self.agent_model_name(),
            "twm": self.args.twm if "sim" in engines else None,
            "twm_model": self.twm_model_name() if "sim" in engines else None,
            "meta_model": None,
            "dtype": self.args.dtype,
            "serving_stack": self.args.serving_stack,
            "gpu_type": self.args.gpu_type,
            "temperature": self.consts["temperature"],
            "step_budget": self.budget,
            "history_window": self.consts["history_window"],
            "seeds_file_hash": seeds_file_hash(),
            "engines": engines,
            "workers": getattr(self.args, "workers", 1),  # not frozen: a resume may use another value
        }
        m.update(extra)
        return m


def session_stats(n_new_episodes: int, seconds: float, workers: int) -> dict:
    """Manifest fields for one session. Throughput comes from the session time, not from per-game
    wall_clock_s (which includes queueing at the servers when games run in parallel)."""
    return {"session_seconds": round(seconds, 1), "session_episodes": n_new_episodes, "workers": workers,
            "session_games_per_hour": round(n_new_episodes / seconds * 3600, 1) if seconds > 0 else None}


def designs_hash(designs: list[dict]) -> str:
    return "sha1:" + hashlib.sha1(json.dumps(designs, sort_keys=True).encode()).hexdigest()
