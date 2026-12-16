"""Reuse an earlier run's episodes for Angle 3's initial archive (`run_angle3.py --reuse-initial-from RUN`).

The initial designs (d01, d03, d06, d09) are Angle-1 designs, and Angle 1 already played them on the same
search seeds in both engines with the same models. Copying those episodes instead of replaying them saves
4 designs x seeds x (scorer + hidden) games per search, and the arms start from exactly the scores Angle 1
reports.

Copied step and episode records keep their attempt_id and get `copied_from: <source run>`; nothing in the
source run is modified. The source must match this run on every setting that affects outcomes, or the copy
is refused.
"""

from __future__ import annotations

import json
from pathlib import Path

from runner.logger import RunLogger

# Manifest fields that must agree between the source run and the Angle-3 run.
MATCH_FIELDS = ("agent", "agent_model", "temperature", "step_budget", "history_window", "seeds_file_hash", "split")


def check_source(src_manifest: dict, manifest: dict, engines: list[str], src_designs_ok: bool) -> None:
    """Raise SystemExit if the source run can't stand in for playing these games now."""
    problems = {k: (src_manifest.get(k), manifest.get(k)) for k in MATCH_FIELDS
                if src_manifest.get(k) != manifest.get(k)}
    if "sim" in engines and src_manifest.get("twm_model") != manifest.get("twm_model"):
        problems["twm_model"] = (src_manifest.get("twm_model"), manifest.get("twm_model"))
    missing = [e for e in engines if e not in (src_manifest.get("engines") or [])]
    if missing:
        problems["engines"] = (src_manifest.get("engines"), f"needs {missing}")
    if not src_designs_ok:
        problems["designs"] = "the source's designs differ from configs/designs/angle1"
    if problems:
        raise SystemExit(f"refusing to reuse {src_manifest.get('run_id')}: {problems}")


def copy_episodes(src_dir: Path, dst: RunLogger, design_ids: list[str], seeds: list[int], engine: str) -> int:
    """Copy src_dir's finished episodes (and their steps) for design_ids x seeds in `engine` into `dst`,
    skipping pairs dst already has. Returns the number of episodes copied."""
    src = RunLogger(src_dir)
    have = dst.completed()
    want = {(d, int(s)) for d in design_ids for s in seeds}
    picked: dict[tuple[str, int], dict] = {}
    for e in src.read_episodes():
        key = (e["design_id"], int(e["seed"]))
        if e["engine"] == engine and key in want and (*key, engine) not in have:
            picked.setdefault(key, e)
    if not picked:
        return 0
    attempts = {e["attempt_id"] for e in picked.values()}
    dst_attempts = set()
    if dst.steps_path.exists():  # a copy interrupted earlier may have written some steps already
        dst_attempts = {json.loads(line)["attempt_id"] for line in dst.steps_path.read_text().splitlines()
                        if line.strip()}
    tag = {"run_id": dst.run_dir.name, "copied_from": src.run_dir.name}
    for line in src.steps_path.read_text().splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec["attempt_id"] in attempts and rec["attempt_id"] not in dst_attempts:
                dst.log_step({**rec, **tag})
    for e in picked.values():  # episodes last: an interrupted copy leaves only orphan steps
        dst.log_episode({**e, **tag})
    return len(picked)
