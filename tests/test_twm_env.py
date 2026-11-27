"""Member D's TWMEnv: Word2World message protocol, [SUCCESS] parsing, shared termination rules."""

import pytest

pytest.importorskip("textworld")

from env.common import QUIT_OBSERVATION, load_constants  # noqa: E402
from env.games import load_walkthrough, make_game, tw_make_executable  # noqa: E402
from env.real_env import RealEnv  # noqa: E402
from env.twm_env import TWMEnv, build_system_message, parse_twm_output  # noqa: E402
from llm.fake import FakeLLM  # noqa: E402
from llm.oracle_twm import OracleTWM  # noqa: E402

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


def test_parse_twm_output():
    assert parse_twm_output("You win.\n>  -= Attic =-1/5 [SUCCESS]") == ("You win.\n>  -= Attic =-1/5", True)
    assert parse_twm_output("You open the box.") == ("You open the box.", False)


def test_system_message_format():
    assert build_system_message("RAW", ["take key", "look"]) == "RAW\nAVAILABLE ACTIONS: look, take key"


def test_reset_matches_real_env_and_protocol(games_dir):
    llm = FakeLLM(["\nYou open it.\n\n\n>          -= Attic =-0/2"])
    sim, real = TWMEnv(llm, games_dir, step_budget=20), RealEnv(games_dir, step_budget=20)
    assert sim.reset(SEED) == real.reset(SEED)  # agent sees identical opening obs + goal
    system = sim.messages[0]
    assert system["role"] == "system" and "\nAVAILABLE ACTIONS: " in system["content"]
    assert system["content"].startswith("\n\n\n")  # raw text incl. banner, as in Word2World's contexts
    obs, won, lost, done = sim.step("open box")
    assert obs == "You open it." and (won, lost, done) == (False, False, False)
    assert [m["role"] for m in llm.calls[0]] == ["system", "user"] and llm.calls[0][1]["content"] == "open box"
    assert sim.messages[-1] == {"role": "assistant", "content": "\nYou open it.\n\n\n>          -= Attic =-0/2"}
    assert sim.last_step_stats["twm_calls"] == 1


def test_success_marker_ends_episode(games_dir):
    sim = TWMEnv(FakeLLM(["\nYou win!\n>  -= Attic =-1/3 [SUCCESS]"]), games_dir, step_budget=20)
    sim.reset(SEED)
    obs, won, lost, done = sim.step("take hat")
    assert won and done and sim.end_reason == "won" and "[SUCCESS]" not in obs
    assert "[SUCCESS]" not in sim.messages[-1]["content"]


def test_quit_and_budget_same_rules_as_real(games_dir):
    llm = FakeLLM(["\nNothing happens.\n>   -= Attic =-0/2"])
    sim = TWMEnv(llm, games_dir, step_budget=3)
    sim.reset(SEED)
    assert sim.step("I'm done") == (QUIT_OBSERVATION, False, False, True) and sim.end_reason == "quit"
    assert llm.calls == []  # quit never reaches the TWM
    sim.reset(SEED)
    results = [sim.step("look") for _ in range(3)]
    assert results[-1][3] and not results[-1][1] and sim.end_reason == "budget"


def test_oracle_twm_reproduces_real_engine(games_dir):
    sim = TWMEnv(OracleTWM(games_dir), games_dir, step_budget=20)
    real = RealEnv(games_dir, step_budget=20)
    sim.reset(SEED)
    real.reset(SEED)
    for a in ["look", "xyzzy"] + load_walkthrough(games_dir / f"{SEED}.z8"):
        assert sim.step(a) == real.step(a)
    assert sim.end_reason == real.end_reason == "won"
