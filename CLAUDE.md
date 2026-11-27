# CLAUDE.md

CSE 595 (NLP) team project: **"Can Text World Models Reliably Guide Automated Agent Design?"**
Source of truth: `docs/` (proposal, "Explained from Scratch", and the Team Execution Plan). Read the
Execution Plan before changing any frozen contract below.

## What the study is
A *measurement* study, not an attempt to build the best agent. Agent designs (typed configs) are scored
in the real TextWorld engine and in a frozen text world model (TWM: Word2World
`X1AOX1A/WorldModel-Textworld-Qwen2.5-7B`). The question is whether TWM scores stay trustworthy when a
search repeatedly selects on them. Three error sources are separated:
1. **Evaluation error.** The TWM predicts transitions or success labels wrongly.
2. **Selection bias (optimizer's curse).** The max of noisy scores is optimistic.
3. **Adaptive distribution shift.** Search drifts toward behaviour the TWM was never validated on.

| Angle | RQ | Owner | What | Shared component owned |
|---|---|---|---|---|
| 1 | RQ1 fixed-pool ranking | **A** | 12 designs × 30 search seeds × {real, sim}; τ_b, regret, disagreement; Figure 1 | real TextWorld wrapper (`env/real_env.py`) |
| 2 | RQ2 best-of-N | B | pool of 24, N∈{2,4,8,12}, A/B/C scores, Figure 2 | stats library (τ_b, regret, paired bootstrap) |
| 3 | RQ3 adaptive search | C | ADAS-style archive search, 5 gen × 4 designs, real/sim/random arms | configurable `Agent(config, llm)` + search loop |
| 4 | RQ4 failure analysis | D | teacher-forced replay, error bins, behaviour distributions | `TWMEnv` (vLLM) + shared logger |

Critical path: real env (A) + TWM env (D) + agent (C) → **pilot** (1 design × 5 dev seeds in both
engines, pick a backbone whose ReAct baseline wins 40–70% of dev games) → experiments.

## Frozen contracts (Step 0). Changing any of these invalidates all collected scores.
- **Env interface** (`env/base.py`): `reset(seed) -> (obs, goal)` and `step(action) -> (obs, won, lost, done)`.
  Also exposes `engine` ("real"/"sim"), `steps_used`, `end_reason` ∈ {won, lost, budget, quit}, `env_time_s`.
- **The agent sees only observation text and the goal.** Never request, log or pass TextWorld's
  `admissible_commands` (the TWM can't produce it, so it would bias sim-vs-real). `env/real_env.py`
  requests only `won, lost, description, objective`.
- **Success = the engine's `won` flag, nothing else.** Quit, budget exhaustion and loss are all failures.
  Quit-like actions (`env/common.py:QUIT_PHRASES`: "quit", "I'm done", "give up", …) end the episode inside
  the wrapper and never reach the engine. Without this, TextWorld would just ask "Are you sure you want to quit?".
  **TWMEnv must reuse `env.common.is_quit_action` / `classify_end` / `QUIT_OBSERVATION`** so both engines
  terminate identically. The wrapper enforces the step budget itself.
- **Design schema** (`agent/designs.py`), one JSON per design, file name = id:
  `{"id", "planning", "react", "reflection", "memory", "validity_check", "strategy"}` (5 bools + strategy ≤ 300 chars).
  The older `agent_config.json` / `adas.py` use different names (`initial_planning`, `react_reasoning`, …) and
  predate this schema. They are not used by the pipeline.
- **Constants** (`configs/constants.json`): step_budget 20, temperature 0 (agent and TWM), history_window 8,
  tw-make settings (world_size 5, nb_objects 10, quest length 3–5 chosen per seed by `Random(seed)`, theme house).
- **Seed splits** (`configs/seeds.json`, frozen; its sha1 goes in every manifest): dev 1000–1019,
  search 2000–2029, fresh 3000–3029, test 4000–4099. `scripts/make_seeds.py` refuses to overwrite.
- **Models**: TWM fixed (above). Agent backbone must **not** be Qwen-family (default candidate Gemma 4 12B,
  alt gpt-oss-20b). One OpenAI-compatible client with configurable `base_url` (Ollama/vLLM/OpenRouter/Groq).

## Observation format (A and D must agree)
`RealEnv` cleans engine text:
- strips the ASCII-art banner, the `-= Room =-score/moves` status bar, bare `>` prompts and padding;
- removes the objective from the initial observation, because it is returned separately as `goal`.

The raw engine text is kept in `RealEnv.last_raw_observation`. The TWM must see the opening text and goal
the way Word2World expects (`scripts/interact_with_world_model/run.py` in the Word2World repo). A format
mismatch is the most likely source of fake "simulator errors".

## Repo layout
```
env/        base.py (Env protocol), common.py (quit/termination rules, paths, seeds, constants),
            real_env.py (RealEnv, Member A), games.py (tw-make wrapper, walkthrough loader)
            -> Member D adds env/twm_env.py (TWMEnv(step_budget=...))
agent/      base.py (Agent protocol + step_info keys), designs.py (schema validation),
            scripted.py (ScriptedAgent / walkthrough oracle: TESTS AND SMOKE RUNS ONLY)
            -> Member C adds the LLM Agent and a factory make_agent(design) -> Agent
runner/     episode.py (run_episode: agent<->env loop + logging), logger.py (RunLogger),
            tables.py (outcomes/design_summary/design_scores CSVs from episodes.jsonl)
scripts/    make_seeds.py, generate_games.py, run_angle1.py, plot_figure1.py
configs/    constants.json, seeds.json, designs/angle1/d01..d12.json
tests/      test_termination.py (4 required cases, fake engine), test_real_env_integration.py, test_configs.py
games/      generated .z8/.json games (gitignored; regenerate, never commit)
runs/<id>/  manifest.json, steps.jsonl, episodes.jsonl (+ derived CSVs). Append-only, never hand-edited.
figures/    plot outputs
search/, stats/  (to be added by C and B)
```

## Commands
Python 3.13 via uv. The venv uses a **uv-managed** CPython: the pyenv 3.13.5 on this Mac lacks `_blake2`, which
breaks networkx/textworld. If `.venv` is ever recreated, use `uv venv --python-preference only-managed --python 3.13`.
TextWorld works on Linux/macOS only (Windows: WSL/Docker).
```bash
uv sync                                                    # install deps
uv run pytest                                              # all tests (~6 s; integration tests need tw-make)
uv run python scripts/generate_games.py --split dev        # or: --split search fresh test --jobs 8 / --seeds 2000
uv run python scripts/run_angle1.py --split dev --engines real --agent scripted-walkthrough --run-id smoke  # pipeline smoke test
uv run python scripts/run_angle1.py --agent agent.<module>:make_agent --twm-env env.twm_env:TWMEnv \
    --agent-model gemma4:12b --dtype bf16 --serving-stack "vLLM 0.x" --gpu-type A40 --run-id angle1_search
uv run python scripts/plot_figure1.py --run-id angle1_search   # -> figures/figure1.png/.pdf
```
`run_angle1.py` is resumable: it skips (design, seed, engine) triples already in `episodes.jsonl`, and it refuses to
resume if frozen manifest fields (models, constants, seeds hash, designs hash) changed. Plug-in agents get
`factory(design)` only; they are never given the seed or game file.

## Logging format ("What to track")
- **manifest.json**: run_id, angle, arm, search_seed, git_commit, agent/twm/meta model, dtype, serving stack,
  temperature, step_budget, history_window, seeds_file_hash, start/end time, GPU type, platform.
- **steps.jsonl** (one per step): run_id, attempt_id, design_id, seed, engine, step, observation,
  agent_raw_output, action, next_observation, won, lost, done, module_calls {plan, reflect, memory, validity},
  agent tokens in/out, TWM tokens in/out, latencies, parse_failed, action_rewritten, rejected, repeated.
- **episodes.jsonl** (one per game): won (the only success signal), lost, steps_used, end_reason, agent/TWM
  calls and tokens, wall_clock_s, env_time_s, agent_time_s, n_rejected_actions, n_repeated_actions (same as the
  immediately previous action), n_parse_failures, n_action_rewrites.
- An interrupted game leaves steps without a matching episode `attempt_id`. Drop those orphans in analysis.
- Agents report per-step cost via the `step_info` dict (`agent/base.py:STEP_INFO_DEFAULTS`). TWMEnv reports
  TWM cost via an optional `last_step_stats` dict (`twm_calls`, `twm_tokens_in`, `twm_tokens_out`).
- Per-design tables (`design_id, split, engine, n_games, success_rate`) are always derived (`runner/tables.py`),
  never hand-entered. `outcomes.csv` is the per-game table handed to B for τ_b, regret and paired disagreement.

## Angle-1 designs (`configs/designs/angle1/`)
d01 ReAct baseline · d02 bare (all off) · d03 everything on + strategy · d04 ReAct+planning ·
d05 ReAct+reflection · d06 ReAct+memory · d07 ReAct+validity · d08 ReAct+strategy ·
d09 ReAct+memory+reflection · d10 everything on, no strategy · d11 planning only (no ReAct) ·
d12 ReAct+planning+memory+validity + alternative strategy.

## Conventions
- Never use the walkthrough or any engine-privileged info inside a real agent. `walkthrough_agent` is an oracle.
- Don't edit files in `runs/`, and don't change `configs/seeds.json` or `configs/constants.json` without team agreement.
- `adas.py`, `optimizer_llm.py`, `agent_config.json` and `main.py` are from an earlier attempt and are not wired into this pipeline.
