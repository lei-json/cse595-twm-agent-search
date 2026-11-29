"""Checks the output of scripts/live_smoke_test.sh for the failure modes that only show up with real LLMs,
and projects the full study's run time from the measured speed. Exits 1 if any check FAILs.

  uv run python scripts/check_live_smoke.py --prefix zz_livesmoke
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analysis.behaviour import read_jsonl  # noqa: E402
from env.common import RUNS_DIR  # noqa: E402

# Game counts of the agreed study (docs/EXPERIMENT_CONFIG.md, plan v2); update them with that file.
FULL_GAMES = {"Angle 1 (360 games)": 360, "whole study, plan v2 (~1,410 games)": 1_410}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefix", default="zz_livesmoke")
    ap.add_argument("--max-parse-fail", type=float, default=0.20)
    ap.add_argument("--max-empty", type=float, default=0.05)
    args = ap.parse_args()

    runs = sorted(d for d in RUNS_DIR.glob(f"{args.prefix}_*") if (d / "episodes.jsonl").exists())
    eps = pd.concat([read_jsonl(d / "episodes.jsonl") for d in runs], ignore_index=True)
    steps = pd.concat([read_jsonl(d / "steps.jsonl") for d in runs], ignore_index=True)
    results: list[tuple[str, str, str]] = []

    def check(name: str, ok: bool, detail: str, warn_only: bool = False) -> None:
        results.append(("PASS" if ok else ("WARN" if warn_only else "FAIL"), name, detail))

    check("runs produced episodes", len(eps) > 0, f"{len(runs)} runs, {len(eps)} episodes, {len(steps)} steps")

    llm_steps = steps[steps["agent_llm_calls"] > 0]  # oracle agents make no LLM calls
    if len(llm_steps):
        empty = (llm_steps["agent_raw_output"].fillna("").str.strip() == "").mean()
        check("agent replies non-empty", empty <= args.max_empty,
              f"{empty:.1%} empty (thinking model? set AGENT_EXTRA_BODY reasoning_effort)")
        pf = llm_steps["parse_failed"].mean()
        check("agent replies parse (Action: ...)", pf <= args.max_parse_fail, f"{pf:.1%} parse failures")
        rw = llm_steps["action_rewritten"].mean()
        check("validity rewrites", True, f"{rw:.1%} of steps rewritten")
    else:
        check("agent is an LLM", False, "no LLM agent output found (dry run with an oracle agent?)", warn_only=True)

    sim = steps[steps["engine"] == "sim"]
    if len(sim):
        empty_sim = (sim["next_observation"].fillna("").str.strip() == "").mean()
        check("TWM answers non-empty", empty_sim <= args.max_empty, f"{empty_sim:.1%} empty TWM observations")
        e_sim, e_real = eps[eps["engine"] == "sim"], eps[eps["engine"] == "real"]
        check("TWM ever reports a win", e_sim["won"].any() or not e_real["won"].any(),
              f"sim wins {int(e_sim['won'].sum())}/{len(e_sim)}, real wins {int(e_real['won'].sum())}/{len(e_real)}",
              warn_only=True)
        check("TWM token usage logged", e_sim["twm_calls"].sum() > 0, f"{int(e_sim['twm_calls'].sum())} TWM calls")

    for d in runs:
        mlog = d / "meta_log.jsonl"
        if mlog.exists():
            recs = read_jsonl(mlog)
            check(f"meta-agent ({d.name})", True,
                  f"{len(recs)} calls, {int(sum(len(e) for e in recs['errors']))} rejected proposals/errors")
        manifest = json.loads((d / "manifest.json").read_text()) if (d / "manifest.json").exists() else {}
        if manifest.get("arm") in ("real", "sim", "random") and not d.name.endswith("_hidden"):
            check(f"final design ({d.name})", (d / "final_design.json").exists(), "final_design.json written")

    val = RUNS_DIR / f"{args.prefix}_twm_validation" / "metrics.json"
    if val.exists():
        m = json.loads(val.read_text())
        check("TWM single-step accuracy (3 conversations)", m["average_accuracy"] > 0,
              f"{m['average_accuracy']:.2f}; full check: scripts/twm_single_step_accuracy.py", warn_only=True)

    for status, name, detail in results:
        print(f"[{status}] {name}: {detail}")

    per_game = eps["wall_clock_s"].mean()
    sessions = [json.loads((d / "manifest.json").read_text()) for d in runs if (d / "manifest.json").exists()]
    sessions = [m for m in sessions if m.get("session_episodes") and m.get("session_seconds")]
    n_sess = sum(m["session_episodes"] for m in sessions)
    s_sess = sum(m["session_seconds"] for m in sessions)
    workers = sorted({m.get("workers", 1) for m in sessions})
    print(f"\nMeasured {per_game:.1f} s per game (one game's latency, incl. queueing at the servers).")
    if s_sess:
        rate = n_sess / s_sess * 3600
        print(f"Measured throughput: {rate:.0f} games/h at --workers {'/'.join(map(str, workers))}. Projection:")
        for label, n in FULL_GAMES.items():
            print(f"  {label}: {n / rate:.1f} h at this throughput, {n * per_game / 3600:.1f} h one game at a time")
    print("(Tiny smoke runs cannot keep many workers busy; the pilot with the planned --workers measures "
          "games/hour properly.)")

    if any(s == "FAIL" for s, _, _ in results):
        print("\nLIVE SMOKE TEST FAILED: fix the FAIL lines before the pilot or any experiment.")
        sys.exit(1)
    print("\nLIVE SMOKE TEST PASSED: proceed to the pilot (docs/GPU_SETUP.md step 6).")


if __name__ == "__main__":
    main()
