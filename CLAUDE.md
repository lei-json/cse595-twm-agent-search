# CLAUDE.md

CSE 595 (NLP) team project: **"Can Text World Models Reliably Guide Automated Agent Design?"**
Source of truth: `docs/` (proposal, "Explained from Scratch", Team Execution Plan). Read the Execution Plan
before changing any frozen contract below.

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

Gate: **nothing runs before the pilot** (`scripts/pilot.py`). Pick the backbone whose ReAct baseline wins
40–70% of dev games, then read 5 paired games side by side.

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
  tw-make settings (world 5 rooms, 10 objects, quest length 3–5 = `Random(seed).randint`, theme house).
- **Seed splits** (`configs/seeds.json`, frozen, sha1 in every manifest): dev 1000–1019, search 2000–2029,
  fresh 3000–3029, test 4000–4099.
- **Models**: TWM fixed. Agent backbone must **not** be Qwen-family (Gemma 4 12B default, gpt-oss-20b alt).
  Meta-agent: gpt-oss-120b on Groq or Gemini Flash, the same one for every arm and seed.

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
Archive starts with d01 + d03, d06, d09 (`--initial`), all scored by the arm's scorer. Then 5 generations × 4 new
designs on the 30 search seeds.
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

## Repo layout
```
env/        base.py (Env protocol), common.py (termination rules, paths, seeds), real_env.py (A), twm_env.py (D),
            games.py (tw-make wrapper; walkthrough loader = privileged, tests only)
agent/      base.py (Agent protocol), designs.py (schema), llm_agent.py (C), scripted.py (oracle smoke agents)
llm/        client.py (single OpenAI-compatible client; AGENT_/TWM_/META_ env vars), fake.py, oracle_twm.py
runner/     episode.py (agent<->env loop + per-step logging), batch.py (score designs), logger.py (RunLogger),
            tables.py (derived CSVs), cli.py (shared --agent/--twm flags and manifests)
search/     space.py (schema text, random arm), meta.py (meta-agent), loop.py (archive search + hidden scorer)
stats/      metrics.py, selection.py
analysis/   replay.py (teacher-forced + targeted replay), bins.py (error bins), behaviour.py
scripts/    make_seeds, generate_games, pilot, run_eval, run_angle1, run_angle3, run_angle4, analyze_angle1/2,
            analyze_heldout, plot_figure1/3, twm_single_step_accuracy, smoke_test.sh
configs/    constants.json, seeds.json, strategies.json, designs/angle1/d01–d12, designs/angle2/e01–e12
tests/      pytest suite (~90 tests, ~10 s; TextWorld-dependent tests skip without tw-make)
games/ data/ runs/zz_*   gitignored (regenerate / download / smoke outputs)
runs/<id>/  manifest.json, steps.jsonl, episodes.jsonl (+ derived CSVs). Append-only, never hand-edited.
```

## Commands
Python 3.13 via uv. `.venv` must use a **uv-managed** CPython: the pyenv 3.13.5 on this Mac lacks `_blake2`.
If you recreate the venv, use `uv venv --python-preference only-managed --python 3.13`. TextWorld is Linux/macOS only.
```bash
uv sync && uv run pytest                      # tests
bash scripts/smoke_test.sh                    # every pipeline end to end, offline (oracles); `clean` removes outputs
uv run python scripts/generate_games.py --split all --jobs 8

# models: flags or env vars AGENT_MODEL/AGENT_BASE_URL, TWM_MODEL/TWM_BASE_URL, META_MODEL/META_BASE_URL/GROQ_API_KEY
# (+ *_EXTRA_BODY JSON, e.g. AGENT_EXTRA_BODY='{"reasoning_effort":"low"}' for gpt-oss)
vllm serve X1AOX1A/WorldModel-Textworld-Qwen2.5-7B --port 8000          # TWM (T4s: --dtype half --tensor-parallel-size 2)
uv run python scripts/twm_single_step_accuracy.py                       # validate the TWM first
uv run python scripts/pilot.py backbones --models gemma4:12b gpt-oss:20b gemma4:e4b
uv run python scripts/pilot.py paired --agent-model gemma4:12b

uv run python scripts/run_angle1.py --agent-model gemma4:12b            # Angle 1 -> runs/angle1_search
uv run python scripts/analyze_angle1.py --run-id angle1_search && uv run python scripts/plot_figure1.py --run-id angle1_search
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle2 --split search --engines sim --run-id angle2_search_extra
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 configs/designs/angle2 --split fresh --engines real,sim --run-id angle2_fresh
uv run python scripts/analyze_angle2.py --search-runs angle1_search angle2_search_extra --fresh-run angle2_fresh
uv run python scripts/run_angle3.py --arm sim --search-seed 1           # also: --arm real / random; seeds 1, 2 (3)
uv run python scripts/plot_figure3.py --runs angle3_{sim,real,random}_s{1,2}
uv run python scripts/run_eval.py --angle heldout --designs configs/designs/angle1/d01.json runs/angle3_*_s1/final_design.json --split test --engines real --run-id heldout
uv run python scripts/analyze_heldout.py --run-id heldout
uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1,angle3_sim_s2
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
- Never use the walkthrough, `admissible_commands` or any engine-privileged info inside an agent.
  `scripted-walkthrough`, `noisy-walkthrough` and `--twm oracle` are smoke-test oracles; their numbers mean nothing.
- Don't edit `runs/`, `configs/seeds.json` or `configs/constants.json` without team agreement.
- Only Ollama is local; this Mac (M4, 16 GB) can't serve the 7B TWM in bf16. Real experiments run on a GPU with vLLM.
