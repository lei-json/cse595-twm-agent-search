#!/usr/bin/env bash
# LIVE smoke test: every pipeline (TWM validation, Angles 1-4, held-out) at a TINY size with the REAL models.
# Required on any new machine/setup before the pilot and before any full experiment.
# It catches problems the offline smoke test cannot: empty or unparseable agent replies, chat-template errors,
# a simulator that never answers properly, meta-agent/API failures, out-of-memory errors.
# ~70 short games; roughly 30-60 min on one A100 (much longer on a laptop).
#
# Needs the servers/keys from docs/GPU_SETUP.md (AGENT_*, TWM_*, META_* with the OpenRouter key).
#   bash scripts/live_smoke_test.sh          # run, then the checker prints PASS/FAIL and a time projection
#   bash scripts/live_smoke_test.sh clean    # delete runs/zz_livesmoke_*
# Dry run of the script itself without any LLM (what was verified offline):
#   AGENT_SPEC=noisy-walkthrough TWM_SPEC=oracle META=random bash scripts/live_smoke_test.sh
# WORKERS=N (default 4) games run at the same time, so the parallel path is tested against the real servers.
set -euo pipefail
cd "$(dirname "$0")/.."
P=zz_livesmoke
if [[ "${1:-}" == "clean" ]]; then rm -rf runs/${P}_*; echo "removed runs/${P}_*"; exit 0; fi
AGENT_SPEC=${AGENT_SPEC:-llm}
TWM_SPEC=${TWM_SPEC:-twm}
META=${META:-llm}
WORKERS=${WORKERS:-4}
M=(--agent "$AGENT_SPEC" --twm "$TWM_SPEC" --workers "$WORKERS")
FIG=runs/${P}_figures
D=configs/designs
N=2   # games per design

uv run python scripts/generate_games.py --split dev --jobs 8 > /dev/null

if [[ "$TWM_SPEC" == "twm" ]]; then
  echo "== TWM validation (3 Word2World conversations)"
  uv run python scripts/twm_single_step_accuracy.py --limit 3 --out runs/${P}_twm_validation/metrics.json | tail -4
fi

echo "== Angle 1 (2 designs x $N games x both engines)"
uv run python scripts/run_eval.py --angle 1 --designs $D/angle1/d01.json $D/angle1/d03.json --split dev \
  --limit-seeds $N --engines real,sim "${M[@]}" --run-id ${P}_a1 | tail -3
uv run python scripts/analyze_angle1.py --run-id ${P}_a1 --B 50 | tail -4
uv run python scripts/plot_figure1.py --run-id ${P}_a1 --out $FIG/figure1

echo "== Angle 2 (2 extra designs in sim; 4 designs in both engines)"
uv run python scripts/run_eval.py --angle 2 --designs $D/angle2/e01.json $D/angle2/e05.json --split dev \
  --limit-seeds $N --engines sim "${M[@]}" --run-id ${P}_a2_search | tail -1
uv run python scripts/run_eval.py --angle 2 --designs $D/angle1/d01.json $D/angle1/d03.json $D/angle2/e01.json \
  $D/angle2/e05.json --split dev --limit-seeds $N --engines real,sim "${M[@]}" --run-id ${P}_a2_fresh | tail -1
uv run python scripts/analyze_angle2.py --search-runs ${P}_a1 ${P}_a2_search --fresh-run ${P}_a2_fresh \
  --Ns 2 4 --draws 50 --B 10 --out-fig $FIG/figure2 | tail -3

echo "== Angle 3 (3 arms x 1 generation x 2 new designs; real meta-agent unless META=random)"
for arm in real sim random; do
  uv run python scripts/run_angle3.py --arm $arm --search-seed 1 --split dev --limit-seeds $N --generations 1 \
    --per-gen 2 --initial d01 d03 --meta "$META" --reuse-initial-from ${P}_a1 "${M[@]}" --run-id ${P}_a3_${arm} | tail -1
done
uv run python scripts/plot_figure3.py --runs ${P}_a3_sim ${P}_a3_real ${P}_a3_random --out $FIG/figure3 | tail -1

echo "== Held-out (final designs + d01, real engine)"
uv run python scripts/run_eval.py --angle heldout --designs $D/angle1/d01.json runs/${P}_a3_real/final_design.json \
  runs/${P}_a3_sim/final_design.json runs/${P}_a3_random/final_design.json --split dev --limit-seeds $N \
  --engines real "${M[@]}" --run-id ${P}_heldout | tail -1
uv run python scripts/analyze_heldout.py --run-id ${P}_heldout --B 50 | tail -4

echo "== Angle 4 (replay 1 real game through the TWM; behaviour; targeted replay)"
uv run python scripts/run_angle4.py replay --runs ${P}_a1 --designs d01 --max-episodes-per-design 1 \
  --twm "$TWM_SPEC" --workers "$WORKERS" --out ${P}_a4_replay | tail -2
uv run python scripts/run_angle4.py behaviour --group hand=${P}_a1 --group search=${P}_a3_sim --out $FIG/angle4_behaviour | tail -2
uv run python scripts/run_angle4.py targeted --run ${P}_a3_sim --real-run ${P}_a3_sim_hidden --limit 3 \
  --twm "$TWM_SPEC" --workers "$WORKERS" --out ${P}_a4_targeted | tail -1
echo "== Cost comparison (sim vs real)"
uv run python scripts/cost_summary.py --runs ${P}_a1 ${P}_a3_sim ${P}_a3_sim_hidden --out-dir runs/${P}_cost | tail -1

echo "== Checks"
uv run python scripts/check_live_smoke.py --prefix ${P}
