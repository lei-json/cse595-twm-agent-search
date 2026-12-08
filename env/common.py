"""Shared, engine-independent helpers used by BOTH RealEnv and TWMEnv.

Both engines must terminate episodes with identical rules, so the quit detection
and the end-of-episode classification live here rather than inside one engine.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS_DIR = ROOT / "configs"
CONSTANTS_PATH = CONFIGS_DIR / "constants.json"
SEEDS_PATH = CONFIGS_DIR / "seeds.json"
GAMES_DIR = ROOT / "games"
RUNS_DIR = ROOT / "runs"

END_REASONS = ("won", "lost", "budget", "quit")

# TextWorld's Python layer (gym registry, Game.load, engine setup) is not thread-safe. Every call into
# TextWorld holds this lock, so games can run in worker threads (runner.batch --workers). Engine calls
# take milliseconds, so serialising them costs nothing next to the LLM calls. Re-entrant because the
# oracle simulator loads game contexts while it holds the lock.
TEXTWORLD_LOCK = threading.RLock()

# Observation returned when the agent quits. The command never reaches the engine
# (TextWorld would otherwise ask "Are you sure you want to quit?").
QUIT_OBSERVATION = "You quit the game."

# Actions that end the episode as a non-success. Matched after normalize_action().
QUIT_PHRASES = frozenset(
    {
        "quit",
        "q",
        "exit",
        "give up",
        "i give up",
        "done",
        "i'm done",
        "im done",
        "i am done",
        "stop",
        "end game",
    }
)

# Engine responses meaning "the command was rejected / did nothing".
REJECTION_PATTERNS = (
    "you can't",
    "you cannot",
    "i don't understand",
    "i didn't understand",
    "that's not a verb i recognise",
    "you can't see any such thing",
    "i only understood you as far as",
    "that's not something you can",
    "you need to",
    "you have to",
    "doesn't seem to fit",
    "is welded shut",
    "is locked",
)


def normalize_action(action: str) -> str:
    """Lowercase, unify apostrophes, strip surrounding quotes/punctuation, collapse spaces."""
    a = (action or "").replace("’", "'").replace("‘", "'").lower()
    a = a.strip().strip("\"'`").strip()
    a = re.sub(r"[.!?;:,]+$", "", a).strip()
    return re.sub(r"\s+", " ", a)


def is_quit_action(action: str) -> bool:
    return normalize_action(action) in QUIT_PHRASES


def classify_end(won: bool, lost: bool, quit: bool, steps_used: int, step_budget: int) -> tuple[bool, str | None]:
    """Return (done, end_reason). Success is ONLY ever `won`; every other end is a failure.

    Priority: won > lost > quit > budget. A quit never reaches the engine, so it can't
    coincide with won/lost in practice; the order just makes the function total.
    """
    if won:
        return True, "won"
    if lost:
        return True, "lost"
    if quit:
        return True, "quit"
    if steps_used >= step_budget:
        return True, "budget"
    return False, None


def is_rejected(observation: str) -> bool:
    """True if the engine rejected the command. Rejections are one short line ("You can't go that way.");
    room descriptions start with a "-= Room =-" header and their flavour text can contain the same
    phrases ("...but you can't see anything other than a desk"), so only a short first line is checked."""
    o = (observation or "").strip()
    if not o or "-= " in o:
        return False
    first = o.splitlines()[0].lower()
    return len(first) <= 120 and any(p in first for p in REJECTION_PATTERNS)


def load_constants(path: Path = CONSTANTS_PATH) -> dict:
    return json.loads(Path(path).read_text())


def load_seeds(path: Path = SEEDS_PATH) -> dict[str, list[int]]:
    data = json.loads(Path(path).read_text())
    return {k: [int(s) for s in v] for k, v in data["splits"].items()}


def seeds_file_hash(path: Path = SEEDS_PATH) -> str:
    return "sha1:" + hashlib.sha1(Path(path).read_bytes()).hexdigest()
