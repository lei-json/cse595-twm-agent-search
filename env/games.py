"""TextWorld game generation (tw-make) shared by scripts/generate_games.py and the tests."""

from __future__ import annotations

import hashlib
import random
import shutil
import subprocess
import sys
from pathlib import Path


def quest_length_for_seed(seed: int, qmin: int, qmax: int) -> int:
    """Deterministic per-seed quest length in [qmin, qmax]."""
    return random.Random(seed).randint(qmin, qmax)


def game_path(games_dir: Path, seed: int) -> Path:
    return Path(games_dir) / f"{seed}.z8"


def tw_make_executable() -> str:
    exe = shutil.which("tw-make")
    if exe:
        return exe
    candidate = Path(sys.executable).parent / "tw-make"
    if candidate.exists():
        return str(candidate)
    raise FileNotFoundError("tw-make not found; install TextWorld (`uv sync`).")


def tw_make_args(seed: int, out: Path, tw: dict) -> list[str]:
    """tw-make arguments for one seed. `tw` is configs/constants.json's "tw_make" block.

    challenge "tw-simple" (the current setting): TextWorld's built-in simple game, the family Word2World's
    simulator was trained on. Otherwise (the original setting): `custom` worlds with a per-seed quest length."""
    if tw.get("challenge") == "tw-simple":
        game = ["tw-simple", "--rewards", tw["rewards"], "--goal", tw["goal"]]
    else:
        ql = quest_length_for_seed(seed, tw["quest_length_min"], tw["quest_length_max"])
        game = ["custom", "--world-size", str(tw["world_size"]), "--nb-objects", str(tw["nb_objects"]),
                "--quest-length", str(ql), "--theme", tw["theme"]]
    return [*game, "--seed", str(seed), "--output", str(out), "-f", "--silent"]


def make_game(seed: int, games_dir: Path, tw: dict, force: bool = False, describe: bool = True) -> dict:
    """Generate games/<seed>.z8 (+ .json sidecar) and return a manifest entry.

    describe=False skips reading the walkthrough (textworld.Game.load is NOT thread-safe,
    so worker threads must pass describe=False and call describe_game() afterwards)."""
    games_dir = Path(games_dir)
    games_dir.mkdir(parents=True, exist_ok=True)
    out = game_path(games_dir, seed)
    args = tw_make_args(seed, out, tw)
    if force or not out.exists():
        proc = subprocess.run([tw_make_executable(), *args], capture_output=True, text=True)
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(f"tw-make failed for seed {seed}:\n{proc.stdout}\n{proc.stderr}")
    entry = {
        "seed": seed,
        "quest_length": int(args[args.index("--quest-length") + 1]) if "--quest-length" in args else None,
        "tw_make_args": [a if a != str(out) else out.name for a in args],
        "z8_sha1": hashlib.sha1(out.read_bytes()).hexdigest(),
    }
    return describe_game(entry, games_dir) if describe else entry


def describe_game(entry: dict, games_dir: Path) -> dict:
    entry["walkthrough_len"] = len(load_walkthrough(game_path(games_dir, entry["seed"])))
    return entry


def load_walkthrough(z8_path: Path) -> list[str]:
    """The game's reference solution. PRIVILEGED: tests and smoke runs only, never for real agents."""
    import textworld

    from env.common import TEXTWORLD_LOCK

    with TEXTWORLD_LOCK:
        return list(textworld.Game.load(str(Path(z8_path).with_suffix(".json"))).walkthrough)
