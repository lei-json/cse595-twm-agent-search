"""Generate and freeze configs/seeds.json (Step 0, item 6): disjoint game-seed splits.

    uv run python scripts/make_seeds.py            # refuses to overwrite an existing file
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import SEEDS_PATH, seeds_file_hash  # noqa: E402

# split -> (first seed, count). Ranges never overlap.
SPLITS = {
    "dev": (1000, 20),  # debugging wrapper / adapter / prompts, pilot
    "search": (2000, 30),  # scoring candidates in Angles 1-3
    "fresh": (3000, 30),  # validation: re-scoring winners on fresh games (Angle 2)
    "test": (4000, 100),  # held-out final real comparisons
}


def build() -> dict:
    return {
        "_comment": "Frozen game-seed splits. Never edit: every run records this file's sha1.",
        "splits": {name: list(range(start, start + n)) for name, (start, n) in SPLITS.items()},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=SEEDS_PATH)
    ap.add_argument("--force", action="store_true", help="overwrite an existing seeds file")
    args = ap.parse_args()
    if args.out.exists() and not args.force:
        sys.exit(f"{args.out} already exists (frozen). Use --force only if the team agreed to re-freeze.")
    data = build()
    seen: set[int] = set()
    for seeds in data["splits"].values():
        assert not seen & set(seeds), "splits overlap"
        seen |= set(seeds)
    args.out.write_text(json.dumps(data, indent=1) + "\n")
    print(f"wrote {args.out} ({seeds_file_hash(args.out)})")


if __name__ == "__main__":
    main()
