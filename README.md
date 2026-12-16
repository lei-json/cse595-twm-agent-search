# Can Text World Models Reliably Guide Automated Agent Design?

A measurement study: can a learned text world model (TWM) stand in for the real environment when an automated
search scores and selects LLM-agent designs? We score the same agents, on the same TextWorld games, in the real
engine and in Word2World's released simulator, and compare.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue)
![uv](https://img.shields.io/badge/env-uv-purple)
![tests](https://img.shields.io/badge/tests-109%20passing-brightgreen)
![course](https://img.shields.io/badge/UMich-CSE%20595%20NLP-00274C)

**Short answer: no, not in our setting.** The simulator over-estimates every design's success, and its ranking of
designs is negatively correlated with real performance.

![Success rate per design in the text world model and in the real engine](docs/images/success_per_design.png)

📄 **Report:** [paper/main.pdf](paper/main.pdf) · 🎞️ **Slides:** [deliverables/slides/32-slides.pdf](deliverables/slides/32-slides.pdf)

## Contents
- [Why it matters](#why-it-matters)
- [Key findings](#key-findings)
- [What's in the repo](#whats-in-the-repo)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [Usage](#usage)
- [How it works](#how-it-works)
- [Project structure](#project-structure)
- [Running tests](#running-tests)
- [Known limitations](#known-limitations)
- [Team](#team)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## Why it matters
Automated agent-design search, as in ADAS, AFlow or AgentSquare, runs every candidate design on tasks to score it,
and that gets expensive. A text world model, a language model that predicts an environment's next observation,
could score candidates in simulation instead. Word2World's TextWorld simulator has high next-state accuracy, and
agents reached nearly identical success rates inside it and in the real game. We test whether that is enough
when a search keeps *selecting* on the simulator's scores. Three things could go wrong:
1. **Evaluation error:** the simulator predicts transitions or wins wrongly.
2. **Selection bias:** the maximum of noisy scores is optimistic (the optimizer's curse).
3. **Distribution shift:** the search drifts toward behaviour the simulator was never validated on.

## Key findings
| Angle | Question | Result |
|---|---|---|
| 1. Fixed-pool ranking | Does the simulator rank 12 hand-written designs like the real engine? | No. It over-estimates every design (mean gap **+0.45**), and on 30 games Kendall's τ_b = **−0.55**. Only **11%** of simulated wins are real wins. |
| 2. Best-of-N | Is the gap selection luck or simulator error? | Simulator error dominates. At N = 8, simulator error is **+0.44**, against **+0.20** of selection luck; the winner's real success stays at ~0.14 as N grows. |
| 3. Adaptive search | Does simulator-guided search find a better design? | Its simulated score rises, but on 50 held-out real games its design wins **22%**, against **20%** for the ReAct baseline (not significant). It also costs more agent calls. |
| 4. Failure analysis | Why is the simulator optimistic? | It never represents the hidden key and the locked door, and it accepts wrong final actions (e.g. "put food on bbq") as wins. |

A second Word2World checkpoint (Llama-3.1-8B) had *higher* next-state accuracy in our tests (71.8% vs 62.3%) but
gave even less reliable success estimates. **Next-state accuracy alone doesn't show that a TWM can rank agent
designs.**

![Share of paired games reaching each subgoal in each engine](docs/images/subgoals.png)

## What's in the repo
- **Two interchangeable environments** behind one interface: the real TextWorld engine and the Word2World TWM,
  served with vLLM and called with Word2World's exact protocol. The agent sees identical text in both.
- **A configurable LLM agent** with five switchable modules (planning, ReAct, reflection, memory, validity check)
  and a free-text strategy, defined by a small JSON design schema.
- **An archive search** with three arms (meta-agent + real engine, meta-agent + simulator, random) and a hidden
  real-engine scorer for the simulator arm.
- **Statistics:** Kendall τ_b, selection regret, paired disagreement, best-of-N decomposition, and paired
  bootstraps that resample games.
- **Replay and behaviour analysis:** teacher-forced and targeted replay of real games through the simulator, plus
  error bins and subgoal tracking.
- **All raw logs** (`runs/`): every step and episode, so every number in the report rebuilds offline on a laptop.

## Tech stack
- **Python 3.13**, managed with [uv](https://docs.astral.sh/uv/)
- **[TextWorld 1.7](https://github.com/microsoft/TextWorld)**: game generation (`tw-make tw-simple`) and the real engine
- **[vLLM](https://github.com/vllm-project/vllm)**: serves the simulator and the agent backbone on one GPU
- **Models:**
  - simulator: [`X1AOX1A/WorldModel-Textworld-Qwen2.5-7B`](https://huggingface.co/X1AOX1A/WorldModel-Textworld-Qwen2.5-7B), with Llama-3.1-8B as a robustness check
  - agent: Gemma 4 12B
  - meta-agent: `openai/gpt-oss-120b` via OpenRouter
- **Libraries:** `openai` (one OpenAI-compatible client for every model), NumPy, pandas, SciPy, Matplotlib, pytest
- **Hardware used:** one A100-SXM4-80GB on vast.ai

## Getting started
### Prerequisites
- macOS or Linux (Windows through WSL)
- [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python 3.13 for you.
- Only for new experiments: an NVIDIA GPU with ~80 GB of memory, a Hugging Face token and an OpenRouter API key.
  You don't need these to reproduce the analyses from the committed logs.

### Installation
```bash
git clone https://github.com/lei-json/cse595-twm-agent-search.git
cd cse595-twm-agent-search
uv sync                                                   # creates .venv with Python 3.13 and all dependencies
uv run python scripts/generate_games.py --split all       # the 180 TextWorld games, rebuilt from configs/seeds.json
```
If imports fail with a `blake2b` error, rebuild the environment with a uv-managed Python:
`uv venv --clear --python-preference only-managed --python 3.13 && uv sync`.

### Environment variables (only for live runs)
```bash
cp .env.example .env      # then fill in your own keys; .env is gitignored
source .env
```
`.env.example` lists `HF_TOKEN`, the model servers (`TWM_BASE_URL`, `AGENT_BASE_URL`, `AGENT_MODEL`) and the
meta-agent (`META_BASE_URL`, `META_API_KEY`, `META_MODEL`). Never commit real keys.

## Usage
**Reproduce the results offline** (no GPU, no API keys). Each analysis reads only the logs in `runs/`:
```bash
uv run python scripts/analyze_angle1.py --run-id angle1_search
```
```
         kendall_tau_b: -0.409  95% CI [-0.616, +0.175]
      selection_regret: +0.133  95% CI [+0.000, +0.367]
   paired_disagreement: +0.594  95% CI [+0.478, +0.711]
   mean_sim_minus_real: +0.450  95% CI [+0.250, +0.644]
```
These are the 15 search games; the τ_b of −0.55 in the report pools them with the 15 fresh games.
```bash
uv run python scripts/analyze_heldout.py --run-id heldout
```
```
  design_id  n  success_rate  diff_vs_baseline     lo     hi
        d01 50        +0.200               NaN    NaN    NaN
sim-s1-g1-4 50        +0.220            +0.020 -0.040 +0.100
```
Other analyses and figures:
```bash
uv run python scripts/analyze_angle2.py --search-runs angle1_search --fresh-run angle2_fresh --Ns 2 4 8
uv run python scripts/plot_figure1.py --run-id angle1_search
uv run python scripts/plot_figure3.py --runs angle3_sim_s1 angle3_real_s1
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1
uv run python scripts/cost_summary.py
uv run python paper/analysis/report_extras.py        # the report's extra numbers -> paper/analysis/report_extras.json
```

**Run every pipeline end to end without LLMs.** Oracle agents and an oracle simulator stand in for the models,
so this checks the plumbing, not the results:
```bash
bash scripts/smoke_test.sh && bash scripts/smoke_test.sh clean
```

**Run the study on a GPU.** Follow [docs/GPU_SETUP.md](docs/GPU_SETUP.md). The order is:
1. Serve the simulator, then validate it with `scripts/twm_single_step_accuracy.py`.
2. Serve the agent model.
3. Run the live smoke test (`bash scripts/live_smoke_test.sh`).
4. Run the pilot.
5. Run the four angles.

Every runner takes `--workers N` and resumes where it stopped. The size of each experiment is fixed in
[docs/EXPERIMENT_CONFIG.md](docs/EXPERIMENT_CONFIG.md). For example, Angle 1:
```bash
uv run python scripts/run_angle1.py --limit-seeds 15 --workers 32
```

## How it works
![Method overview: the same agent designs and games, played in the real engine and in the text world model](docs/images/method_overview.png)

1. An **agent design** is a JSON file (`configs/designs/`): five module switches and a strategy text. `agent/llm_agent.py`
   turns it into a prompt-driven agent on the Gemma backbone.
2. Every design plays the same seeded games in **both engines** (`env/real_env.py`, `env/twm_env.py`). Both
   implement `reset(seed) -> (obs, goal)` and `step(action) -> (obs, won, lost, done)`, with a 20-step budget and
   temperature 0. Success is the engine's `won` flag only.
3. `runner/` logs every step and episode to `runs/<run_id>/` (`manifest.json`, `steps.jsonl`, `episodes.jsonl`).
4. `search/` proposes new designs with the meta-agent, scored by the arm's engine.
5. `stats/` and `analysis/` turn the logs into the metrics, figures and error analyses.

Fixed before any result was collected: the seed splits (`configs/seeds.json`: dev 1000–1019, search 2000–2029,
fresh 3000–3029, test 4000–4099), the constants (`configs/constants.json`) and the design schema. Why the study
uses `tw-simple` games with a brief goal is recorded in [docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md).

## Project structure
```
agent/         LLM agent, design schema, scripted test agents
env/           real TextWorld engine, text-world-model wrapper, game generation, termination rules
llm/           OpenAI-compatible client, fakes and an oracle simulator for tests
runner/        agent-environment loop, parallel batches (--workers), logging, derived tables
search/        design space, meta-agent, archive search with a hidden real scorer
stats/         metrics (tau_b, regret, disagreement, bootstrap) and best-of-N selection
analysis/      replay, error bins, behaviour analysis
scripts/       runners, analyses, plots, smoke tests, game generation
configs/       frozen constants and seeds, strategies, the 24 hand-written designs
tests/         pytest suite
runs/          raw logs of every run (the results)
figures/       figures produced by the plot scripts
paper/         final report (LaTeX + PDF) and its analysis scripts
deliverables/  slides and their analysis scripts
docs/          proposal, experiment configuration, GPU runbook, simulator diagnostics
gpu_session/   console logs and phase scripts from the GPU run
```

## Running tests
```bash
uv run pytest            # 109 tests, about 35-60 s
```
Tests that need TextWorld's `tw-make` skip if it isn't installed. The worked examples from the proposal (a τ_b of
about 0.55, a regret of 0.20, +13 points of best-of-N inflation) are unit tests in `tests/test_stats.py`.

## Known limitations
- **Small samples:** 15 games per design per game set, and 1 search seed with 3 generations for Angle 3. Per-design
  success rates have standard errors of about 9 points.
- **One game family:** the released simulators only work on TextWorld's `tw-simple` game. On general `tw-make
  custom` games, the Qwen simulator reported no wins ([docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md)).
- **Brief goal:** we use a brief goal, so agents have to explore. Word2World's training data used a detailed,
  step-by-step goal, so this is a small shift from the simulator's training prompts.
- **Non-determinism under load:** vLLM's temperature-0 decoding isn't batch-invariant, so a rare token can differ
  with server load. This affects both engines alike.

## Team
CSE 595 (Natural Language Processing), University of Michigan, Ann Arbor. Group 32.

| Member | Angle | Built |
|---|---|---|
| Sri Satya Vinay Venneti | 1 | real TextWorld wrapper, game generation and seed splits, Angle-1 runs and Figure 1; ran every experiment on the GPU |
| Aiden Dsouza | 2 | statistics pipeline (τ_b, regret, paired bootstrap, best-of-N decomposition) and the held-out comparison |
| Jason Lei | 3 | configurable LLM agent, backbone pilot, archive search with its three arms and the meta-agent |
| Sanah Shrivastav | 4 | text-world-model adapter in Word2World's protocol, trajectory logging, replay and behaviour analysis |

## Acknowledgments
- [Word2World](https://github.com/X1AOX1A/Word2World) (Li et al., 2026) for the released TextWorld simulators,
  their test data and their client protocol, which `env/twm_env.py` follows exactly.
- [TextWorld](https://github.com/microsoft/TextWorld) (Microsoft Research) for the game engine.

## License
No license has been chosen yet, so all rights are reserved by the authors. Open an issue if you would like to
reuse the code.
