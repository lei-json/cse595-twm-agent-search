# Plan: CLAUDE.md + Member A (real TextWorld wrapper + Angle 1)

## Context
CSE 595 project "Can Text World Models Reliably Guide Automated Agent Design?" (docs/). The study scores agent designs in the real TextWorld engine and in a frozen Word2World TWM (Qwen2.5-7B), and asks whether the TWM's scores still hold up when a search keeps selecting on them. Member A owns the **real TextWorld wrapper** (the first thing on the critical path, since every angle needs it) and **Angle 1 (RQ1)**: 12 hand-written designs × 30 search seeds × {real, sim}, then an outcome table for B and Figure 1. The repo has only an earlier ADAS attempt (adas.py, optimizer_llm.py, agent_config.json, main.py). The user said to ignore those, and they stay untouched.

Decisions (from the user):
- Design schema = the doc's Step-0 names: `{id, planning, react, reflection, memory, validity_check, strategy}`.
- Scope = A's pieces + small interface protocols + a scripted stub agent + a minimal JSONL logger, so the real-engine pipeline runs end-to-end now. No LLM Agent (C) or TWMEnv (D).

## Files to create

### 1. `CLAUDE.md` (currently empty)
- Project goal and RQ, the three error sources, and the four angles with their owners (A–D).
- Repo layout: `env/ agent/ search/ stats/ configs/ runs/ scripts/ tests/ games/`.
- Frozen Step-0 contracts: env interface `reset(seed)->(obs, goal)` and `step(action)->(obs, won, lost, done)`; the agent sees only obs + goal (**never `admissible_commands`**); success = engine `won` flag only; temperature 0; step budget 20; no Qwen-family agent; design schema; seed splits in `configs/seeds.json` and their hash; `runs/` is append-only JSONL that is never hand-edited.
- Log format (manifest / per-step / per-episode fields from "What to track").
- Commands: `uv sync`, `uv run python scripts/make_seeds.py`, `uv run python scripts/generate_games.py --split search`, `uv run pytest`, `uv run python scripts/run_angle1.py ...`, `uv run python scripts/plot_figure1.py ...`.
- Note that adas.py/optimizer_llm.py/agent_config.json come from an earlier attempt and use a different schema.
- Platform note (TextWorld runs on Linux/macOS only, with an Apple-Silicon caveat; see Risks).

### 2. Shared config (Step 0, needed by A)
- `configs/constants.json`: `step_budget: 20`, `temperature: 0`, `history_window: 8`, tw-make settings `{world_size: 5, nb_objects: 10, quest_length_min: 3, quest_length_max: 5, theme: "house"}`.
- `scripts/make_seeds.py` → `configs/seeds.json`: disjoint splits dev (20), search (30), fresh (30), test (100) as non-overlapping integer ranges (1000+, 2000+, 3000+, 4000+). It refuses to overwrite unless `--force` is passed. `env/common.py:seeds_file_hash()` returns `sha1:…` for manifests.

### 3. Game generation — `scripts/generate_games.py`
- For each seed in the requested split(s), run `tw-make custom --world-size W --nb-objects O --quest-length L --seed S --output games/S.z8 -f --silent`. L = `random.Random(seed).randint(min, max)`, so it is deterministic per seed.
- Write `games/manifest.json` (seed → quest_length, tw-make args, textworld version). Skip games that already exist unless `--force` is passed.
- Add `games/` to `.gitignore`: the script is committed, the files are not.

### 4. `env/` package
- `env/base.py`: `Env` Protocol (`reset`, `step`, plus read-only `steps_used`, `end_reason`, `env_time_s`). `END_REASONS = ("won","lost","budget","quit")`.
- `env/common.py`: `is_quit_action(action)`, which normalises case and punctuation and matches a small explicit set (`quit`, `q`, `exit`, `give up`, `i'm done`, `i am done`, `done`, `stop`). `classify_end(won, lost, quit, steps, budget) -> (done, end_reason)` is a pure function. D's TWMEnv reuses both, so the two engines terminate identically.
- `env/real_env.py`: `RealEnv(games_dir, step_budget)`:
  - `reset(seed)`: registers `games/{seed}.z8` with `textworld.gym.register_game(path, request_infos=EnvInfos(won=True, lost=True, description=True, objective=True), max_episode_steps=step_budget)`, caching the env id per seed. Returns the initial obs with the TextWorld ASCII banner stripped, and `goal = infos["objective"]`.
  - `step(action)`: a quit-like action ends the episode without reaching the engine (`won=False`, reason `quit`). Otherwise it calls the engine, reads `won`/`lost` from infos, and enforces the budget itself rather than relying only on TextWorld's `done`. Calls after `done` raise.
  - It never requests or exposes `admissible_commands`, and it times engine calls into `env_time_s`.
  - Exact gym API names are checked against the installed textworld (1.7.0) before coding.
  - A constructor hook (`_inner_factory`) lets tests inject a fake engine.

### 5. Interfaces + stub — `agent/`
- `agent/base.py`: an `Agent` Protocol with `reset(obs, goal)` and `act(obs) -> (action, step_info: dict)`. `step_info` carries `agent_raw_output`, `module_calls`, `tokens_in/out`, `parse_failed`, and `action_rewritten`. C's `Agent(config, llm)` implements this.
- `agent/scripted.py`: `ScriptedAgent(actions)` replays a fixed list and is used for tests and the pipeline smoke run. A `walkthrough_agent(game_path)` helper builds one from the game's walkthrough via the textworld Game JSON. It is test/smoke-only, and the file says so.
- `agent/designs.py`: `load_design(path)` / `validate_design(dict)`. These check the exact key set and types and require a non-empty unique `id` and `strategy` ≤ 300 chars.

### 6. The 12 Angle-1 designs — `configs/designs/angle1/d01.json … d12.json`
d01 ReAct baseline · d02 bare (all off) · d03 everything on + strategy · d04 ReAct+planning · d05 ReAct+reflection · d06 ReAct+memory · d07 ReAct+validity · d08 ReAct+strategy · d09 ReAct+memory+reflection · d10 everything on, no strategy · d11 planning only (no ReAct) · d12 ReAct+planning+memory+validity. Strategy text examples: "Open containers before leaving a room." / "Examine the room and read the goal before acting."

### 7. Episode loop + logging — `runner/`
- `runner/logger.py`: `RunLogger(run_dir)` writes `manifest.json` (run_id, angle, git_commit, agent/twm model, temperature, step_budget, history_window, seeds_file_hash, start/end time, platform), and appends to `steps.jsonl` and `episodes.jsonl`. It is a minimal implementation of the doc's format, and D can replace it as long as the format is kept.
- `runner/episode.py`: `run_episode(env, agent, design_id, seed, engine, logger)`. It loops until done and logs per-step fields (observation, agent_raw_output, action, next_observation, won, lost, module calls, tokens, latency, parse_failed, action_rewritten). It returns an episode record: won, steps_used, end_reason, totals, wall_clock_s, env_time_s, n_rejected_actions (heuristic matching "You can't" / "I don't understand" / "That's not a verb"), and n_repeated_actions.

### 8. Angle 1 — `scripts/run_angle1.py`
- Args: `--designs configs/designs/angle1 --split search --engines real,sim --agent {scripted-walkthrough|module:Class} --twm-env module:Class --run-id angle1_…`.
- Engines and agent are loaded by import path, so C's Agent and D's TWMEnv plug in without code changes. Sim is skipped with a clear error until a TWMEnv is supplied.
- Resumable: (design, seed, engine) triples already in `episodes.jsonl` are skipped.
- At the end it writes `runs/<id>/outcomes.csv` (design, seed, engine, won, steps_used, end_reason, wall_clock_s, env_time_s) for B, and `design_summary.csv` (design_id, split, engine, n_games, success_rate), derived only from the episode files.

### 9. Figure 1 — `scripts/plot_figure1.py`
Reads `design_summary.csv` and plots S_sim (y) against S_real (x), one labelled dot per design, with Wilson 95% error bars and the y=x line. Saves `figures/figure1.png` and `.pdf`.

### 10. Tests — `tests/`
- `tests/test_termination.py` (fast, no textworld needed; a fake inner engine is injected): the **four required cases**. (1) `quit` and "I'm done" → done, not won, reason quit. (2) The budget runs out → not won, reason budget. (3) The engine reports lost → not won, reason lost. (4) The engine reports won → success. Also tests `classify_end` and `is_quit_action` directly.
- `tests/test_real_env_integration.py` (skipped if `tw-make` is missing): it generates one game into tmp. The walkthrough → won. A no-op loop for 20 steps → budget. `quit` → quit. It also asserts that `admissible_commands` never appears in anything RealEnv returns, and that reset(seed) twice gives identical obs.
- `tests/test_designs.py`: all 12 configs validate, their ids are unique, and the configs are distinct.
- `tests/test_seeds.py`: the splits are disjoint and have the required sizes.

### 11. Dependencies (`pyproject.toml` via `uv add`)
`textworld`, `pandas`, `numpy`, `matplotlib`, `pytest` (dev). The existing torch/transformers deps are left unchanged.

## Risks
- **TextWorld on Apple Silicon / Python 3.13**: PyPI has only x86_64 macOS and Linux wheels for textworld 1.7.0, and it pins `tatsu==5.8.3`. `uv add textworld` may fail on this arm64 Mac. Fallbacks, in order: (a) an x86_64 Python under Rosetta via `uv python install cpython-3.12-macos-x86_64-none` (this would mean relaxing `requires-python` to `>=3.12`, which I'll do only if needed and will tell you); (b) running on Linux (Great Lakes/Kaggle). The code itself stays platform-agnostic, and the fast termination tests run without textworld.
- The initial-observation format must match what D feeds the TWM. CLAUDE.md flags that A and D need to agree on the banner stripping and goal text.

## Verification
1. `uv run pytest`: the four termination tests and the design/seed tests pass. If textworld installs, the integration tests pass too.
2. `uv run python scripts/make_seeds.py && uv run python scripts/generate_games.py --split dev` produces 20 `.z8` games plus a manifest.
3. Smoke pipeline: `uv run python scripts/run_angle1.py --split dev --engines real --agent scripted-walkthrough --run-id smoke`. Expect 12 designs × 20 seeds, all won by walkthrough, with `outcomes.csv` and `design_summary.csv` written and a rerun skipping all triples (resumability). Then `plot_figure1.py` on a summary with fake sim columns renders.
4. Manually read one `steps.jsonl` episode and confirm there is no `admissible_commands` anywhere.
