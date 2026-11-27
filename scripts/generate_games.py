"""Generate TextWorld games (games/<seed>.z8) for the seeds in configs/seeds.json.

Commit this script, not the game files; anyone can regenerate identical games.

    uv run python scripts/generate_games.py --split dev
    uv run python scripts/generate_games.py --split search fresh test --jobs 8
    uv run python scripts/generate_games.py --seeds 2000 2001
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import GAMES_DIR, load_constants, load_seeds  # noqa: E402
from env.games import describe_game, make_game  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--split", nargs="+", help="split name(s) from seeds.json, or 'all'")
    g.add_argument("--seeds", nargs="+", type=int, help="explicit seeds")
    ap.add_argument("--games-dir", type=Path, default=GAMES_DIR)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="regenerate games that already exist")
    args = ap.parse_args()

    import textworld

    tw = load_constants()["tw_make"]
    splits = load_seeds()
    seed_split: dict[int, str] = {s: name for name, seeds in splits.items() for s in seeds}
    if args.seeds:
        seeds = args.seeds
    else:
        names = list(splits) if "all" in args.split else args.split
        unknown = set(names) - set(splits)
        if unknown:
            sys.exit(f"unknown split(s): {sorted(unknown)}; have {sorted(splits)}")
        seeds = [s for n in names for s in splits[n]]

    manifest_path = args.games_dir / "manifest.json"
    args.games_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        "textworld_version": textworld.__version__, "tw_make": tw, "games": {}}
    if manifest.get("tw_make") != tw:
        sys.exit(f"{manifest_path} was made with different tw-make settings {manifest.get('tw_make')}; "
                 "use a fresh --games-dir")

    failures = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(make_game, s, args.games_dir, tw, args.force, False): s for s in seeds}
        for i, fut in enumerate(as_completed(futs), 1):
            s = futs[fut]
            try:
                entry = describe_game(fut.result(), args.games_dir)  # main thread only
                entry["split"] = seed_split.get(s)
                manifest["games"][str(s)] = entry
                print(f"[{i}/{len(seeds)}] seed {s}: quest_length={entry['quest_length']} "
                      f"walkthrough={entry['walkthrough_len']}")
            except Exception as e:  # keep going; report at the end
                failures.append((s, str(e)))
                print(f"[{i}/{len(seeds)}] seed {s}: FAILED", file=sys.stderr)

    manifest["games"] = dict(sorted(manifest["games"].items(), key=lambda kv: int(kv[0])))
    manifest_path.write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"manifest: {manifest_path} ({len(manifest['games'])} games)")
    if failures:
        for s, err in failures:
            print(f"seed {s}: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
