source ~/study.env; cd ~/cse595
uv run python scripts/run_eval.py --angle 1 --designs configs/designs/angle1 --split search --limit-seeds 15 \
  --engines sim --twm-model X1AOX1A/WorldModel-Textworld-Llama3.1-8B --run-id angle1_llama_sim --workers 32 \
  --dtype bf16 --serving-stack "vLLM 0.34.0" --gpu-type A100-SXM4-80GB
echo LLAMA_EXIT=$?
