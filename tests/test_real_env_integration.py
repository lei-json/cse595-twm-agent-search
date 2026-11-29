"""RealEnv against a real generated TextWorld game (needs tw-make)."""

import json

import pytest

pytest.importorskip("textworld")

from agent.scripted import ScriptedAgent  # noqa: E402
from env.common import load_constants  # noqa: E402
from env.games import load_walkthrough, make_game, tw_make_executable  # noqa: E402
from env.real_env import RealEnv  # noqa: E402
from runner.episode import run_episode  # noqa: E402
from runner.logger import RunLogger  # noqa: E402

pytestmark = pytest.mark.integration
SEED = 1234

try:
    tw_make_executable()
except FileNotFoundError:
    pytest.skip("tw-make not installed", allow_module_level=True)


@pytest.fixture(scope="module")
def games_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("games")
    make_game(SEED, d, load_constants()["tw_make"])
    return d


@pytest.fixture
def env(games_dir):
    e = RealEnv(games_dir, step_budget=20)
    yield e
    e.close()


def test_walkthrough_wins(env, games_dir):
    env.reset(SEED)
    walkthrough = load_walkthrough(games_dir / f"{SEED}.z8")
    assert 1 <= len(walkthrough) < 20  # solvable within the step budget (tw-simple: 8-12 steps)
    for i, a in enumerate(walkthrough, 1):
        obs, won, lost, done = env.step(a)
        assert done == (i == len(walkthrough))
    assert won and not lost and env.end_reason == "won"


def test_budget_runs_out(env):
    env.reset(SEED)
    for _ in range(20):
        obs, won, lost, done = env.step("look")
    assert done and not won and env.end_reason == "budget"


@pytest.mark.parametrize("action", ["quit", "I'm done"])
def test_quit(env, action):
    env.reset(SEED)
    obs, won, lost, done = env.step(action)
    assert done and not won and env.end_reason == "quit"


def test_reset_is_deterministic(env):
    first = env.reset(SEED)
    env.step("look")
    assert env.reset(SEED) == first
    obs, goal = first
    assert goal and obs and "$$" not in obs and goal not in obs


def test_no_admissible_commands_leak(games_dir, tmp_path):
    env = RealEnv(games_dir, step_budget=20)
    agent = ScriptedAgent(["look", "inventory", "xyzzy"] + load_walkthrough(games_dir / f"{SEED}.z8"))
    logger = RunLogger(tmp_path / "run")
    rec = run_episode(env, agent, run_id="t", design_id="d01", seed=SEED, split="dev", logger=logger)
    assert rec["won"] and rec["end_reason"] == "won" and rec["n_rejected_actions"] >= 1
    text = logger.steps_path.read_text() + logger.episodes_path.read_text()
    assert "admissible" not in text.lower()
    steps = [json.loads(line) for line in logger.steps_path.read_text().splitlines()]
    assert [s["step"] for s in steps] == list(range(1, len(steps) + 1))
    assert steps[-1]["won"] is True


def test_same_seed_generates_same_game(tmp_path, games_dir):
    """Regenerating a seed (as teammates will) must give the same game."""
    make_game(SEED, tmp_path, load_constants()["tw_make"])
    assert load_walkthrough(tmp_path / f"{SEED}.z8") == load_walkthrough(games_dir / f"{SEED}.z8")
    a, b = RealEnv(tmp_path), RealEnv(games_dir)
    assert a.reset(SEED) == b.reset(SEED)
    a.close()
    b.close()
