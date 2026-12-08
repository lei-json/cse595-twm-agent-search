source ~/study.env; cd ~/cse595
M=(--dtype bf16 --serving-stack "vLLM 0.34.0" --gpu-type A100-SXM4-80GB)
S=(--limit-seeds 15)
if [ "$1" = a1 ]; then
  uv run python scripts/run_angle1.py "${M[@]}" "${S[@]}" --workers 32; echo A1_EXIT=$?
else
  uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 --split fresh --engines real,sim \
      --run-id angle2_fresh "${M[@]}" "${S[@]}" --workers 16; echo A2_EXIT=$?
fi
