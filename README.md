# Can Text World Models Reliably Guide Automated Agent Design?

CSE 595 (NLP) team project. We score typed LLM-agent designs in the real TextWorld engine and in a frozen
text world model (Word2World's `WorldModel-Textworld-Qwen2.5-7B`). The question is when the simulator's scores
stay trustworthy as a search keeps selecting on them. There are four angles: fixed-pool ranking, best-of-N
selection bias, adaptive search, and failure analysis. Project docs are in `docs/`. Code conventions, frozen
contracts and every command are in [CLAUDE.md](CLAUDE.md).

## Quick start
```bash
uv sync                                                   # Python 3.13 (uv-managed), TextWorld, openai, scipy...
uv run pytest                                             # ~100 tests, ~10 s
uv run python scripts/generate_games.py --split all       # TextWorld games from configs/seeds.json (gitignored)
bash scripts/smoke_test.sh                                # every pipeline end to end, offline, no LLMs
```

## Running for real (GPU)
Full step-by-step runbook: [docs/GPU_SETUP.md](docs/GPU_SETUP.md). The study's agreed size (seeds, games per
experiment, `--workers` per run; plan v2, under 3 h on one A100) is in
[docs/EXPERIMENT_CONFIG.md](docs/EXPERIMENT_CONFIG.md). In short:
1. Serve the simulator: `vllm serve X1AOX1A/WorldModel-Textworld-Qwen2.5-7B --port 8000`, then validate it with
   `scripts/twm_single_step_accuracy.py`.
2. Serve the agent backbone (vLLM or Ollama; not a Qwen model) and set `AGENT_MODEL` / `AGENT_BASE_URL`.
3. **Run the live smoke test first** (`bash scripts/live_smoke_test.sh`): a tiny run of every angle with the
   real LLMs. It must pass before anything else. Then run the pilot: `scripts/pilot.py backbones ...`, then
   `scripts/pilot.py paired ...`.
4. Run the angles with the flags from docs/EXPERIMENT_CONFIG.md (commands in docs/GPU_SETUP.md step 7):
   `run_angle1.py`, `run_eval.py` (Angle 2 and held-out), `run_angle3.py`, `run_angle4.py`. The analysis and
   figure scripts read only the logs in `runs/`.
