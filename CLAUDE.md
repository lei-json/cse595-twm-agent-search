# CLAUDE.md

CSE 595 (NLP) team project: **"Can Text World Models Reliably Guide Automated Agent Design?"**
Source of truth: the PDFs in `docs/` (see References). Read the Execution Plan before changing any frozen
contract below. Project history and status details: [docs/PROJECT_LOG.md](docs/PROJECT_LOG.md).

## References (what each source defines, and where it lives in the code)
| Source | Defines | Implemented in |
|---|---|---|
| `docs/CSE 595 project proposal.pdf` | research question, the 4 angles/RQs, metrics (τ_b, regret R, disagreement), data/models, milestones | whole repo; metrics in `stats/metrics.py` |
| `docs/CSE 595 Project Proposal — Explained from Scratch.pdf` | the math with worked examples: τ_b example (≈0.55), regret example (0.20), best-of-N inflation (+13 points at N=8, 30 games) | `stats/`; the examples are unit tests in `tests/test_stats.py` |
| `docs/CSE 595 — Team Execution Plan, Models and Platforms.pdf` | **Step 0** frozen decisions; per-member task lists; "What to track" log format; model choices; platforms; risks | Step 0 → `env/base.py`, `configs/`, `agent/designs.py`, `llm/client.py`. Member A → `env/real_env.py`, `env/games.py`, `scripts/generate_games.py`, `run_angle1.py`, `plot_figure1.py`. Member B → `stats/`, `analyze_angle1/2.py`, `analyze_heldout.py`. Member C → `agent/llm_agent.py`, `pilot.py`, `search/`, `run_angle3.py`, `plot_figure3.py`. Member D → `env/twm_env.py`, `runner/logger.py`, `analysis/`, `run_angle4.py`, `twm_single_step_accuracy.py`. Log format → `runner/logger.py`, `runner/episode.py` |
| `docs/claude-plan-member-a.md` | the approved implementation plan for Member A's part (first session) | `env/`, `runner/`, `scripts/run_angle1.py` |
| **`docs/EXPERIMENT_CONFIG.md`** | **the numbers we actually run** (plan v2; archived v0/v1 are NOT to be followed): seeds, designs, games per experiment, `--workers` per run, schedule, fallbacks | the `--limit-seeds` / `--workers` / `--reuse-initial-from` flags in `docs/GPU_SETUP.md` step 7 |
| `docs/GPU_SETUP.md` | runbook: rented GPU → all results | — |
| `docs/PROJECT_LOG.md` | what was built, decisions, findings, bugs fixed, verification, how to reproduce it | — |
| [Word2World repo](https://github.com/X1AOX1A/Word2World): `scripts/interact_with_world_model/run.py`, `scripts/single_step_accuracy/run.py` | TWM client protocol (`[SUCCESS]` marker, history, decoding) and the single-step accuracy metric | `env/twm_env.py`, `scripts/twm_single_step_accuracy.py` |
| [HF dataset X1AOX1A/LLMasWorldModels](https://huggingface.co/datasets/X1AOX1A/LLMasWorldModels): `init_contexts/textworld/wm_instruct_test.json`, `llama_factory/textworld_test_173.json` | the exact TWM system message (raw opening text + `AVAILABLE ACTIONS:`) and turn format; the validation split | `env/twm_env.py`, `scripts/twm_single_step_accuracy.py` |
| [HF model X1AOX1A/WorldModel-Textworld-Qwen2.5-7B](https://huggingface.co/X1AOX1A/WorldModel-Textworld-Qwen2.5-7B) | the frozen simulator | served with vLLM |
| TextWorld 1.7.0 (PyPI) | games (`tw-make tw-simple`, the simulator's training family) and the `textworld.gym` API | `env/games.py`, `env/real_env.py` |

## What the study is
A *measurement* study, not an attempt to build the best agent. Typed agent designs are scored in the real
TextWorld engine and in a frozen text world model (TWM: Word2World `X1AOX1A/WorldModel-Textworld-Qwen2.5-7B`).
The question is whether TWM scores stay trustworthy when a search keeps selecting on them. Three error sources:
1. **Evaluation error.** The TWM predicts transitions or success labels wrongly.
2. **Selection bias (optimizer's curse).** The max of noisy scores is optimistic.
3. **Adaptive distribution shift.** Search drifts toward behaviour the TWM was never validated on.

| Angle | RQ | Owner | Code | Shared component |
|---|---|---|---|---|
| 1 fixed-pool ranking | RQ1 | A | `run_angle1.py`, `analyze_angle1.py`, `plot_figure1.py` | `env/real_env.py`, games, seeds |
| 2 best-of-N | RQ2 | B | `run_eval.py` ×2, `analyze_angle2.py` (Figure 2) | `stats/` + held-out tests |
| 3 adaptive search | RQ3 | C | `run_angle3.py`, `plot_figure3.py` | `agent/llm_agent.py`, `search/`, `pilot.py` |
| 4 failures & shift | RQ4 | D | `run_angle4.py` (replay / behaviour / targeted) | `env/twm_env.py`, `runner/logger.py`, `twm_single_step_accuracy.py` |

Gates, in order:
1. **Live smoke test** (`bash scripts/live_smoke_test.sh`): every angle at a tiny size with the REAL models. It
   must print `LIVE SMOKE TEST PASSED` on every new machine or setup, and again after any change to models,
   servers or prompts, before the pilot or any full run.
2. **Pilot** (`scripts/pilot.py`): pick the backbone whose ReAct baseline wins 40–70% of dev games, then read
   5 paired games side by side.

## Status (as of 2026-11-29)
- **Implemented:** all code for Step 0, Members A–D, Angles 1–4, the pilot and the held-out tests, and
  `--workers N` parallel games on every runner (see "Parallel games" below). The legacy first-commit files
  (`adas.py`, `optimizer_llm.py`, `agent_config.json`, `main.py`) were deleted, and their meta-prompt ideas
  were moved into `search/meta.py`.
- **Verified:**
  - 107 tests pass (`uv run pytest`).
  - The offline smoke test of every pipeline (pilot, Angles 1–4, held-out, all figures) passes (`bash scripts/smoke_test.sh`).
  - TWMEnv driven by the oracle reproduces RealEnv outcomes exactly.
  - Live LLM agent run in the real engine: 5 dev games, Qwen 3.5 9B via Ollama. Dev-only, since Qwen is not an
    allowed backbone.
- **Not done yet (needs a GPU):**
  - the simulator has never been served or validated;
  - the **live smoke test with real LLMs** (only dry-run with oracles so far);
  - the pilot and the backbone choice;
  - every real experiment; **there are no real results.**
  Follow `docs/GPU_SETUP.md`.
- **Cost comparison:** `scripts/cost_summary.py` (sim vs real calls/tokens/wall-clock per game and agent
  module calls, from the logs; copied episodes skipped) -> `runs/cost_summary.csv`, `runs/cost_by_engine.csv`.
- **Untested against the real external models:** vLLM-served TWM, Gemma under vLLM (its chat template's
  system-role handling; stable vLLM 0.34.0 serves it), the OpenRouter meta-agent. Expect small fixes on
  the first GPU run.
- **Study size: plan v2 (decided 2026-11-29)**, ~1,410 games, under 3 h (~2.6–2.8 h) on one A100 80 GB. Every
  number (seeds, games per experiment, `--workers` per run) is in **[docs/EXPERIMENT_CONFIG.md](docs/EXPERIMENT_CONFIG.md)**;
  check it before any run and keep it in sync. Only its current section is in force: the archived v0/v1 plans
  at its bottom are **not to be followed**. In short: 15 games per design (`--limit-seeds 15`); Angle 2 pool
  d01–d12 (no extras); Angle 3 = search seed 1, real + sim arms, 3 generations; held-out = d01 + 2 finals × 50
  test games (`--limit-seeds 50`). `configs/seeds.json` is unchanged. All deviations are listed there, to report.
- **Open team decisions:**
  - the random arm's scorer (default: real);
  - whether to revise the Angle-2 extra designs after Angle 1;
  - the goal setting (brief / detailed), if the pilot hits the ceiling or the floor;
  - whether to commit `runs/` (it can get large).
- **Optional, not implemented:** ALFWorld extension; Llama-3.1-8B TWM robustness check (only a
  `--twm-model` change).

## Frozen contracts (Step 0). Changing any of these invalidates all collected scores.
- **Env interface** (`env/base.py`): `reset(seed) -> (obs, goal)` and `step(action) -> (obs, won, lost, done)`.
  Also `engine` ("real"/"sim"), `steps_used`, `end_reason` ∈ {won, lost, budget, quit}, `env_time_s`.
- **The agent sees only observation text and the goal**, identically in both engines (TWMEnv returns the same
  cleaned opening observation and goal as RealEnv). Never give the agent `admissible_commands`.
- **Success = the engine's `won` flag only.** Quit-like actions (`env/common.py:QUIT_PHRASES`) end the episode in
  the wrapper and never reach the engine or TWM. The step budget is enforced by the wrappers. Both engines use
  `env.common.classify_end`.
- **Design schema** (`agent/designs.py`): `{"id", "planning", "react", "reflection", "memory", "validity_check",
  "strategy"}` (5 bools + strategy ≤ 300 chars). One JSON per design, file name = id.
- **Constants** (`configs/constants.json`): step_budget 20, temperature 0 (agent + TWM), history_window 8,
  tw-make settings: **`tw-simple --rewards balanced --goal brief`** (since 2026-11-29; the original `custom` 5-room
  worlds were out of the simulator's training distribution, which then never reported a win: PROJECT_LOG Session 4).
- **Seed splits** (`configs/seeds.json`, frozen, sha1 in every manifest): dev 1000–1019, search 2000–2029,
  fresh 3000–3029, test 4000–4099.
- **Models**: TWM fixed. Agent backbone must **not** be Qwen-family (Gemma 4 12B default, gpt-oss-20b alt).
  Meta-agent: gpt-oss-120b on OpenRouter (`openai/gpt-oss-120b`, paid; the `:free` variant was withdrawn),
  the same one for every arm and seed.

## Word2World TWM protocol (`env/twm_env.py`). Copied from their repo and released data, do not "improve".
- system = raw TextWorld opening text (banner, objective, room, `-= Room =-0/1` status bar) +
  `"\nAVAILABLE ACTIONS: "` + `", ".join(sorted(admissible_commands))`. This comes from the real game at reset,
  exactly like their `init_contexts/textworld/wm_instruct_*.json`. It is **simulator input only**.
- Each step: user = action verbatim. Assistant = raw next observation; the model appends `" [SUCCESS]"` on a win.
  There is no lose marker, so TWMEnv's `lost` is always False. Full history is re-sent each call, the assistant
  turn is stored without the marker, and decoding is temperature 0, top_p 1, max_tokens 512.
- `llm/oracle_twm.py` answers with the real engine in this exact format. TWMEnv+oracle reproduces RealEnv
  outcomes exactly (tested), which validates the protocol without a GPU. **Smoke tests only.**
- Validate the served model with `scripts/twm_single_step_accuracy.py` (Word2World's test split, exact match)
  before trusting any simulated score.

## Agent (`agent/llm_agent.py`, Member C)
`Agent(config, llm)`: stateless prompt per step (system prompt with action grammar + strategy; user prompt with
goal, starting observation, plan, notepad, lessons, last `history_window` steps, current observation).
- Modules: planning (1 call at reset), ReAct (`Thought:`/`Action:`), reflection (1 call when the observation
  signals failure or nothing changed; keeps the last 3 lessons), memory (1 call per step after the first), and
  validity check (regex grammar; 1 rewrite call if invalid).
- Parsing: text after the last `Action:`; falls back to `look` and counts `parse_failed`. Agent max_tokens is 512:
  at 256, long Thoughts were cut off before `Action:` in the live test.
- **Thinking/reasoning backbones** return empty content unless reasoning is turned down. Set
  `AGENT_EXTRA_BODY='{"reasoning_effort":"low"}'` for gpt-oss, or `"none"` for Ollama thinking models.
- "Rejected" (`env/common.py:is_rejected`) checks only a short first line with no `-= Room =-` header. TextWorld's
  room flavour text contains phrases like "you can't see anything other than…", which caused false positives.
- Per-step cost goes in the `step_info` dict (`agent/base.py:STEP_INFO_DEFAULTS`).

## Search (`search/`, Member C)
Archive starts with d01 + d03, d06, d09 (`--initial`), all scored by the arm's scorer. Then `--generations` (default
5; **3 in plan v2**) × 4 new designs on the search seeds (the first 15 in plan v2). With `--reuse-initial-from angle1_search` the
initial designs' episodes are copied from Angle 1 (same games and models; tagged `copied_from`; refused if the
agent/TWM model, constants, seeds file, split or designs differ) instead of replayed, so Angle 1 must finish first.
- **real arm**: meta-agent proposes, real engine scores.
- **sim arm**: meta-agent proposes, TWM scores, and every design is also played in the real engine into
  `runs/<run>_hidden/`, which the search code never reads.
- **random arm**: uniform modules + strategy from `configs/strategies.json`, real engine scores.

Meta-agent output is validated against the schema; invalid or duplicate designs are rejected and re-asked
(≤5 attempts), and everything is logged to `meta_log.jsonl`. Proposals are saved before scoring, so a resumed run is
identical. `final_design.json` = best by the arm's own scores.

## Statistics (`stats/`, Member B)
`metrics.py`: success_rate, kendall_tau_b (scipy, τ_b), selection_regret (expected over argmax ties),
paired_disagreement, `paired_bootstrap` (resamples **seeds**), paired_difference (held-out vs baseline).
`selection.py`: best-of-N with random tie-break; A (sim/search), B (sim/fresh), C (real/fresh); the gaps
A−B (luck) and B−C (simulator error), with CIs.

## Parallel games (`--workers N`, `runner/batch.py`)
Every runner (`run_eval`/`run_angle1`, `run_angle3`, `pilot`, `run_angle4 replay|targeted`) takes `--workers N`
(default 1) and plays N games at once in threads; vLLM batches the requests. The code's outcomes don't depend
on N (tested). vLLM's temperature-0 decoding isn't batch-invariant, so a rare token can differ with server load;
that already holds whenever processes share a server, and it affects both engines alike.
- Each thread gets its own Env per engine; the LLM clients (and the smoke-test OracleTWM) are shared. Every
  TextWorld call holds `env.common.TEXTWORLD_LOCK` (TextWorld's Python layer isn't thread-safe).
- `episodes.jsonl` is written in completion order and steps of different games interleave in `steps.jsonl`;
  group by `attempt_id`. Per-game `wall_clock_s` includes server queueing; throughput is the manifest's
  `session_games_per_hour`. Progress lines end with `games/h` and `ETA`.
- Ctrl-C or an error in any game stops all games after their current step (`EpisodeAborted`); a resume replays
  them, with any `--workers`.
- Angle 3 scores a generation's 4 designs × its seeds as one batch; the sim arm's hidden real games run alongside
  (so it has up to 2N games in flight).
- On an 80 GB GPU, aim for ~48 games in flight **in total** across all processes. The agreed value for every
  run is in [docs/EXPERIMENT_CONFIG.md](docs/EXPERIMENT_CONFIG.md) (plan v2): Angle 1 32, Angle 2 16, Angle-3
  real and sim arms 16 each, held-out 48, Angle-4 replays 8, pilot 20 / 10, live smoke test 4.

## Repo layout
```
env/        base.py (Env protocol), common.py (termination rules, paths, seeds), real_env.py (A), twm_env.py (D),
            games.py (tw-make wrapper; walkthrough loader = privileged, tests only)
agent/      base.py (Agent protocol), designs.py (schema), llm_agent.py (C), scripted.py (oracle smoke agents)
llm/        client.py (single OpenAI-compatible client; AGENT_/TWM_/META_ env vars), fake.py, oracle_twm.py
runner/     episode.py (agent<->env loop + per-step logging), batch.py (score designs; --workers threads), logger.py (RunLogger),
            tables.py (derived CSVs), cli.py (shared --agent/--twm flags and manifests)
search/     space.py (schema text, random arm), meta.py (meta-agent), loop.py (archive search + hidden scorer)
stats/      metrics.py, selection.py
analysis/   replay.py (teacher-forced + targeted replay), bins.py (error bins), behaviour.py
docs/       project PDFs (source of truth), EXPERIMENT_CONFIG.md (the numbers we run), GPU_SETUP.md, PROJECT_LOG.md, claude-plan-member-a.md
scripts/    make_seeds, generate_games, pilot, run_eval, run_angle1, run_angle3, run_angle4, analyze_angle1/2,
            analyze_heldout, plot_figure1/3, cost_summary, twm_single_step_accuracy, smoke_test.sh (offline, oracles),
            live_smoke_test.sh + check_live_smoke.py (tiny run with real LLMs; PASS/FAIL + time projection)
configs/    constants.json, seeds.json, strategies.json, designs/angle1/d01–d12, designs/angle2/e01–e12
tests/      pytest suite (109 tests, ~35 s; TextWorld-dependent tests skip without tw-make)
games/ data/ runs/zz_*   gitignored (regenerate / download / smoke outputs)
runs/<id>/  manifest.json, steps.jsonl, episodes.jsonl (+ derived CSVs). Append-only, never hand-edited.
```

## Setup
### Local machine (macOS / Linux; Windows needs WSL)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh          # install uv
git clone <repo> && cd <repo> && git checkout feature/random
uv sync                                                   # uv-managed Python 3.13 + deps (pyproject.toml / uv.lock)
uv run python scripts/generate_games.py --split all --jobs 8   # games/ is gitignored; identical games from configs/seeds.json
uv run pytest                                             # 107 tests, ~25 s
bash scripts/smoke_test.sh && bash scripts/smoke_test.sh clean # every pipeline offline, ~7 min, no LLMs
```
- The `.venv` must use a **uv-managed** CPython. The pyenv 3.13.5 on the original Mac lacks `_blake2`, which
  breaks networkx/TextWorld. If imports fail with a `blake2b` error:
  `uv venv --clear --python-preference only-managed --python 3.13 && uv sync`.
- `configs/seeds.json` is committed and frozen. Don't rerun `make_seeds.py`.
- **Optional local LLM via Ollama**, for debugging only; this Mac (M4, 16 GB) cannot serve the bf16 TWM:
  ```bash
  ollama pull gemma4:12b
  AGENT_EXTRA_BODY='{"reasoning_effort":"none"}' uv run python scripts/run_eval.py --angle pilot \
    --designs configs/designs/angle1/d01.json --split dev --limit-seeds 2 --engines real \
    --agent llm --agent-model gemma4:12b --agent-base-url http://localhost:11434/v1 --run-id zz_live_agent
  ```
  Thinking models return empty replies without `reasoning_effort` turned down.

### GPU (real experiments)
Follow **[docs/GPU_SETUP.md](docs/GPU_SETUP.md)**. It covers choosing the GPU (A100 80 GB recommended), vLLM in its
own environment, serving both models on one card, validating the TWM, the **required live smoke test**, the
pilot, every angle in dependency order, and copying the results off.

## Running the study (summary; details and parallelism in docs/GPU_SETUP.md)
Models come from flags or environment variables: `AGENT_MODEL`/`AGENT_BASE_URL`, `TWM_MODEL`/`TWM_BASE_URL`,
`META_MODEL`/`META_BASE_URL`/`META_API_KEY` (or `OPENROUTER_API_KEY`), plus `*_EXTRA_BODY` JSON
(e.g. `AGENT_EXTRA_BODY='{"reasoning_effort":"low"}'` for gpt-oss).
```bash
uv run python scripts/twm_single_step_accuracy.py                       # validate the TWM first
bash scripts/live_smoke_test.sh                                         # REQUIRED: tiny run of all angles, real LLMs
uv run python scripts/pilot.py backbones --models <candidate> --workers 20   # once per served candidate
uv run python scripts/pilot.py paired --agent-model <chosen> --workers 10
# every command below also takes --workers N; the agreed values are in docs/EXPERIMENT_CONFIG.md

# plan v2 (docs/EXPERIMENT_CONFIG.md); the full commands with --workers and the phase order: docs/GPU_SETUP.md step 7
uv run python scripts/run_angle1.py --limit-seeds 15                    # Angle 1 -> runs/angle1_search
uv run python scripts/analyze_angle1.py --run-id angle1_search && uv run python scripts/plot_figure1.py --run-id angle1_search
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 --split fresh --engines real,sim --run-id angle2_fresh --limit-seeds 15
uv run python scripts/analyze_angle2.py --search-runs angle1_search --fresh-run angle2_fresh --Ns 2 4 8
uv run python scripts/run_angle3.py --arm sim --search-seed 1 --generations 3 --limit-seeds 15 --reuse-initial-from angle1_search   # and --arm real
uv run python scripts/plot_figure3.py --runs angle3_sim_s1 angle3_real_s1
uv run python scripts/run_eval.py --angle heldout --designs configs/designs/angle1/d01.json runs/angle3_real_s1/final_design.json runs/angle3_sim_s1/final_design.json --split test --limit-seeds 50 --engines real --run-id heldout
uv run python scripts/analyze_heldout.py --run-id heldout
uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1
uv run python scripts/run_angle4.py targeted --run angle3_sim_s1 --real-run angle3_sim_s1_hidden
```
All runners are resumable (logged (design, seed, engine) triples are skipped; Angle-3 archives and proposals
are reloaded) and refuse to resume if frozen manifest fields changed.

## Logging format ("What to track")
- **manifest.json**: run_id, angle, arm, search_seed, git_commit, agent/twm/meta model, dtype, serving stack,
  temperature, step_budget, history_window, seeds_file_hash, designs_hash, start/end time, GPU type, platform.
- **steps.jsonl**: run_id, attempt_id, design_id, seed, engine, step, observation, agent_raw_output, action,
  next_observation, won, lost, done, module_calls, module_outputs, agent/TWM tokens, latencies, parse_failed,
  action_rewritten, rejected, repeated.
- **episodes.jsonl**: won (the only success signal), lost, steps_used, end_reason, agent/TWM calls and tokens,
  wall_clock_s, env_time_s, agent_time_s, n_rejected_actions, n_repeated_actions (= previous action repeated),
  n_parse_failures, n_action_rewrites.
- Interrupted games leave steps with no matching episode `attempt_id`; analysis drops them.
- Derived tables come from `runner/tables.py` (`outcomes.csv`, `design_summary.csv`, `design_scores.csv`) and are
  never hand-entered.

## Conventions
- **Live smoke test before real runs.** Whenever someone is about to run on a GPU, or on any new machine or setup,
  first have them run `bash scripts/live_smoke_test.sh` and get `LIVE SMOKE TEST PASSED`. Claude sessions should
  proactively suggest this before the pilot or any experiment. The offline `smoke_test.sh` uses oracles and can't
  catch empty or unparseable replies, chat-template errors, a broken simulator, or meta-agent/API failures.
- Never use the walkthrough, `admissible_commands` or any engine-privileged info inside an agent.
  `scripted-walkthrough`, `noisy-walkthrough` and `--twm oracle` are smoke-test oracles; their numbers mean nothing.
- Don't edit `runs/`, `configs/seeds.json` or `configs/constants.json` without team agreement.
- Only Ollama is local; this Mac (M4, 16 GB) can't serve the 7B TWM in bf16. Real experiments run on a GPU with vLLM.
