"""The four success-vs-termination cases (Member A, item 4), using a fake engine so they
run without TextWorld. tests/test_real_env_integration.py repeats them on a real game."""

import pytest

from env.common import QUIT_OBSERVATION, classify_end, is_quit_action
from env.real_env import RealEnv, clean_initial_observation, clean_observation


class FakeEngine:
    """Mimics TextworldGymEnv: reset() -> (raw, infos); step(cmd) -> (raw, score, done, infos).
    `outcomes` maps a command to (won, lost)."""

    def __init__(self, outcomes=None):
        self.outcomes = outcomes or {}
        self.received = []

    def reset(self):
        return "\n-= Kitchen =-\nYou are in a kitchen.\n\n>", {"won": False, "lost": False, "objective": "Eat the apple."}

    def step(self, cmd):
        self.received.append(cmd)
        won, lost = self.outcomes.get(cmd, (False, False))
        return f"\nYou {cmd}.\n\n>   -= Kitchen =-0/1", int(won), won or lost, {"won": won, "lost": lost}

    def close(self):
        pass


def make_env(outcomes=None, budget=5):
    engine = FakeEngine(outcomes)
    return RealEnv(step_budget=budget, _inner_factory=lambda seed: engine), engine


# ---- the four required cases ----------------------------------------------------------

@pytest.mark.parametrize("action", ["quit", "QUIT", "I'm done", "i’m done.", "  done ", '"give up"', "exit"])
def test_quit_is_not_success(action):
    env, engine = make_env()
    env.reset(1)
    obs, won, lost, done = env.step(action)
    assert (won, lost, done) == (False, False, True)
    assert env.end_reason == "quit"
    assert obs == QUIT_OBSERVATION
    assert engine.received == []  # quit never reaches the engine


def test_budget_exhausted_is_not_success():
    env, _ = make_env(budget=5)
    env.reset(1)
    results = [env.step("look") for _ in range(5)]
    assert [r[3] for r in results] == [False] * 4 + [True]
    assert not any(r[1] for r in results)
    assert env.end_reason == "budget" and env.steps_used == 5


def test_lost_is_not_success():
    env, _ = make_env({"eat poison": (False, True)})
    env.reset(1)
    obs, won, lost, done = env.step("eat poison")
    assert (won, lost, done) == (False, True, True)
    assert env.end_reason == "lost"


def test_goal_completed_is_success():
    env, _ = make_env({"eat apple": (True, False)})
    env.reset(1)
    env.step("look")
    obs, won, lost, done = env.step("eat apple")
    assert (won, lost, done) == (True, False, True)
    assert env.end_reason == "won"


def test_win_on_last_budget_step_counts_as_won():
    env, _ = make_env({"eat apple": (True, False)}, budget=2)
    env.reset(1)
    env.step("look")
    assert env.step("eat apple")[1] is True
    assert env.end_reason == "won"


# ---- interface behaviour --------------------------------------------------------------

def test_step_after_done_raises():
    env, _ = make_env()
    env.reset(1)
    env.step("quit")
    with pytest.raises(RuntimeError):
        env.step("look")


def test_step_before_reset_raises():
    env, _ = make_env()
    with pytest.raises(RuntimeError):
        env.step("look")


def test_reset_returns_obs_and_goal_only():
    env, _ = make_env()
    obs, goal = env.reset(1)
    assert goal == "Eat the apple."
    assert obs == "-= Kitchen =-\nYou are in a kitchen."


def test_reset_starts_fresh_episode():
    env, _ = make_env(budget=2)
    env.reset(1)
    env.step("look")
    env.step("look")
    env.reset(1)
    assert env.steps_used == 0 and env.end_reason is None and not env.done


# ---- pure helpers ---------------------------------------------------------------------

def test_classify_end_priority():
    assert classify_end(True, False, False, 20, 20) == (True, "won")
    assert classify_end(False, True, False, 1, 20) == (True, "lost")
    assert classify_end(False, False, True, 1, 20) == (True, "quit")
    assert classify_end(False, False, False, 20, 20) == (True, "budget")
    assert classify_end(False, False, False, 19, 20) == (False, None)


@pytest.mark.parametrize("action,expected", [
    ("quit", True), ("Quit.", True), ("I am done", True), ("go north", False),
    ("open door", False), ("take quilt", False), ("", False),
])
def test_is_quit_action(action, expected):
    assert is_quit_action(action) is expected


def test_clean_observation_strips_status_bar_and_prompt():
    raw = "\nYou open the gate.\n\n\n>                                   -= Scullery =-0/3"
    assert clean_observation(raw) == "You open the gate."
    assert clean_observation("\nAre you sure you want to quit?          -= Attic =-1/12") == \
        "Are you sure you want to quit?"


def test_clean_initial_observation_strips_banner_and_objective():
    raw = ("\n\n   ________  ________\n  |        \\|        \\\n   \\$$$$$$$$| $$$$$$$$\n\n"
           "Your task: take the hat.\n\n-= Attic =-\nAn attic.\n\n>      -= Attic =-0/1")
    assert clean_initial_observation(raw, "Your task: take the hat.") == "-= Attic =-\nAn attic."


@pytest.mark.parametrize("obs,expected", [
    ("You can't go that way.", True),
    ("You can't see any such thing.", True),
    ("That's not a verb I recognise.", True),
    ("You have to open the portal first.", True),
    ("That doesn't seem to fit the lock.", True),
    ("You open the gate.", False),
    ("-= Parlor =-\nYou hear a noise, but you can't see anything other than a desk.", False),
    ("", False),
])
def test_is_rejected(obs, expected):
    from env.common import is_rejected

    assert is_rejected(obs) is expected
