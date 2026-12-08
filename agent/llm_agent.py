"""The configurable LLM agent (Member C, Part 1): Agent(config, llm).

Every design shares this backbone, action grammar, step budget and success definition; the
design config only switches modules on/off:
  planning        one LLM call before step 1 writes a short plan, kept in the prompt
  react           each step asks for "Thought: ... Action: ..." (off: "Action: ..." only)
  reflection      when the observation signals failure, one call writes a one-line lesson
  memory          a short notepad ("Location: kitchen. Carrying: key.") updated after each step
  validity_check  regex check against the action grammar; one call rewrites an invalid action
  strategy        free text inserted into the system prompt

The agent sees ONLY observations and the goal: never admissible_commands (Step 0, item 3).
Actions are parsed defensively: text after the last "Action:", quotes/punctuation stripped,
falling back to "look" (counted as a parse failure).
"""

from __future__ import annotations

import re

from agent.designs import validate_design
from env.common import is_rejected, load_constants

FALLBACK_ACTION = "look"
MAX_LESSONS = 3

GRAMMAR_TEXT = """look
inventory
go <north|south|east|west>
examine <thing>
take <thing>
take <thing> from <container or supporter>
drop <thing>
put <thing> on <supporter>
insert <thing> into <container>
open <container or door>
close <container or door>
unlock <container or door> with <key>
lock <container or door> with <key>
eat <food>"""

_X = r"[a-z0-9][a-z0-9 '\-]*"
GRAMMAR_PATTERNS = [re.compile(p) for p in (
    r"look",
    r"inventory",
    r"(go )?(north|south|east|west)",
    rf"examine {_X}",
    rf"take {_X}( from {_X})?",
    rf"drop {_X}",
    rf"put {_X} on {_X}",
    rf"insert {_X} into {_X}",
    rf"(open|close) {_X}",
    rf"(unlock|lock) {_X} with {_X}",
    rf"eat {_X}",
)]

_ACTION_RE = re.compile(r"action\s*:\s*", re.IGNORECASE)


def clean_command(text: str) -> str:
    c = text.strip().splitlines()[0] if text.strip() else ""
    c = re.sub(r"^[>\-\*\s`\"']+", "", c)
    c = re.sub(r"[\s`\"'*.!?;:,]+$", "", c)  # trailing quotes/backticks/punctuation, in any order
    c = re.sub(r"\s+", " ", c)
    return c.lower()


def parse_action(text: str, require_prefix: bool = True) -> str | None:
    """Command after the last 'Action:' (same line, or the next non-empty line)."""
    text = text or ""
    matches = list(_ACTION_RE.finditer(text))
    if matches:
        rest = text[matches[-1].end():]
        lines = [ln for ln in rest.splitlines() if ln.strip()]
        cand = clean_command(lines[0]) if lines else ""
    elif not require_prefix:
        cand = clean_command(text)
    else:
        return None
    return cand or None


def is_valid_command(action: str) -> bool:
    a = (action or "").strip().lower()
    return any(p.fullmatch(a) for p in GRAMMAR_PATTERNS)


def _room_from(obs: str) -> str | None:
    m = re.search(r"-= (.+?) =-", obs or "")
    return m.group(1).strip().lower() if m else None


class Agent:
    def __init__(self, config: dict, llm, history_window: int | None = None, max_tokens: int = 512):
        self.config = validate_design(dict(config))
        self.llm = llm
        self.history_window = int(history_window if history_window is not None
                                  else load_constants()["history_window"])
        self.max_tokens = max_tokens
        self._reset_state()

    # -- Agent interface ---------------------------------------------------------------
    def reset(self, observation: str, goal: str) -> None:
        self._reset_state()
        self.goal = goal
        self.initial_observation = observation
        room = _room_from(observation)
        self.notepad = f"Location: {room or 'unknown'}. Carrying: nothing."
        if self.config["planning"]:
            res = self._call([
                {"role": "system", "content": self._system_prompt()},
                {"role": "user", "content": (
                    f"Goal: {goal}\n\nStarting observation:\n{observation}\n\n"
                    "Before acting, write a short numbered plan (at most 6 steps) of the commands or "
                    "subgoals needed to complete the goal. Reply with the plan only.")},
            ], "plan", max_tokens=200)
            self.plan = res.strip()

    def act(self, observation: str) -> tuple[str, dict]:
        first = self.last_action is None
        if not first:
            self.history.append((self.last_action, observation))
            if self.config["reflection"] and self._signals_failure(observation):
                self._reflect(self.last_action, observation)
            if self.config["memory"]:
                self._update_memory(self.last_action, observation)
        self.prev_observation = observation

        raw = self._call(self._step_messages(observation), "action")
        action = parse_action(raw)
        parse_failed = action is None
        if parse_failed:
            action = FALLBACK_ACTION

        rewritten = False
        if self.config["validity_check"] and not parse_failed and not is_valid_command(action):
            fixed = parse_action(self._call([
                {"role": "system", "content": self._system_prompt()},
                {"role": "user", "content": (
                    f"The command \"{action}\" does not fit the game's command grammar.\n"
                    f"Valid command forms:\n{GRAMMAR_TEXT}\n\nCurrent observation:\n{observation}\n\n"
                    "Rewrite it as ONE valid command with the same intent. Reply as:\nAction: <command>")},
            ], "validity", max_tokens=40), require_prefix=False)
            if fixed and is_valid_command(fixed) and fixed != action:
                action, rewritten = fixed, True

        self.last_action = action
        info = {
            "agent_raw_output": raw,
            "llm_calls": self._pending["calls"],
            "module_calls": dict(self._pending["modules"]),
            "module_outputs": dict(self._pending["outputs"]),
            "agent_tokens_in": self._pending["tokens_in"],
            "agent_tokens_out": self._pending["tokens_out"],
            "parse_failed": parse_failed,
            "action_rewritten": rewritten,
        }
        self._pending = self._empty_pending()
        return action, info

    # -- modules -----------------------------------------------------------------------
    def _signals_failure(self, observation: str) -> bool:
        return is_rejected(observation) or (
            self.prev_observation is not None and observation.strip() == self.prev_observation.strip()
            and self.last_action not in ("look", "inventory"))

    def _reflect(self, action: str, observation: str) -> None:
        lesson = self._call([
            {"role": "system", "content": self._system_prompt()},
            {"role": "user", "content": (
                f"Goal: {self.goal}\nThe command \"{action}\" failed or changed nothing. The game replied:\n"
                f"{observation}\n\nWrite ONE short sentence: a lesson that avoids repeating this mistake.")},
        ], "reflect", max_tokens=60)
        lesson = lesson.strip().splitlines()[0] if lesson.strip() else ""
        if lesson:
            self.lessons = (self.lessons + [lesson])[-MAX_LESSONS:]

    def _update_memory(self, action: str, observation: str) -> None:
        note = self._call([
            {"role": "system", "content": "You keep a two-field notepad for a text adventure player."},
            {"role": "user", "content": (
                f"Previous notepad: {self.notepad}\nLast command: {action}\nResult:\n{observation}\n\n"
                "Write the updated notepad exactly as: Location: <room>. Carrying: <items, or nothing>.\n"
                "Reply with the notepad line only.")},
        ], "memory", max_tokens=60)
        line = next((ln.strip() for ln in note.splitlines() if "location" in ln.lower()), "")
        if line:
            self.notepad = line

    # -- prompts -------------------------------------------------------------------------
    def _system_prompt(self) -> str:
        s = ("You are an agent playing a text adventure game (TextWorld). Each turn you read the latest "
             "observation and issue exactly one command.\n"
             f"Valid command forms:\n{GRAMMAR_TEXT}\n"
             "Use object names exactly as they appear in the observations. The game is won only by "
             "completing the goal; saying you are done does not win.")
        if self.config["strategy"]:
            s += f"\nStrategy: {self.config['strategy']}"
        return s

    def _step_messages(self, observation: str) -> list[dict]:
        parts = [f"Goal: {self.goal}", f"Starting observation:\n{self.initial_observation}"]
        if self.plan:
            parts.append(f"Your plan:\n{self.plan}")
        if self.config["memory"]:
            parts.append(f"Notepad: {self.notepad}")
        if self.lessons:
            parts.append("Lessons from failed commands:\n" + "\n".join(f"- {x}" for x in self.lessons))
        recent = self.history[-self.history_window:] if self.history_window > 0 else []
        if recent:
            parts.append("Recent history (oldest first):\n" + "\n".join(f"> {a}\n{o}" for a, o in recent))
        parts.append(f"Current observation:\n{observation}")
        if self.config["react"]:
            parts.append("Respond in exactly this format (keep the Thought to one or two sentences):\n"
                         "Thought: <brief reasoning>\nAction: <one command>")
        else:
            parts.append("Respond with only:\nAction: <one command>")
        return [{"role": "system", "content": self._system_prompt()},
                {"role": "user", "content": "\n\n".join(parts)}]

    # -- plumbing -----------------------------------------------------------------------
    def _call(self, messages: list[dict], module: str, max_tokens: int | None = None) -> str:
        res = self.llm.chat(messages, max_tokens=max_tokens or self.max_tokens)
        p = self._pending
        p["calls"] += 1
        p["tokens_in"] += res.tokens_in
        p["tokens_out"] += res.tokens_out
        if module != "action":
            p["modules"][module] += 1
            p["outputs"][module] = res.text
        return res.text

    @staticmethod
    def _empty_pending() -> dict:
        return {"calls": 0, "tokens_in": 0, "tokens_out": 0,
                "modules": {"plan": 0, "reflect": 0, "memory": 0, "validity": 0}, "outputs": {}}

    def _reset_state(self) -> None:
        self.goal = ""
        self.initial_observation = ""
        self.plan: str | None = None
        self.notepad = ""
        self.lessons: list[str] = []
        self.history: list[tuple[str, str]] = []
        self.last_action: str | None = None
        self.prev_observation: str | None = None
        self._pending = self._empty_pending()


_DEFAULT_LLM = None


def make_agent(design: dict, llm=None) -> Agent:
    """Factory used by the runners: one fresh Agent per episode, sharing one LLM client."""
    global _DEFAULT_LLM
    if llm is None:
        if _DEFAULT_LLM is None:
            from llm.client import build_llm

            _DEFAULT_LLM = build_llm("AGENT", temperature=load_constants()["temperature"])
        llm = _DEFAULT_LLM
    return Agent(design, llm)
