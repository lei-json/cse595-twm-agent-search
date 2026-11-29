#!/usr/bin/env bash
# Offline end-to-end check of EVERY pipeline (Angles 1-4, held-out, figures) with no LLMs:
# an oracle agent (noisy walkthrough) and an oracle simulator (real engine in Word2World format).
# All runs are written as runs/zz_smoke_*, figures to runs/zz_smoke_figures/. The numbers mean nothing.
#   bash scripts/smoke_test.sh          # run
#   bash scripts/smoke_test.sh clean    # delete the smoke outputs
set -euo pipefail
cd "$(dirname "$0")/.."
P=zz_smoke
if [[ "${1:-}" == "clean" ]]; then rm -rf runs/${P}_*; echo "removed smoke outputs"; exit 0; fi
FIG=runs/${P}_figures
SMOKE=(--agent noisy-walkthrough --twm oracle --workers 4)   # threads exercise the parallel path too
N=4  # seeds per split

uv run python scripts/generate_games.py --split dev --jobs 6 > /dev/null

echo "== Pilot"
uv run python scripts/pilot.py backbones --models model --seeds $N --agent noisy-walkthrough --workers 4 --run-prefix ${P}_pilot_ | tail -3
uv run python scripts/pilot.py paired --seeds 2 --agent noisy-walkthrough --twm oracle --workers 2 --run-id ${P}_pilot_paired | tail -1
test -s runs/${P}_pilot_paired/side_by_side.md

echo "== Angle 1"
uv run python scripts/run_angle1.py --split dev --limit-seeds $N "${SMOKE[@]}" --run-id ${P}_a1 | tail -3
uv run python scripts/analyze_angle1.py --run-id ${P}_a1 --B 200 | tail -5
uv run python scripts/plot_figure1.py --run-id ${P}_a1 --out $FIG/figure1

echo "== Angle 2"
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle2 --split dev --limit-seeds $N \
  --engines sim "${SMOKE[@]}" --run-id ${P}_a2_search | tail -1
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 configs/designs/angle2 --split dev \
  --limit-seeds $N --engines real,sim "${SMOKE[@]}" --run-id ${P}_a2_fresh | tail -1
uv run python scripts/analyze_angle2.py --search-runs ${P}_a1 ${P}_a2_search --fresh-run ${P}_a2_fresh \
  --draws 200 --B 20 --out-fig $FIG/figure2 | tail -6

echo "== Angle 3 (random proposals stand in for the meta-agent)"
for arm in real sim random; do
  uv run python scripts/run_angle3.py --arm $arm --search-seed 1 --split dev --limit-seeds 3 --generations 2 \
    --meta random --reuse-initial-from ${P}_a1 "${SMOKE[@]}" --run-id ${P}_a3_${arm} | tail -1
done
uv run python scripts/plot_figure3.py --runs ${P}_a3_sim ${P}_a3_real ${P}_a3_random --out $FIG/figure3 | tail -2

echo "== Held-out test"
uv run python scripts/run_eval.py --angle heldout --designs configs/designs/angle1/d01.json \
  runs/${P}_a3_real/final_design.json runs/${P}_a3_sim/final_design.json runs/${P}_a3_random/final_design.json \
  --split dev --limit-seeds $N --engines real "${SMOKE[@]}" --run-id ${P}_heldout | tail -1
uv run python scripts/analyze_heldout.py --run-id ${P}_heldout --B 200 | tail -5

echo "== Angle 4"
uv run python scripts/run_angle4.py replay --runs ${P}_a1 --designs d01 d03 --max-episodes-per-design 2 \
  --twm oracle --workers 4 --out ${P}_a4_replay | tail -2
uv run python scripts/run_angle4.py behaviour --group hand=${P}_a1 --group search=${P}_a3_sim --out $FIG/angle4_behaviour
uv run python scripts/run_angle4.py targeted --run ${P}_a3_sim --real-run ${P}_a3_sim_hidden --twm oracle \
  --workers 4 --out ${P}_a4_targeted | tail -1
echo "== Cost comparison (sim vs real)"
uv run python scripts/cost_summary.py --runs ${P}_a1 ${P}_a3_sim ${P}_a3_sim_hidden --out-dir runs/${P}_cost | tail -1

echo "SMOKE TEST PASSED (outputs in runs/${P}_*; remove with: bash scripts/smoke_test.sh clean)"
