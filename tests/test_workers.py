"""Parallel games (--workers): same outcomes as one at a time, one env per thread, clean logs,
errors and Ctrl-C stop every game, resumes work, and Angle 3 scores a generation in one batch."""

import json
import threading
import time
import zlib

import pytest

from runner.batch import evaluate, stop_all
from runner.episode import EpisodeAborted
from runner.logger import RunLogger
from search.loop import EpisodeScorer, Search
from search.space import RandomProposer

BUDGET = 6


def wins(design_id: str, seed: int) -> bool:
    return zlib.crc32(f"{design_id}:{seed}".encode()) % 3 != 0


class FakeEnv:
    """Deterministic game: `win` wins, anything else costs a step. Fails loudly if two threads share it."""

    def __init__(self, engine: str):
        self.engine, self.step_budget = engine, BUDGET
        self.owner = None
        self.closed = False
        self.steps_used, self.end_reason, self.env_time_s = 0, None, 0.0

    def _check_owner(self):
        me = threading.get_ident()
        if self.owner is None:
            self.owner = me
        assert self.owner == me, "an Env was used by two threads"

    def reset(self, seed):
        self._check_owner()
        self.steps_used, self.end_reason, self.done = 0, None, False
        return f"room of game {seed}", "goal: win"

    def step(self, action):
        self._check_owner()
        time.sleep(0.001)  # let the threads interleave
        self.steps_used += 1
        won = action == "win"
        done = won or self.steps_used >= BUDGET
        self.end_reason = "won" if won else ("budget" if done else None)
        return ("You won." if won else "Nothing happens."), won, False, done

    def close(self):
        self.closed = True


class FakeAgent:
    """Wins on step 3 for the (design, seed) pairs where wins() is true, else wanders until the budget."""

    def __init__(self, design_id, seed, fail=False):
        self.design_id, self.seed, self.fail, self.t = design_id, seed, fail, 0

    def reset(self, obs, goal):
        self.t = 0

    def act(self, obs):
        self.t += 1
        if self.fail and self.t == 2:
            raise ConnectionError(f"server died during {self.design_id}/{self.seed}")
        action = "win" if wins(self.design_id, self.seed) and self.t == 3 else "look"
        return action, {"agent_raw_output": f"Action: {action}", "llm_calls": 1}


DESIGNS = [{"id": f"x{i}"} for i in range(3)]
SEEDS = list(range(100, 108))
ENGINES = ["real", "sim"]


def outcomes(logger):
    return sorted((e["design_id"], e["seed"], e["engine"], e["won"], e["steps_used"], e["end_reason"])
                  for e in logger.read_episodes())


def test_parallel_matches_serial_and_logs_stay_valid(tmp_path):
    serial = RunLogger(tmp_path / "serial")
    envs = {e: FakeEnv(e) for e in ENGINES}
    evaluate(DESIGNS, SEEDS, ENGINES, envs, lambda d, s: FakeAgent(d["id"], s), serial, "dev", log=lambda m: None)

    made = []

    def make_env(engine):
        made.append(FakeEnv(engine))
        return made[-1]

    par = RunLogger(tmp_path / "par")
    recs = evaluate(DESIGNS, SEEDS, ENGINES, make_env, lambda d, s: FakeAgent(d["id"], s), par, "dev",
                    log=lambda m: None, workers=6)

    assert outcomes(par) == outcomes(serial) and len(recs) == len(DESIGNS) * len(SEEDS) * len(ENGINES)
    assert [(r["design_id"], r["seed"], r["engine"]) for r in recs] == \
        [(d["id"], s, e) for d in DESIGNS for s in SEEDS for e in ENGINES]  # returned in todo order
    assert 2 <= len(made) <= 6 * len(ENGINES) and all(e.closed for e in made)

    steps = [json.loads(line) for line in (par.run_dir / "steps.jsonl").read_text().splitlines()]
    by_attempt = {}
    for s in steps:
        by_attempt.setdefault(s["attempt_id"], []).append(s["step"])
    assert set(by_attempt) == {e["attempt_id"] for e in par.read_episodes()}
    assert all(v == list(range(1, len(v) + 1)) for v in by_attempt.values())


def test_shared_env_dict_rejected_with_workers(tmp_path):
    with pytest.raises(ValueError, match="factory"):
        evaluate(DESIGNS, SEEDS, ENGINES, {e: FakeEnv(e) for e in ENGINES}, lambda d, s: FakeAgent(d["id"], s),
                 RunLogger(tmp_path / "r"), "dev", log=lambda m: None, workers=2)


def test_error_stops_every_game_then_resume_completes(tmp_path):
    logger = RunLogger(tmp_path / "r")
    bad = ("x1", 103)
    with pytest.raises(ConnectionError, match="server died"):  # the real cause, not EpisodeAborted
        evaluate(DESIGNS, SEEDS, ENGINES, FakeEnv, lambda d, s: FakeAgent(d["id"], s, fail=(d["id"], s) == bad),
                 logger, "dev", log=lambda m: None, workers=4)
    first = len(logger.read_episodes())
    assert first < len(DESIGNS) * len(SEEDS) * len(ENGINES)

    new = evaluate(DESIGNS, SEEDS, ENGINES, FakeEnv, lambda d, s: FakeAgent(d["id"], s), logger, "dev",
                   log=lambda m: None, workers=4)
    assert len(new) + first == len(DESIGNS) * len(SEEDS) * len(ENGINES)
    keys = [(e["design_id"], e["seed"], e["engine"]) for e in logger.read_episodes()]
    assert len(keys) == len(set(keys))  # nothing played twice


def test_stop_all_aborts_a_running_batch(tmp_path):
    class SlowAgent(FakeAgent):
        def act(self, obs):
            time.sleep(0.02)
            return "look", {"agent_raw_output": "Action: look"}

    err = []

    def run():
        try:
            evaluate(DESIGNS, SEEDS, ["real"], FakeEnv, lambda d, s: SlowAgent(d["id"], s),
                     RunLogger(tmp_path / "r"), "dev", log=lambda m: None, workers=4)
        except BaseException as e:  # noqa: BLE001
            err.append(e)

    t = threading.Thread(target=run)
    t.start()
    time.sleep(0.1)
    stop_all()
    t.join(5)
    assert not t.is_alive() and err and isinstance(err[0], EpisodeAborted)


def _search(tmp_path, name, workers, hidden_fails=False):
    agent = (lambda d, s: FakeAgent(d["id"], s, fail=hidden_fails))
    scorer = EpisodeScorer("sim", FakeEnv, lambda d, s: FakeAgent(d["id"], s), RunLogger(tmp_path / name),
                           SEEDS, "dev", log=lambda m: None, workers=workers)
    hidden = EpisodeScorer("real", FakeEnv, agent, RunLogger(tmp_path / f"{name}_hidden"), SEEDS, "dev",
                           log=lambda m: None, workers=workers)
    import random

    from agent.designs import load_designs
    from env.common import CONFIGS_DIR

    pool = {d["id"]: d for d in load_designs(CONFIGS_DIR / "designs" / "angle1")}
    initial = [pool[i] for i in ("d01", "d03", "d06", "d09")]
    s = Search("sim", 1, RandomProposer(random.Random(1)), scorer, tmp_path / name, generations=2, per_gen=4,
               hidden_scorer=hidden, log=lambda m: None, concurrent_hidden=workers > 1)
    return s.run(initial), scorer, hidden


def test_search_parallel_matches_serial(tmp_path):
    serial, s_scorer, s_hidden = _search(tmp_path, "serial", 1)
    par, p_scorer, p_hidden = _search(tmp_path, "par", 4)
    assert [(e["design"]["id"], e["score"]) for e in par["archive"]] == \
        [(e["design"]["id"], e["score"]) for e in serial["archive"]]
    assert par["final"]["design"] == serial["final"]["design"]
    assert outcomes(p_scorer.logger) == outcomes(s_scorer.logger)
    assert outcomes(p_hidden.logger) == outcomes(s_hidden.logger)
    assert len(p_hidden.logger.read_episodes()) == 12 * len(SEEDS)  # 4 initial + 2 x 4 new designs


def test_search_batches_a_generation_and_hidden_errors_propagate(tmp_path):
    batches = []

    class Recorder:
        def score_many(self, designs):
            batches.append([d["id"] for d in designs])
            return [0.5] * len(designs)

    import random

    from agent.designs import load_designs
    from env.common import CONFIGS_DIR

    initial = load_designs(CONFIGS_DIR / "designs" / "angle1")[:4]
    Search("real", 1, RandomProposer(random.Random(0)), Recorder(), tmp_path / "b", generations=2, per_gen=4,
           log=lambda m: None).run(initial)
    assert [len(b) for b in batches] == [4, 4, 4]

    with pytest.raises(ConnectionError):
        _search(tmp_path, "boom", 4, hidden_fails=True)


# -- the real engine + oracle simulator in threads (needs tw-make) ---------------------------------

def test_real_engine_and_oracle_parallel_match_serial(tmp_path_factory):
    pytest.importorskip("textworld")
    from env.games import make_game, tw_make_executable

    try:
        tw_make_executable()
    except FileNotFoundError:
        pytest.skip("tw-make not installed")
    from agent.designs import load_designs
    from agent.scripted import noisy_walkthrough_agent
    from env.common import CONFIGS_DIR, load_constants
    from env.real_env import RealEnv
    from env.twm_env import TWMEnv
    from llm.oracle_twm import OracleTWM

    from env.common import GAMES_DIR

    import shutil

    seeds = [1000, 1001]  # dev games: copy the generated ones if present (identical by construction)
    games = tmp_path_factory.mktemp("games")  # only these games, so the oracle's seed index stays small
    for s in seeds:
        if all((GAMES_DIR / f"{s}{ext}").exists() for ext in (".z8", ".json")):
            for f in GAMES_DIR.glob(f"{s}.*"):
                shutil.copy(f, games / f.name)
        else:
            make_game(s, games, load_constants()["tw_make"])
    designs = load_designs(CONFIGS_DIR / "designs" / "angle1")[:3]
    oracle = OracleTWM(games)

    def make_env(engine):
        # a short budget keeps the oracle (which replays the whole history per call) fast
        return RealEnv(games, step_budget=8) if engine == "real" else TWMEnv(oracle, games_dir=games, step_budget=8)

    agent = lambda d, s: noisy_walkthrough_agent(games, s, d)  # noqa: E731
    runs = tmp_path_factory.mktemp("runs")
    serial, par = RunLogger(runs / "serial"), RunLogger(runs / "par")
    evaluate(designs, seeds, ENGINES, make_env, agent, serial, "dev", log=lambda m: None)
    evaluate(designs, seeds, ENGINES, make_env, agent, par, "dev", log=lambda m: None, workers=4)
    assert outcomes(par) == outcomes(serial)
    o = outcomes(par)
    assert any(r[3] for r in o) and not all(r[3] for r in o)  # both wins and losses were played
    # the oracle simulator reproduces the real engine game by game, also in threads
    real = {(r[0], r[1]): r[3:] for r in o if r[2] == "real"}
    assert all(real[(r[0], r[1])] == r[3:] for r in o if r[2] == "sim")


# -- Angle 3 reusing Angle 1's episodes for the initial archive -------------------------------------

def test_reuse_copies_initial_episodes_and_nothing_is_replayed(tmp_path):
    from search.reuse import copy_episodes

    src = RunLogger(tmp_path / "angle1")
    evaluate([{"id": "d01"}, {"id": "d03"}], SEEDS, ENGINES, FakeEnv, lambda d, s: FakeAgent(d["id"], s), src, "search",
             log=lambda m: None)
    dst = RunLogger(tmp_path / "angle3")
    assert copy_episodes(src.run_dir, dst, ["d01", "d03"], SEEDS[:5], "sim") == 10
    assert copy_episodes(src.run_dir, dst, ["d01", "d03"], SEEDS[:5], "sim") == 0  # idempotent on resume

    class MustNotPlay(FakeAgent):
        def act(self, obs):
            raise AssertionError("a copied game was replayed")

    scorer = EpisodeScorer("sim", FakeEnv, lambda d, s: MustNotPlay(d["id"], s), dst, SEEDS[:5], "search",
                           log=lambda m: None, workers=3)
    expected = [sum(wins(d, s) for s in SEEDS[:5]) / 5 for d in ("d01", "d03")]
    assert scorer.score_many([{"id": "d01"}, {"id": "d03"}]) == expected
    eps = dst.read_episodes()
    assert all(e["copied_from"] == "angle1" and e["engine"] == "sim" for e in eps)
    steps = [json.loads(x) for x in dst.steps_path.read_text().splitlines()]
    assert {s["attempt_id"] for s in steps} == {e["attempt_id"] for e in eps}


def test_reuse_refuses_a_mismatched_source():
    from search.reuse import check_source

    base = {"run_id": "angle1_search", "agent": "llm", "agent_model": "gemma", "temperature": 0, "step_budget": 20,
            "history_window": 8, "seeds_file_hash": "h", "split": "search", "twm_model": "twm",
            "engines": ["real", "sim"]}
    check_source(base, dict(base), ["sim", "real"], True)
    for change in ({"agent_model": "other"}, {"step_budget": 30}, {"twm_model": "other"}, {"split": "fresh"}):
        with pytest.raises(SystemExit, match="refusing"):
            check_source(base, {**base, **change}, ["sim", "real"], True)
    with pytest.raises(SystemExit, match="designs"):
        check_source(base, dict(base), ["real"], False)
    with pytest.raises(SystemExit, match="engines"):
        check_source({**base, "engines": ["real"]}, dict(base), ["sim"], True)
