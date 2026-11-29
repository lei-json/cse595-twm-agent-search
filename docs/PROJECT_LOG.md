# Project log: what was built, decided and verified

This file is a record of the implementation sessions (with Claude Code, Nov 27 2026): what was built, the
decisions taken, what was found and fixed, and how to reproduce every check on another machine. The study
design itself lives in the PDFs in `docs/`; the code conventions are in `CLAUDE.md`.

## Session 1: Member A (real TextWorld wrapper + Angle 1)

**Plan.** Approved as [claude-plan-member-a.md](claude-plan-member-a.md). User decisions:
- the design schema uses the Execution Plan's Step-0 names (`planning, react, reflection, memory,
  validity_check, strategy`);
- the scope was A's pieces plus interface protocols, a scripted stub agent and a minimal logger.

**Environment fix.** The original Mac's pyenv Python 3.13.5 links Homebrew `libb2`, which was missing, so
`hashlib.blake2b` failed and networkx/TextWorld could not import. `.venv` was rebuilt on a uv-managed CPython
3.13.16.

**TextWorld 1.7.0 behaviours found, which shaped `env/real_env.py`:**

| Behaviour | Consequence in the code |
|---|---|
| `quit` doesn't end the game; it asks "Are you sure you want to quit?" | quit-like actions are intercepted in the wrapper and end the episode as a failure |
| observations contain an ASCII banner, a right-padded status bar (`-= Room =-score/moves`) and `>` prompts | `clean_observation` strips them; the raw text is kept in `last_raw_observation` |
| after `max_episode_steps`, `done` stays True but the env keeps accepting steps | the wrapper enforces the budget itself and raises on further steps |
| `asynchronous=False` is faster (reset ~0.09 s, ~1 ms/step) | used everywhere |
| `textworld.Game.load` is **not thread-safe** (game generation failed in worker threads) | walkthroughs are read on the main thread |
| the same seed regenerates the same game | tested |

**Verified:**
- 40 tests passed, including the four required termination cases.
- An oracle smoke run of 12 designs × 20 dev games won all 240, and a rerun skipped all of them (resume works).
- `admissible` never appears in the logs.
- The real engine takes ~0.1 s per game.

The user committed this as `e458e02`.

## Session 2: every other member, plus cleanup

**Request.** "Complete all the dependencies: C's agent, D's simulator, everything."

### Word2World TWM format (the riskiest piece)
Sources:
- [Word2World repo](https://github.com/X1AOX1A/Word2World): `scripts/interact_with_world_model/run.py` and
  `scripts/single_step_accuracy/run.py`.
- Released data in [X1AOX1A/LLMasWorldModels](https://huggingface.co/datasets/X1AOX1A/LLMasWorldModels):
  `init_contexts/textworld/wm_instruct_test.json` (200 records) and `llama_factory/textworld_test_173.json`
  (173 conversations).

Findings, all implemented verbatim in `env/twm_env.py`:
- No system prompt exists in code. The system message is the **raw** TextWorld opening text (banner, objective,
  room, status bar `-= Room =-0/1`), then `"\nAVAILABLE ACTIONS: "`, then the engine's admissible commands,
  sorted and joined with `", "`.
- Each user turn is the bare action. Each assistant turn is the raw engine text including the status bar; a win
  adds a trailing `" [SUCCESS]"`. 171 of 173 test conversations end with it, and there is **no lose marker**.
- Decoding: temperature 0, top_p 1, max_tokens 512; the full history is re-sent on every call.
- The accuracy metric is the exact match `pred.strip() == gt.strip()` for every conversation prefix.
- No quantized (GGUF) version of the TWM exists on Hugging Face. This 16 GB Mac can't serve it in bf16, so the
  real TWM has **never been run**.

**Key design consequence.** The AVAILABLE ACTIONS list goes to the simulator only. The agent gets the same cleaned
opening observation and goal from both engines.

### Built
| Area | Code |
|---|---|
| Step-0 LLM client | `llm/client.py` |
| Member C | `agent/llm_agent.py`, `search/`, `scripts/run_angle3.py`, `plot_figure3.py`, `pilot.py` |
| Member D | `env/twm_env.py`, `analysis/`, `scripts/run_angle4.py`, `twm_single_step_accuracy.py` |
| Member B | `stats/`, `analyze_angle1.py`, `analyze_angle2.py`, `analyze_heldout.py` |
| Shared runner | `runner/batch.py`, `runner/cli.py`, `scripts/run_eval.py` |
| Test stand-ins | `llm/fake.py`, `llm/oracle_twm.py` (the real engine answering in Word2World format), `scripts/smoke_test.sh` |

**Cleanup (user request).** Deleted `adas.py`, `optimizer_llm.py`, `agent_config.json` and `main.py`, and
removed `torch`, `transformers` and `accelerate`, which were used only by `optimizer_llm.py`. The meta-prompt,
JSON-extraction, retry and seeded-call ideas from `adas.py` live on in `search/meta.py`.

### Decisions taken (change them only deliberately)
**Angle 3 search**
- Initial archive for every arm: `d01, d03, d06, d09`.
- Each arm scores 4 initial + 5×4 new designs on the 30 search seeds.
- The random arm scores with the real engine (`--random-scorer`). This is open for the team to confirm.
- Meta-agent: temperature 0.7, seed `search_seed*1000 + generation*10 + attempt`, at most 5 attempts.
- Duplicate designs = same switches + the same strategy text after lowercasing and collapsing whitespace.
- The final design is the best by the arm's own score; ties go to the earliest generation.

**Angle 2**
- 12 extra designs `e01–e12` vary the strategy prompt (from `configs/strategies.json`) over module combinations.
- best-of-N uses 1,000 draws (draw seed recorded) and random tie-break.
- Bootstrap B = 200, resampling search seeds and fresh seeds separately; fresh seeds are shared by B and C.

**Statistics**
- The paired bootstrap resamples **seeds**, with B = 1,000.
- Regret is the expectation over ties in the simulated argmax.

**Angle 4 binning rules**
- A step is correct if the normalised cleaned text matches **and** the won flag matches.
- Long-horizon drift = the first error happens at step ≥ 8.
- 40 steps are sampled for hand-checking.

**Agent**
- Stateless prompt per step, with an 8-step history window and max_tokens 512.
- Reflection keeps the last 3 lessons.
- Reflection triggers on a rejected command, or an unchanged observation after a command other than look/inventory.

**Behaviour metrics**
- "Repeated action" = identical to the previous action.
- "Rejected" = a short first line, with no room header, that matches `env/common.py:REJECTION_PATTERNS`.

### Bugs found and fixed
1. `textworld.Game.load` in worker threads crashed game generation → the walkthrough is read on the main thread.
2. `parse_action` left a trailing quote on `"take key".` → trailing quotes and punctuation are stripped in any order.
3. Figure 3 crashed on `None` hidden scores for non-sim arms → converted to numeric.
4. The held-out run crashed when an arm's final design *was* the baseline `d01` → identical duplicates are
   evaluated once.
5. **"Rejected" false positives.** TextWorld flavour text such as "...but you can't see anything other than a
   desk" counted as a rejected command (21% false rate in the smoke run) → only a short first line with no
   `-= Room =-` header is checked. This also affects when the agent's reflection module triggers.
6. Missed rejections: "You have to open the portal first.", "That doesn't seem to fit the lock.", "The portal is
   welded shut." → added to the patterns.
7. **Parse failures in the live run.** 7 of 20 steps failed, because long Thoughts hit the 256-token cap before
   `Action:` → agent max_tokens raised to 512, and the prompt asks for a 1–2 sentence Thought.
8. Thinking models (the local Qwen 3.5) returned **empty content** by default → set `*_EXTRA_BODY`
   `{"reasoning_effort": "none"}`, or `"low"` for gpt-oss.
9. In `docs/GPU_SETUP.md`, the flags `$M` were split at the quoted space → now a bash array.

### Verification results
- **Unit tests:** 98 passed, about 12 s. Two of them check the Angle-4 failure paths with a simulator that lies (it claims a win on any step): teacher-forced replay must flag `wrong_success_label`, and targeted replay must confirm the exploit.
- **Oracle protocol check:** 12 designs × 4 dev seeds, with TWMEnv driven by `OracleTWM`.
  - Won, steps and end reason were identical to RealEnv on all 48 (design, seed) pairs.
  - That took 545 simulator calls.
  - This validates the Word2World message protocol without a GPU.
- **Offline smoke test:** every pipeline end to end (pilot, Angles 1–4, held-out, all figures) with the
  `noisy-walkthrough` agent and the oracle simulator. It passed after fixes 3–5. As expected for a perfect
  simulator, τ_b = 1, regret = 0, disagreement = 0, and there were 0 confirmed exploits.
- **Live LLM agent, real engine:** `qwen3.5:9b-mlx` via Ollama with `reasoning_effort: none`, on dev games. It's
  Qwen, so these runs are for debugging only.

  | Design | Seed | Result | LLM calls | Parse failures | Time |
  |---|---|---|---|---|---|
  | d01 | 1000 | lost (budget, 20 steps) | 20 | 1 | 328 s |
  | d01 | 1001 | won in 3 steps | 3 | 0 | 30 s |
  | d03 | 1000 | lost (budget) | 46 | 7 | 561 s |
  | d03 | 1001 | won in 3 steps | 6 | 0 | 34 s |
  | d03 (after fix 7) | 1000 | lost (budget) | 47 | **0** | 329 s |

  Latency on the M4 was about 7–16 s per call.

### Estimates given (to be replaced by the pilot's measured games/hour)
- **Models.** Three roles: the TWM (fixed), one agent backbone (chosen by the pilot; Gemma 4 12B first, E4B as
  fallback) and one meta-agent (Groq API). Only the TWM and the agent run on the GPU.
- **Local Mac.** The real-engine half of Angle 1 alone would take about 24–48 h. The simulated half isn't valid
  locally, and the agent can't be split across machines because Angle 1 is a paired comparison.
- **Rented GPU** (A100 80 GB recommended; 48 GB is tight).
  - Angle 1 takes about 7–10 h with the current one-game-at-a-time code, or about 1–1.5 h with parallel episodes.
  - The whole study takes about 100 h serial, or about 10–20 h parallel.

### Live smoke test (added at the user's request)
`scripts/live_smoke_test.sh` + `scripts/check_live_smoke.py` run every pipeline at a tiny size with the **real**
LLMs and check the failure modes seen in the live Qwen run:
- empty replies from thinking models;
- parse failures;
- a silent simulator;
- missing final designs.

They also project run time from the measured speed. This is **required** before the pilot or any full run on a
new machine or setup. Verified offline only, as a dry run with oracles
(`AGENT_SPEC=noisy-walkthrough TWM_SPEC=oracle META=random bash scripts/live_smoke_test.sh`). The checker
correctly WARNs that no LLM agent was used. Its run prefix is `zz_livesmoke_` (an earlier `zz_live_` prefix
collided with the live-agent test runs).

The pilot was also added to the offline smoke test (it had never run). Two unit tests with a lying simulator now
cover the Angle-4 failure paths.

## Session 3 (2026-11-29): parallel games and the 4-hour study size

### Built
- **`--workers N` on every runner** (`run_eval`/`run_angle1`, `run_angle3`, `pilot`, `run_angle4 replay|targeted`).
  `runner/batch.evaluate` plays N games at once in threads; vLLM batches their requests.
  - Each thread gets its own Env per engine (`Models.env` is now the env factory); the LLM clients are shared.
  - `env.common.TEXTWORLD_LOCK` (re-entrant) wraps every TextWorld call: RealEnv reset/step/close, TWMEnv's
    initial context, OracleTWM, `load_walkthrough`, `entity_names`. TextWorld's Python layer isn't thread-safe
    (Jericho copies its C library per instance, but the gym registry and `Game.load` are shared). Engine calls
    take milliseconds, so the lock costs nothing next to the LLM calls.
  - `RunLogger` appends under a lock; `LLM.stats` counters too.
  - Ctrl-C or an error in any game sets every running batch's stop flag; games stop after their current step
    with `EpisodeAborted` (orphan steps, dropped by analysis, replayed on resume). The real error is reported,
    not the aborts it caused.
  - Angle 3 scores a whole generation in one batch; with workers > 1 the sim arm's hidden real games run
    alongside its simulated ones (`Search(concurrent_hidden=True)`).
  - Progress lines end with `games/h` and `ETA`; manifests get `workers`, `session_episodes`,
    `session_games_per_hour`. The pilot's `games_per_hour` is now session throughput (per-game `wall_clock_s`
    includes server queueing under concurrency).
- **`run_angle3.py --reuse-initial-from RUN`** (`search/reuse.py`): copies the initial designs' episodes and steps
  from Angle 1 (tagged `copied_from`) instead of replaying them. Refused unless agent, agent/TWM model,
  temperature, step budget, history window, seeds-file hash, split and design contents match.

### Decisions
- **Study size, in two steps** (all numbers and the `--workers` per run are in `docs/EXPERIMENT_CONFIG.md`; the
  superseded plans are archived there, marked not to be followed):
  - **v1** (superseded): 15 games per design, everything else as proposed. ~4,360 games, ~3.5–4 h on an H100,
    ~6.5–7 h on an A100.
  - **v2 (in force)**, chosen by the user to finish in under 3 h on one A100: ~1,410 games, ~2.6–2.8 h, ~$7.
    - 15 games per design;
    - Angle 2's pool is d01–d12 only (N = 2, 4, 8);
    - Angle 3 runs search seed 1 only, with the real and sim arms (no random arm) and 3 generations;
    - the held-out tests are d01 + the 2 final designs × 50 test games.
    Fallbacks: add the random arm back if Angle 1 measures ≥ 900 games/h; use `--generations 2` if it's well
    under 800.
  The analysis scripts were checked on smoke outputs in the v2 shape (a 12-design Angle-2 pool with
  `--Ns 2 4 8`, and Figure 3 with only the sim and real arms).
  `configs/seeds.json` and `constants.json` are unchanged in both. Every deviation is to be reported; their costs
  are listed in EXPERIMENT_CONFIG.md:
  - per-design scores are noisier (SE ≈ 13 points at p = 0.5, vs ≈ 9 at 30 games);
  - Angle 3 isn't replicated and has no random control;
  - the held-out difference has an SE of ~7–10 points.
- **GPU: A100 80 GB** for v2 (~2.6–2.8 h); an H100 would take ~1.8–2 h.
- vLLM's temperature-0 decoding isn't batch-invariant, so server load can flip a rare token. This already held
  whenever processes shared a server, and it affects both engines alike; the code's outcomes don't depend on N.

- **Models and platform for the GPU run (2026-11-29):**
  - the GPU is an A100 80 GB on vast.ai;
  - the agent is `google/gemma-4-12B-it`, which needs a vLLM **nightly** build (support for it isn't in a stable
    release yet), with `openai/gpt-oss-20b` as the alternative;
  - the meta-agent is `openai/gpt-oss-120b:free` on **OpenRouter's free tier**, replacing Groq. It's the same
    model as planned, so the meta-agent doesn't change. `llm/client.py`'s META default now points to OpenRouter
    and accepts `OPENROUTER_API_KEY`.
  Setup steps: `docs/GPU_SETUP.md` steps 0–5.

### Verification
- **Unit tests: 107 passed** (98 + 9 in `tests/test_workers.py`): 1 vs 6 workers give identical outcomes; one
  env per thread, all closed; every step line valid and complete per attempt_id; a shared env dict is refused
  with workers > 1; an error stops every game and a resume finishes without replaying anything; `stop_all`
  aborts a running batch; Angle 3 serial vs parallel gives the same archive, final design and hidden scores; a
  generation is scored as one batch; hidden-scorer errors propagate; reuse copies without replaying and refuses
  mismatched sources; real engine + oracle simulator at 4 workers match 1 worker exactly.
- **Offline smoke test** passes with `--workers 4` on every pipeline and `--reuse-initial-from` in Angle 3
  (Angle 1 with the oracle simulator: τ_b = 1, regret = 0, disagreement = 0).
- **Live smoke test, dry run with oracles** passes with `WORKERS=4` (the default).
- **Not verified:** the threaded path against real vLLM servers (the live smoke test covers it on the GPU), and
  the throughput estimates (~1,600 games/h on an H100), which come from token counts in the Ollama runs.

## Still to do
See the Status section in `CLAUDE.md`. In short:
- add the cost-comparison table;
- commit and push;
- then follow `docs/GPU_SETUP.md`: serve and validate the TWM, **run the live smoke test**, run the pilot, run
  Angles 1–4 and the held-out tests.

## Reproducing this log's checks on another machine
```bash
uv sync
uv run pytest                                                     # 107 passed
uv run python scripts/generate_games.py --split dev               # identical games: same seeds and tw-make settings
bash scripts/smoke_test.sh                                        # prints "SMOKE TEST PASSED"
uv run python scripts/run_eval.py --split dev --limit-seeds 4 --engines real,sim \
    --agent noisy-walkthrough --twm oracle --run-id zz_oracle     # outcomes.csv: sim == real on every pair
# live agent (needs Ollama + a pulled model; numbers vary with the model)
AGENT_EXTRA_BODY='{"reasoning_effort":"none"}' uv run python scripts/run_eval.py --angle pilot \
    --designs configs/designs/angle1/d01.json configs/designs/angle1/d03.json --split dev --limit-seeds 2 \
    --engines real --agent llm --agent-model <model> --agent-base-url http://localhost:11434/v1 --run-id zz_live_agent
bash scripts/smoke_test.sh clean; rm -rf runs/zz_oracle runs/zz_live_agent*
```
The offline checks are deterministic: same games, same oracle behaviour. Live LLM results depend on the model
and its quantization.
