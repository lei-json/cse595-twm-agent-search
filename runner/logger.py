"""Minimal JSONL run logger implementing the agreed log format ("What to track").

runs/<run_id>/
  manifest.json    one per run (frozen constants, models, git commit, seeds hash, times)
  steps.jsonl      one record per environment step
  episodes.jsonl   one record per finished game

Files are append-only and never edited by hand. Every step/episode record carries an
`attempt_id`; an episode interrupted mid-game leaves orphan steps whose attempt_id has
no episode record, and analysis code should drop them (see runner.tables).

Member D owns the shared logger; this one can be replaced as long as the format holds.
"""

from __future__ import annotations

import json
import platform
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

from env.common import ROOT

# Manifest fields that must not change when a run is resumed.
FROZEN_MANIFEST_FIELDS = (
    "angle", "agent_model", "twm_model", "temperature", "step_budget", "history_window",
    "seeds_file_hash", "split", "designs_hash",
)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def git_commit() -> str | None:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except Exception:
        return None


class RunLogger:
    def __init__(self, run_dir: str | Path):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.run_dir / "manifest.json"
        self.steps_path = self.run_dir / "steps.jsonl"
        self.episodes_path = self.run_dir / "episodes.jsonl"
        self._lock = threading.Lock()  # games in worker threads append to the same files

    # -- manifest ------------------------------------------------------------------------
    def start(self, manifest: dict) -> dict:
        """Create the manifest, or on resume check frozen fields match and record the resume."""
        if self.manifest_path.exists():
            old = json.loads(self.manifest_path.read_text())
            diffs = {k: (old.get(k), manifest.get(k)) for k in FROZEN_MANIFEST_FIELDS
                     if old.get(k) != manifest.get(k)}
            if diffs:
                raise RuntimeError(f"refusing to resume {self.run_dir}: frozen fields changed {diffs}")
            old.setdefault("resumed_at", []).append(now_iso())
            old["end_time"] = None
            self._write_manifest(old)
            return old
        m = {
            **manifest,
            "git_commit": git_commit(),
            "platform": f"{platform.system()} {platform.machine()} py{platform.python_version()}",
            "start_time": now_iso(),
            "end_time": None,
        }
        self._write_manifest(m)
        return m

    def finish(self, **extra) -> None:
        m = json.loads(self.manifest_path.read_text())
        m.update(extra)
        m["end_time"] = now_iso()
        self._write_manifest(m)

    def _write_manifest(self, m: dict) -> None:
        self.manifest_path.write_text(json.dumps(m, indent=2) + "\n")

    # -- records ---------------------------------------------------------------------------
    def log_step(self, record: dict) -> None:
        self._append(self.steps_path, record)

    def log_episode(self, record: dict) -> None:
        self._append(self.episodes_path, record)

    def _append(self, path: Path, record: dict) -> None:
        line = json.dumps(record, ensure_ascii=False) + "\n"
        with self._lock, path.open("a") as f:
            f.write(line)
            f.flush()

    def read_episodes(self) -> list[dict]:
        if not self.episodes_path.exists():
            return []
        return [json.loads(line) for line in self.episodes_path.read_text().splitlines() if line.strip()]

    def completed(self) -> set[tuple[str, int, str]]:
        """(design_id, seed, engine) triples that already have an episode record."""
        return {(e["design_id"], int(e["seed"]), e["engine"]) for e in self.read_episodes()}
