"""Member C's configurable agent, driven by a FakeLLM."""

import pytest

from agent.llm_agent import Agent, is_valid_command, parse_action
from llm.fake import FakeLLM

BASE = {"id": "t", "planning": False, "react": True, "reflection": False, "memory": False,
        "validity_check": False, "strategy": ""}


def design(**kw):
    return {**BASE, **kw}


@pytest.mark.parametrize("text,expected", [
    ("Thought: the key is in the box.\nAction: open box", "open box"),
    ("Action: \"take key\".", "take key"),
    ("Thought: x\nAction:\ngo east\n", "go east"),
    ("Action: open box\nThought: hmm\nAction: Take Key", "take key"),
    ("**Action:** `unlock door with key`", "unlock door with key"),
    ("I think I should open the box", None),
    ("Action:   ", None),
])
def test_parse_action(text, expected):
    assert parse_action(text) == expected


@pytest.mark.parametrize("cmd,ok", [
    ("look", True), ("go north", True), ("east", True), ("take old key from antique trunk", True),
    ("put milk on stove", True), ("insert key into box", True), ("unlock wooden door with old key", True),
    ("grab the apple", False), ("open", False), ("take key and open door", True), ("dance", False),
])
def test_grammar(cmd, ok):
    assert is_valid_command(cmd) is ok


def test_react_baseline_one_call_per_step_and_no_admissible():
    llm = FakeLLM(["Thought: open it.\nAction: open box"])
    a = Agent(design(), llm, history_window=8)
    a.reset("-= Attic =-\nAn attic.", "Take the hat.")
    action, info = a.act("-= Attic =-\nAn attic.")
    assert action == "open box" and info["llm_calls"] == 1 and not info["parse_failed"]
    prompt = "\n".join(m["content"] for m in llm.calls[0])
    assert "Thought:" in prompt and "admissible" not in prompt.lower() and "AVAILABLE ACTIONS" not in prompt


def test_parse_failure_falls_back_to_look():
    a = Agent(design(), FakeLLM(["I am not sure."]))
    a.reset("obs", "goal")
    action, info = a.act("obs")
    assert action == "look" and info["parse_failed"]


def test_react_off_asks_for_action_only():
    llm = FakeLLM(["Action: look"])
    a = Agent(design(react=False), llm)
    a.reset("obs", "goal")
    a.act("obs")
    assert "Thought" not in llm.calls[0][-1]["content"]


def test_planning_reflection_memory_validity_calls():
    def responder(messages):
        u = messages[-1]["content"]
        if "numbered plan" in u:
            return "1. open box\n2. take key"
        if "lesson" in u:
            return "Open containers before taking things from them."
        if "notepad" in u.lower() and "Previous notepad" in u:
            return "Location: attic. Carrying: nothing."
        if "does not fit" in u:
            return "Action: take apple"
        return "Thought: t\nAction: grab the apple"

    llm = FakeLLM(responder)
    a = Agent(design(planning=True, reflection=True, memory=True, validity_check=True, strategy="Be careful."), llm)
    a.reset("-= Attic =-\nAn attic.", "Eat the apple.")
    action, info = a.act("-= Attic =-\nAn attic.")
    assert action == "take apple" and info["action_rewritten"]
    assert info["module_calls"] == {"plan": 1, "reflect": 0, "memory": 0, "validity": 1}
    assert info["llm_calls"] == 3  # plan + action + validity
    action, info = a.act("You can't see any such thing.")
    assert info["module_calls"]["reflect"] == 1 and info["module_calls"]["memory"] == 1
    assert a.lessons and a.notepad.startswith("Location: attic")
    last_prompt = [c for c in llm.calls if "Respond in exactly" in c[-1]["content"]][-1]
    text = last_prompt[-1]["content"]
    assert "Your plan:" in text and "Notepad:" in text and "Lessons" in text
    assert "Strategy: Be careful." in last_prompt[0]["content"]


def test_history_window_limits_prompt():
    llm = FakeLLM(["Action: look"])
    a = Agent(design(), llm, history_window=2)
    a.reset("start", "goal")
    for i in range(5):
        a.act(f"observation number {i}")
    text = llm.calls[-1][-1]["content"]
    assert "observation number 3" in text and "observation number 1" not in text
