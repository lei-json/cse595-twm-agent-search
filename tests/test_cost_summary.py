"""scripts/cost_summary.py: per-engine cost table from logs; copied episodes are not counted twice."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cost_summary import run_costs, summarize  # noqa: E402


def _write(run: Path, eps: list[dict], steps: list[dict]) -> None:
    run.mkdir(parents=True)
    (run / "episodes.jsonl").write_text("".join(json.dumps(e) + "\n" for e in eps))
    (run / "steps.jsonl").write_text("".join(json.dumps(s) + "\n" for s in steps))
    (run / "manifest.json").write_text(json.dumps({"workers": 4, "session_games_per_hour": 100.0}))


def test_cost_summary(tmp_path):
    base = {"design_id": "d01", "steps_used": 2, "wall_clock_s": 10.0, "env_time_s": 1.0, "agent_time_s": 9.0,
            "agent_calls": 3, "agent_tokens_in": 300, "agent_tokens_out": 30}
    eps = [base | {"attempt_id": "r", "seed": 1, "engine": "real", "won": True, "twm_calls": 0,
                   "twm_tokens_in": 0, "twm_tokens_out": 0},
           base | {"attempt_id": "s", "seed": 1, "engine": "sim", "won": False, "wall_clock_s": 30.0,
                   "twm_calls": 2, "twm_tokens_in": 2000, "twm_tokens_out": 100},
           base | {"attempt_id": "c", "seed": 2, "engine": "real", "won": False, "twm_calls": 0,
                   "twm_tokens_in": 0, "twm_tokens_out": 0, "copied_from": "angle1_search"}]
    steps = [{"attempt_id": "r", "module_calls": {"plan": 1, "reflect": 0, "memory": 1, "validity": 0}},
             {"attempt_id": "r", "module_calls": {"plan": 0, "reflect": 1, "memory": 1, "validity": 0}},
             {"attempt_id": "c", "module_calls": {"plan": 5, "reflect": 5, "memory": 5, "validity": 5}}]
    _write(tmp_path / "run1", eps, steps)
    df = run_costs(tmp_path / "run1")
    assert sorted(df["attempt_id"]) == ["r", "s"]  # the copied episode is skipped
    assert set(df.loc[df["engine"] == "real", "simulator"]) == {""}
    by = summarize(df, ["engine"]).set_index("engine")
    assert by.loc["real", "n_games"] == 1 and by.loc["real", "mean_calls_memory"] == 2
    assert by.loc["sim", "mean_twm_tokens_in"] == 2000 and by.loc["sim", "mean_wall_clock_s"] == 30.0
