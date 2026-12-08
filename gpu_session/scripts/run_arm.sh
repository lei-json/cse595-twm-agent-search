#!/bin/bash
# One Angle-3 arm: bash run_arm.sh <real|sim|random> <workers>
arm=$1
w=$2
source ~/study.env
cd ~/cse595
uv run python scripts/run_angle3.py --arm "$arm" --search-seed 1 --generations 3 --limit-seeds 15 \
  --reuse-initial-from angle1_search --workers "$w" \
  --dtype bf16 --serving-stack "vLLM 0.34.0" --gpu-type A100-SXM4-80GB 2>&1 | tee ~/angle3_"$arm".log
echo "A3_${arm}_EXIT=${PIPESTATUS[0]}" | tee -a ~/angle3_"$arm".log
exec bash
