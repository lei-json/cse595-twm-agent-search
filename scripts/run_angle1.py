"""Angle 1 (RQ1, Member A): fixed-pool ranking. A thin wrapper around scripts/run_eval.py with
Angle-1 defaults: the 12 designs in configs/designs/angle1 x the 30 search seeds x {real, sim}.

  uv run python scripts/run_angle1.py --run-id angle1_search                       # real LLM agent + TWM
  uv run python scripts/run_angle1.py --split dev --agent noisy-walkthrough --twm oracle --run-id smoke
Then:
  uv run python scripts/analyze_angle1.py --run-id angle1_search   # tau_b, regret, disagreement + CIs
  uv run python scripts/plot_figure1.py --run-id angle1_search
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_eval import main  # noqa: E402

if __name__ == "__main__":
    main(defaults={"angle": "1", "designs": [Path("configs/designs/angle1")], "split": "search",
                   "engines": "real,sim", "run_id": "angle1_search"})
