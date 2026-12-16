#!/bin/bash
# Waits for Angle 2 and all three Angle-3 arms, then runs phase C and every remaining analysis.
source ~/study.env
cd ~/cse595
M=(--dtype bf16 --serving-stack "vLLM 0.34.0" --gpu-type A100-SXM4-80GB)
wait_for() { until [ -f "$1" ] && grep -q "$2" "$1"; do sleep 15; done; }
wait_for ~/angle2.log "A2_EXIT="
echo "$(date +%T) Angle 2 finished: $(grep A2_EXIT ~/angle2.log)"
uv run python scripts/analyze_angle2.py --search-runs angle1_search --fresh-run angle2_fresh --Ns 2 4 8 \
  2>&1 | tee ~/analyze_angle2.log | tail -8
for arm in real sim random; do wait_for ~/angle3_$arm.log "A3_${arm}_EXIT="; done
echo "$(date +%T) Angle 3 finished: $(grep -h A3_ ~/angle3_*.log | tr '\n' ' ')"
for arm in real sim random; do
  if ! grep -q "A3_${arm}_EXIT=0" ~/angle3_$arm.log; then echo "Angle 3 $arm arm failed; phase C not started"; exit 1; fi
done
uv run python scripts/plot_figure3.py --runs angle3_sim_s1 angle3_real_s1 angle3_random_s1 2>&1 | tee ~/figure3.log | tail -8
echo "$(date +%T) starting phase C"
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1 \
  2>&1 | tee ~/angle4_behaviour.log | tail -3 &
uv run python scripts/run_angle4.py targeted --run angle3_sim_s1 --real-run angle3_sim_s1_hidden --workers 8 \
  2>&1 | tee ~/angle4_targeted.log | tail -3 &
uv run python scripts/run_eval.py --angle heldout --split test --limit-seeds 50 --engines real --run-id heldout \
  "${M[@]}" --workers 48 --designs configs/designs/angle1/d01.json runs/angle3_real_s1/final_design.json \
  runs/angle3_sim_s1/final_design.json runs/angle3_random_s1/final_design.json 2>&1 | tee ~/heldout.log | tail -3
echo "HELDOUT_EXIT=${PIPESTATUS[0]}"
wait
uv run python scripts/analyze_heldout.py --run-id heldout --baseline d01 2>&1 | tee ~/analyze_heldout.log | tail -8
uv run python scripts/cost_summary.py 2>&1 | tee ~/cost_summary.log
tar czf ~/results_$(date +%Y%m%d_%H%M).tgz runs figures
echo "$(date +%T) PHASE_C_DONE"
