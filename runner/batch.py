"""Score a set of designs on a set of seeds in one or more engines (shared by every angle).

Parallel games (`workers > 1`): that many games are played at the same time, one per thread.
  * Each thread gets its own environment per engine (an Env holds one game's state). The agent and
    simulator LLM clients are shared (the OpenAI client is thread-safe), and every TextWorld call
    holds env.common.TEXTWORLD_LOCK.
  * vLLM batches the concurrent requests, so games/hour grows almost linearly up to a few dozen
    games in flight on one GPU.
  * The code's outcomes do not depend on `workers`: every game is independent and starts from a fresh
    agent and env (vLLM's greedy decoding is not batch-invariant, so server load can still flip a rare
    token, as it can whenever processes share a server). Two things do change: episodes.jsonl is written in completion order, and steps of different
    games interleave in steps.jsonl (each record carries its attempt_id). Per-game `wall_clock_s`
    includes queueing at the servers, so measure throughput from the session time instead.
  * Ctrl-C or an error in any game stops every game in flight after its current step (their steps
    stay as orphans that analysis drops). Rerunning the same command resumes.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Mapping
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from typing import Callable

from runner.episode import EpisodeAborted, run_episode
from runner.logger import RunLogger

# Stop flags of every evaluate() call in progress. An error or Ctrl-C in one of them stops all of them
# (Angle 3's sim arm plays its hidden real-engine games next to the simulated ones).
_ACTIVE: set[threading.Event] = set()
_ACTIVE_LOCK = threading.Lock()


def stop_all() -> None:
    """Ask every running evaluate() to abandon its games after their current step."""
    with _ACTIVE_LOCK:
        for ev in _ACTIVE:
            ev.set()


class _EnvPool:
    """One environment per (thread, engine). `envs` is either a {engine: Env} dict, shared by every
    game and therefore only allowed with one worker, or a factory engine -> new Env."""

    def __init__(self, envs, workers: int):
        if isinstance(envs, Mapping):
            if workers > 1:
                raise ValueError("workers > 1 needs an environment factory (engine -> new Env), "
                                 "not a dict of shared Env objects")
            self._fixed, self._make = dict(envs), None
        else:
            self._fixed, self._make = None, envs
        self._local = threading.local()
        self._created: list = []
        self._lock = threading.Lock()

    def get(self, engine: str):
        if self._fixed is not None:
            return self._fixed[engine]
        cache = getattr(self._local, "envs", None)
        if cache is None:
            cache = self._local.envs = {}
        if engine not in cache:
            cache[engine] = self._make(engine)
            with self._lock:
                self._created.append(cache[engine])
        return cache[engine]

    def close(self) -> None:
        """Close the environments this pool created (a caller's dict of envs stays the caller's)."""
        for env in self._created:
            try:
                env.close()
            except Exception:
                pass


def _fmt_duration(seconds: float) -> str:
    seconds = int(max(seconds, 0))
    h, rem = divmod(seconds, 3600)
    return f"{h}h{rem // 60:02d}m" if h else f"{rem // 60}m{rem % 60:02d}s"


def evaluate(designs: list[dict], seeds: list[int], engines: list[str], envs, agent_factory: Callable,
             logger: RunLogger, split: str, log: Callable[[str], None] = print, workers: int = 1) -> list[dict]:
    """Play every (design, seed, engine) triple not already in the logger's episodes.jsonl.

    `envs`: a factory engine -> new Env (required for workers > 1; environments it creates are closed
    at the end) or a {engine: Env} dict. Returns the new episode records in (design, seed, engine) order."""
    done = logger.completed()
    todo = [(d, s, e) for d in designs for s in seeds for e in engines if (d["id"], int(s), e) not in done]
    workers = max(1, min(int(workers), len(todo) or 1))
    log(f"{logger.run_dir.name}: {len(designs)} designs x {len(seeds)} seeds x {engines} "
        f"-> {len(todo)} episodes to play ({len(done)} already logged)"
        + (f", {workers} at a time" if workers > 1 else ""))
    if not todo:
        return []
    run_id = logger.run_dir.name
    pool = _EnvPool(envs, workers)
    stop = threading.Event()
    with _ACTIVE_LOCK:
        _ACTIVE.add(stop)
    progress_lock = threading.Lock()
    n_finished = 0
    t0 = time.perf_counter()

    def play(item: tuple[dict, int, str]) -> dict:
        nonlocal n_finished
        design, seed, engine = item
        rec = run_episode(pool.get(engine), agent_factory(design, seed), run_id=run_id, design_id=design["id"],
                          seed=seed, split=split, logger=logger, stop=stop)
        with progress_lock:
            n_finished += 1
            elapsed = time.perf_counter() - t0
            rate = n_finished / elapsed if elapsed > 0 else 0.0
            eta = (len(todo) - n_finished) / rate if rate else 0.0
            log(f"[{n_finished}/{len(todo)}] {design['id']} seed={seed} {engine}: won={rec['won']} "
                f"end={rec['end_reason']} steps={rec['steps_used']} ({rec['wall_clock_s']:.1f}s) "
                f"| {rate * 3600:.0f} games/h, ETA {_fmt_duration(eta)}")
        return rec

    try:
        if workers == 1:
            return [play(item) for item in todo]
        return _play_parallel(play, todo, workers, stop, run_id, log)
    except BaseException:
        stop_all()
        raise
    finally:
        with _ACTIVE_LOCK:
            _ACTIVE.discard(stop)
        pool.close()


def _play_parallel(play: Callable, todo: list, workers: int, stop: threading.Event, run_id: str,
                   log: Callable[[str], None]) -> list[dict]:
    ex = ThreadPoolExecutor(workers, thread_name_prefix=f"{run_id}-game")
    futures = [ex.submit(play, item) for item in todo]
    try:
        wait(futures, return_when=FIRST_EXCEPTION)
        errors = [f.exception() for f in futures if f.done() and not f.cancelled() and f.exception() is not None]
        if errors:  # prefer the real cause over the EpisodeAborted errors it triggered
            raise next((e for e in errors if not isinstance(e, EpisodeAborted)), errors[0])
        return [f.result() for f in futures]
    except BaseException as e:
        stop_all()
        in_flight = sum(f.running() for f in futures)
        log(f"{run_id}: stopping ({type(e).__name__}); waiting for {in_flight} games in flight to reach "
            f"their next step. Rerun the same command to resume.")
        raise
    finally:
        ex.shutdown(wait=True, cancel_futures=True)


def success_rate(records: list[dict], design_id: str, engine: str, seeds: list[int] | None = None) -> float:
    rows = [r for r in records if r["design_id"] == design_id and r["engine"] == engine
            and (seeds is None or int(r["seed"]) in set(seeds))]
    if not rows:
        raise ValueError(f"no episodes for {design_id} in {engine}")
    return sum(bool(r["won"]) for r in rows) / len(rows)
