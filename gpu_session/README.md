# GPU session record (vast.ai A100-SXM4-80GB, 2026-11-29)

These are the console logs and helper scripts from the GPU run, copied off the instance before it was destroyed.
The results themselves are in `runs/` and `figures/`. The story, commands and numbers are in
`docs/PROJECT_LOG.md`, "Session 4". Nothing here is read by the analysis code.

- `logs/`: console output of every step, in the order things ran.
  - `setup.log`: tests, game generation and the offline smoke test, with the original `custom` games.
  - `twm_val.log`: simulator single-step accuracy.
  - `live_smoke.log`: the live smoke test on `custom` games, where the simulator reported 0/24 wins.
  - `pilot_backbones.log` and `qwen_sim.log`: the 0/20 simulated wins on `custom` games.
  - `dl_llama.log`: the Llama checkpoint download.
  - `tws_check.log` and `tws_brief.log`: `tw-simple` with the detailed goal (20/20 in both engines) and the brief
    goal (real 7/20, sim 13/20).
  - `setup2.log`, `live_smoke2.log`, `pilot2.log`: the same checks on `tw-simple`.
  - `angle1.log`, `angle2.log`, `angle3_{real,sim,random}.log`, `heldout.log`, `angle4_*.log`: the experiments.
  - `phaseB.log`, `phaseC.log`: the automated phase launchers.
  - `analyze_*.log`, `figure3.log`, `cost_summary.log`: the analyses.
  - `llama_a1.log`, `llama_combine.log`: the Llama robustness check.
  - `concurrency.log`: each vLLM server's running requests, sampled every second. It's the evidence that
    `--workers` ran games in parallel.
  - `*server*.log.gz`: the vLLM server logs, with KV-cache sizes and throughput.
- `scripts/`: the shell scripts that ran the phases (`phaseA.sh`, `phaseB.sh`, `run_arm.sh`, `phaseC.sh`) and
  the Llama check (`llama_a1.sh`, `llama_combine.sh`). They expect `~/study.env`, which isn't copied because it
  holds API keys.
- `diagnostics/`: the quick scripts behind the simulator investigation. Their numbers are recorded only in
  PROJECT_LOG.
  - `mism.py`: exact-match mismatches on Word2World's test data.
  - `wintest.py` and `wincases.py`: how often wins are called on Word2World's test data (Qwen 32/171).
  - `simwin.py` and `tf.py`: wins in our original `custom` games, teacher-forced.
  - `twmtest.py`: Llama on Word2World's test data and our games (EM 0.718, 171/171 wins called, 0/38 on
    `custom`).
  - `simple_test.py`: `tw-simple` walkthroughs, teacher-forced and free-run, for either checkpoint.
  - Run them with `PYTHONPATH=. uv run python <script> [model]` from the repo root, with a simulator served
    on port 8000.
