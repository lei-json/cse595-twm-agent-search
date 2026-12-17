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

## Session 4 (2026-11-29): the GPU run on vast.ai (running log)
This section is kept up to date while the run is in progress, in the order things happened. Times are the
machine's clock (UTC).

### Machine
- **Rejected offer:** a vast.ai "A100 PCIE" that turned out to have 40 GB, hosted in China. Destroyed before use:
  40 GB can't hold both models (~38 GB of weights), and Hugging Face is blocked there.
- **Used:** a vast.ai on-demand instance in Czechia.
  - GPU: **A100-SXM4-80GB**, driver 595.91.07 (CUDA 13.2).
  - 128 CPU cores, 503 GB RAM, 120 GB disk, $1.09/h.
  - Image: `vastai/base-image`, in SSH mode.
  - Access: `ssh -p 11126 root@80.188.223.202`. The session runs in tmux `ssh_tmux`, with these windows:
    - 0: project;
    - 1: vLLM install;
    - 2: spare;
    - 3: simulator server;
    - 4: agent server.
- Check: `nvidia-smi; df -h /; free -g; nproc`.

### Setup (GPU_SETUP steps 1–5)
1. **Settings:** `~/study.env` holds HF_TOKEN, the server URLs, AGENT_MODEL and the META_* settings. Keys are never
   printed.
2. **Weights:**
   - `uvx --from huggingface_hub hf download X1AOX1A/WorldModel-Textworld-Qwen2.5-7B` and
     `... google/gemma-4-12B-it`, 37 GB in total.
   - vast's image sets `HF_HOME=/workspace/.hf_home`, so they're cached there.
3. **vLLM:**
   - The cu129 nightly install command resolved to **vLLM 0.34.0**, the stable PyPI release of 2026-11-16, with
     torch 2.14.0+cu130 and a mismatched torchaudio 2.11.0+**cu129**.
   - Result: `vllm --version` crashed with "PyTorch and TorchAudio were compiled with different CUDA versions".
   - Fix:
     ```bash
     uv pip install --python ~/vllm-env/bin/python --no-deps --reinstall-package torchaudio \
         torchaudio==2.11.0+cu130 --index-url https://download.pytorch.org/whl/cu130
     ```
   - **Finding:** stable vLLM 0.34.0 already supports Gemma 4 (`Gemma4UnifiedForConditionalGeneration`), so no
     nightly build is needed. GPU_SETUP step 3 now installs `vllm==0.34.0` plus this torchaudio line.
4. **Servers:**
   - Commands, exactly as in GPU_SETUP step 4:
     - simulator: `vllm serve X1AOX1A/WorldModel-Textworld-Qwen2.5-7B --port 8000 --dtype bfloat16 --max-model-len 16384 --gpu-memory-utilization 0.30`;
     - agent: `vllm serve google/gemma-4-12B-it --port 8001 --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization 0.55`.
   - Simulator: KV cache 144,384 tokens. Agent: 75,166 tokens. GPU in use: 67.6 / 80 GB.
   - The agent's `generation_config.json` sets default sampling (temperature 1.0, top_k 64, top_p 0.95). Our
     client always sends temperature 0, so decoding is greedy.
   - A Gemma test with a system prompt replied `Thought: ... Action: pick up the apple`, with no thinking text
     (35 tokens).
5. **Code:**
   - Copied from the Mac with `rsync` (commit 188ec43 plus the uncommitted doc edits), then
     `chown -R root:root ~/cse595`.
   - `uv sync && uv run pytest -q`: **107 passed**.
   - `generate_games.py --split all --jobs 16`: 180 games.
   - `smoke_test.sh`: **SMOKE TEST PASSED**.
6. **Simulator validation:** `uv run python scripts/twm_single_step_accuracy.py --concurrency 32`.
   - Result: **average_accuracy 0.623** over 1,993 predictions (`runs/twm_validation/single_step_metrics.json`).
     The paper's Table 1 gives 70.60% EM for this model.
   - By step: steps 1–2 0.97–0.99, step 4 0.91, steps 5–9 0.39–0.53.
   - Mismatches were inspected on 40 conversations. Most are **TextWorld's randomized flavour text** on entering
     a room, e.g. "Well I'll be, you are in the place we're calling the living room" vs "You find yourself in a
     living room". The paper itself calls EM "a conservative lower bound" for TextWorld. There were also some real
     errors, e.g. "put milk on stove" predicted as "That's not a verb I recognise" instead of the win.
   - Judgement: the protocol works (near-perfect on early steps), and the gap to the paper is mostly the
     surface-form lower bound. Reported as-is.
7. **Meta-agent:**
   - `openai/gpt-oss-120b:free` now returns **404 "This model is unavailable for free"**.
   - Switched to the paid slug **`openai/gpt-oss-120b`**: same model, ~$0.0000094 per test call (OpenRouter picked
     the provider). The defaults in `llm/client.py`, `~/study.env` and the docs were updated.

### Gates
- **Live smoke test PASSED** (`bash scripts/live_smoke_test.sh`, `WORKERS=4`; log in `~/live_smoke.log`).
  - Volume: 8 runs, 62 episodes, 848 steps.
  - Agent: 0% empty replies, 0% parse failures, 7.1% validity rewrites.
  - Simulator: 0% empty answers.
  - Meta-agent: 1 call each for the real and sim arms, 0 rejected.
  - Throughput: 38.5 s per game; **296 games/h at --workers 4** on tiny runs. The pilot and Angle 1 measure
    the real rate.
  - **Workers check:** a sampler logged each vLLM server's `vllm:num_requests_running` every second to
    `~/concurrency.log`. The agent server reached **4 requests running at once** at `WORKERS=4`, and the
    simulator up to 13 (validation concurrency 32), so games really run in parallel.
  - **WARN: the simulator never reported a win.** Simulated games won 0/24; the same designs and games won 29/38
    in the real engine.
- **Investigating that warning (scripts in `/tmp/simwin.py`, `/tmp/wintest.py`, `/tmp/tf.py` on the machine):**
  1. The simulator prompt matches Word2World's format exactly: banner, step-by-step objective, room, status
     bar, `AVAILABLE ACTIONS`.
  2. Example, game 1000: in the free-running simulation the agent played the winning move
     `put pillow into portmanteau`. The simulator answered "You put the pillow into the portmanteau." with no
     score line, no "*** The End ***" and no `[SUCCESS]`. "insert … into …" got "That can't contain things."
  3. **On Word2World's own validation data** (`textworld_test_173`, their prompts, temperature 0), the
     simulator predicts `[SUCCESS]` on only **32 of 171 winning steps (19%)**. For the common final move
     "put milk on stove" it typically answers "That's not a verb I recognise." So this is the model as
     served, not our prompt.
  4. **Our games, teacher-forced** (the real history fed in, then the real winning action): `[SUCCESS]` in
     **11 of 20** real wins (55%). In free-running simulation the history drifts, and the win rate fell to
     0/24.
  - Meaning:
    - the simulator strongly **under-reports wins**, which is evaluation error of the kind Angles 1 and 4
      measure;
    - but if simulated success is ~0 for every design, τ_b and regret carry little information, and the sim
      arm searches on noise.
  - Status: reported to the user before the pilot. The pilot's paired run measures simulated vs real win
    rates on dev games.
  - **Not ruled out:** a serving difference from Word2World's own evaluation. The paper reports ~99.9% WM
    success for agents in TextWorld (Table 2), which doesn't fit a 19% win-marker rate.
- **Checked against the Word2World repo (X1AOX1A/Word2World):**
  - Files read: the README; `scripts/interact_with_world_model/run.py` and `run.sh`;
    `scripts/single_step_accuracy/run.py`.
  - The checkpoint is the one in their table: `X1AOX1A/WorldModel-Textworld-Qwen2.5-7B`. The README has no
    revision notes; its alternative is `X1AOX1A/WorldModel-Textworld-Llama3.1-8B`.
  - **Our protocol matches theirs on every point:**
    - win only when the output contains `" [SUCCESS]"`; the text before it is kept as the observation;
    - decoding at temperature 0, top_p 1, max_tokens 512;
    - full history re-sent each turn, with the assistant turn stored without the marker;
    - single-step accuracy as exact match after `.strip()`.
  - Their vLLM serve uses default dtype and context length plus `--enable-prefix-caching`, which doesn't
    change outputs.
  - Conclusion: the low win-marker rate reproduces on **their own data with their own decoding**, so it's a
    property of the released checkpoint, not of our setup. It may differ from the checkpoint behind the
    paper's Table 2; we can't tell.
  - (An unrelated project with the same name, umair-nasir14/Word2World with arXiv 2405.06686, makes 2D game
    levels from stories and has no TextWorld model. Our proposal cites Li et al. 2026 = arXiv 2512.18832.)

### Pilot, part 1, and the root cause of the missing simulator wins
- **Backbone pilot:** `uv run python scripts/pilot.py backbones --models "$AGENT_MODEL" --workers 20`.
  - Gemma 4 12B won **18/20 = 0.90** of the real dev games (`tw-make custom`), above the 40–70% band.
  - 2,706 games/h at 20 workers, real engine only.
  - The agent server peaked at **20 running requests**, so `--workers 20` is fully parallel.
- **Qwen simulator on the same 20 dev games, free-run:**
  `run_eval.py --angle pilot --designs configs/designs/angle1/d01.json --split dev --limit-seeds 20 --engines sim --workers 20 --run-id zz_twmcheck_qwen`.
  Result: **0/20 simulated wins** (real: 18/20).
- **Llama-3.1-8B checkpoint** (`X1AOX1A/WorldModel-Textworld-Llama3.1-8B`, downloaded, served on port 8000 in
  Qwen's place with the same flags; KV cache 57,856 tokens at 0.30):
  - On Word2World's validation data: EM **0.718** (paper 70.45%), and `[SUCCESS]` on **171/171** win steps (17
    false wins).
  - On our games, teacher-forced: **0/38**.
- **Root cause: game distribution.** All 173 Word2World test games are TextWorld's built-in **`tw-simple`**
  game. Every one starts in the Bedroom, uses the same five rooms (Bedroom, Kitchen, Living Room, Backyard,
  Garden) and has the same goal, "put the food on the stove"; max scores are 3 or 4. Our `tw-make custom` games
  (random 5-room worlds, random quests) are out of distribution for both checkpoints.
- **`tw-simple` games** (`tw-make tw-simple --rewards balanced --goal detailed --seed N`; script
  `/tmp/simple_test.py`):
  - The text matches Word2World's exactly, including max scores of 3 or 4.
  - Over 10 games, oracle walkthrough: Llama won 10/10 teacher-forced and 10/10 free-run; Qwen won 0/10
    teacher-forced and **10/10 free-run**. Free-run is what TWMEnv does.
- **Gemma + Qwen simulator on `tw-simple` versions of dev 1000–1019** (`--games-dir /tmp/tws_games`, run
  `zz_twsimple_check`):
  - **detailed goal: real 20/20, sim 20/20.** That's a ceiling: the goal lists every step.
  - **brief goal** (`--goal brief`; the objective reads e.g. "The dinner is almost ready! It's only missing a
    grilled half of a bag of chips."; run `zz_twsimple_brief`): **real 7/20 = 0.35, sim 13/20 = 0.65.** Both
    engines have signal, and the simulator over-estimates.
  - Throughput with both engines at 20 workers: ~950–1,700 games/h.
- **Decision needed (team): the games.** Changing `configs/constants.json` tw-make settings is a frozen Step-0
  change. No real results exist yet, so nothing is invalidated. Options:
  - keep `custom` (the simulator never wins);
  - `tw-simple` + detailed goal (ceiling);
  - **`tw-simple` + balanced rewards + brief goal** (recommended).
  The Qwen simulator stays loaded on port 8000.
- **Decision (user, 2026-11-29): switch the study's games to `tw-simple`.** The steps (game settings and
  generator, regenerate, tests, live smoke test, pilot) follow below once done.
- **Switch applied:**
  - `configs/constants.json` `tw_make` = `{"challenge": "tw-simple", "rewards": "balanced", "goal": "brief"}`,
    with the old values recorded in `_comment`.
  - `env/games.py` `tw_make_args` builds `tw-simple --rewards balanced --goal brief --seed N` and still
    supports `custom`.
  - Tests:
    - `tests/test_configs.py` checks the new settings, plus a new `test_tw_make_args`;
    - `tests/test_real_env_integration.py`'s walkthrough length check is now `< 20`, since tw-simple
      walkthroughs take 8–12 steps.
  - Docs updated: EXPERIMENT_CONFIG.md, CLAUDE.md, GPU_SETUP.md.
  - On the GPU:
    - `rm -rf games runs/zz_*`;
    - `uv run pytest -q`: **108 passed**;
    - `generate_games.py --split all --jobs 32`: 180 games, walkthroughs 8–12 steps (median 12);
    - `smoke_test.sh`: PASSED.
- **Live smoke test on tw-simple: PASSED with no warnings.**
  - Volume: 62 episodes, 1,016 steps.
  - Agent: 0% empty replies, 0% parse failures, 1.7% rewrites.
  - **Simulator wins: 11/24** (real: 17/38).
  - Meta-agent: 1 call per arm, 0 rejected.
  - 361 games/h at `--workers 4`.
- **Pilot on tw-simple:**
  - `pilot.py backbones --models "$AGENT_MODEL" --workers 20`: Gemma 4 12B won **8/20 = 0.40**, which is **in
    the 40–70% band**. Mean 17.9 steps; 2,250 games/h real-only at 20 workers. **Gemma is kept as the agent.**
  - `pilot.py paired --agent-model "$AGENT_MODEL" --workers 10` (d01, dev 1000–1004): **real 1/5, sim 5/5**;
    754 games/h. The simulator over-estimates success; see `runs/pilot_paired_google-gemma-4-12b-it/side_by_side.md`.
- **Run-time estimate for plan v2 (~1,410 games), from the measured rates:**
  - Mixed real + sim at 20 workers measured ~950 games/h (`zz_twsimple_brief`); real-only ran at ~2,250
    games/h.
  - At ~48 games in flight, expect ~1,400–2,000 games/h. The simulator's KV cache (144k tokens) limits the
    number of simulated games in flight.
  - **Total ≈ 1.2–1.5 h** of experiments, including Angle 3's generation-by-generation waits and the analysis,
    instead of the plan's 2.6–2.8 h.
  - Check: read Angle 1's `games/h` after ~15 minutes.

### For the project report: why the games changed
1. **The released TextWorld simulator fails on general TextWorld games.**
   - With our original `tw-make custom` games (random 5-room houses, quest length 3–5), the Qwen-7B simulator
     reported **0 wins in 44 simulated games** (24 in the live smoke test, 20 in the pilot check). On the same
     games the real engine won 29/38 and 18/20.
   - Even fed the real history up to the winning move, it called only 11/20 wins.
   - The Llama-8B checkpoint called 0/38.
   - This is not a bug in our setup. Our protocol matches Word2World's code line by line, and on their own test
     data the same Llama model reproduces their paper (EM 71.8% vs 70.45%).
   - The cause is **training-distribution narrowness**: both checkpoints were trained only on TextWorld's
     built-in `tw-simple` game (fixed five-room map, bedroom start, "put the food on the stove" goal).
   - This is itself a finding about using text world models to evaluate agents: the simulator's success signal
     doesn't transfer beyond the game family it was trained on, even within TextWorld.
2. **So we switched to `tw-simple`** (`tw-make tw-simple --rewards balanced --goal <goal> --seed N`), the
   simulator's own game family. The seeds, step budget, models and protocol are unchanged.
3. **Goal wording matters (detailed vs brief).** Gemma with design d01 on the 20 dev seeds:

   | Games | Real engine | Simulator |
   |---|---|---|
   | `custom` | 18/20 | 0/20 |
   | `tw-simple`, **detailed** goal (step-by-step instructions, as in Word2World's data) | 20/20 | 20/20 |
   | `tw-simple`, **brief** goal (e.g. "The dinner is almost ready! It's only missing a grilled half of a bag of chips.") | 7/20 | 13/20 |

   - With the detailed goal the task is solved by following instructions: every design would score ~100% in
     both engines, and there's nothing to rank.
   - With the brief goal the agent has to explore. Both engines give usable signal, and the simulator
     **over-estimates** success (65% vs 35%), which is the evaluation error the study measures.
   - The brief goal is a small shift from the simulator's training prompts, which always carried the detailed
     goal. Report that too.
   - We use the brief goal.
4. **Note for Angle 4 (teacher-forced replay).** On `tw-simple` with the oracle walkthrough, Qwen called the
   win 10/10 when running on its own outputs (free-run, as in the study), but **0/10 when fed the real engine's
   observations** (teacher-forced). Llama called 10/10 both ways. Teacher-forced replays with Qwen will
   therefore under-report wins. Keep this in mind when interpreting Angle 4.

### The experiments (plan v2 + random arm)
- **Commits:**
  - `a54dfd4`: tw-simple, vLLM 0.34.0, paid meta-agent; pushed to `myversion/feature/random`;
  - `1e39c76`: cost comparison table.
  - Code is copied to the GPU with `rsync`, so manifests record a clean commit.
- **User decision:** restore Angle 3's random arm (`angle3_random_s1`, `--workers 8`). The held-out tests then
  cover d01 plus all 3 final designs (≤200 games). EXPERIMENT_CONFIG.md updated: ~1,640 games in all.
- **Coverage check against the proposal and Execution Plan**, for every angle:
  - Angle 1: τ_b, regret, disagreement and the sim−real gap with paired-bootstrap CIs, plus Figure 1.
  - Angle 2: A/B/C, luck and simulator error with CIs, plus Figure 2.
  - Angle 3: Figure 3 (sim, real and random arms) and `angle3_by_generation.csv`.
  - Held-out: paired difference from d01 with CIs.
  - Angle 4: replay with error bins and a hand-check sample, the behaviour chart, targeted exploits.
  - All of these already ran on real-model data in the live smoke test.
  - **Missing: the proposal's cost comparison.** Added `scripts/cost_summary.py`, which reports sim vs real
    calls, tokens and wall-clock per game plus agent module calls, writes `runs/cost_summary.csv` and
    `runs/cost_by_engine.csv`, and skips copied episodes. It has a unit test and now runs in both smoke tests.
    109 tests pass.
- **Phase A started 08:37:**
  - window 0: `run_angle1.py --dtype bf16 --serving-stack "vLLM 0.34.0" --gpu-type A100-SXM4-80GB --limit-seeds 15 --workers 32`
    (log `~/angle1.log`);
  - window 2: `run_eval.py --angle 2 --designs configs/designs/angle1 --split fresh --engines real,sim --run-id angle2_fresh ... --limit-seeds 15 --workers 16`
    (log `~/angle2.log`).
  - Both are in `~/phaseA.sh`.
  - Early load: GPU at 100%, ~36–40 agent requests running, none waiting, KV cache 6–37% used. The work is
    GPU-bound; combined ~1,200 games/h.
- **Phases B and C start automatically** (scripts `~/phaseB.sh`, `~/run_arm.sh`, `~/phaseC.sh`; tmux windows
  `auto-B` and `auto-C`; logs `~/phaseB.log` and `~/phaseC.log`).
  - **B**, when Angle 1 finishes:
    - Angle 3 arms in windows `a3-real`, `a3-sim` and `a3-random`, each with
      `--search-seed 1 --generations 3 --limit-seeds 15 --reuse-initial-from angle1_search`, at 16, 16 and 8
      workers;
    - `analyze_angle1` and `plot_figure1`;
    - `run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search --workers 8`.
  - **C**, when Angle 2 and all three arms finish:
    - `analyze_angle2 --Ns 2 4 8` and `plot_figure3` (3 arms);
    - Angle 4 behaviour and targeted;
    - held-out: `--split test --limit-seeds 50 --workers 48`, d01 + 3 final designs;
    - `analyze_heldout --baseline d01` and `cost_summary.py`;
    - then `tar czf ~/results_<date>.tgz runs figures`.
- An earlier attempt to create `phaseB.sh` through an inline heredoc broke on quoting. Part of it ran on the Mac
  and failed at argument parsing: nothing started, and the stray `~/angle3_.log` on the Mac was removed. The
  scripts are now copied over as files.

### Angle 1 results (finished 09:02; `runs/angle1_search`, `figures/figure1.png`)
12 designs × 15 search games (2000–2014) × both engines. Real success is 0.00–0.20 per design; simulated
success is 0.20–0.80.

| Metric | Value | 95% CI (paired bootstrap over seeds, B = 1000) |
|---|---|---|
| Kendall τ_b (sim vs real ranking) | **−0.41** | [−0.62, +0.18] |
| Selection regret | +0.13 | [0.00, +0.37] |
| Paired disagreement | **0.59** | [0.48, 0.71] |
| Mean sim − real | **+0.45** | [+0.25, +0.64] |

- The simulator over-estimates **every** design.
- Real success is near the floor: d01 is 0.13 here vs 0.40 on the dev pilot. Real scores therefore barely
  separate the designs, which makes τ_b noisy and keeps regret small. Mention this in the report.

### For the project report: the reference paper, and how its model behaved for us
**The proposal's two anchor papers:**
- **Hu et al. 2025, ADAS (ICLR):** the problem, i.e. searching over agent designs, where each candidate must
  be executed to be scored.
- **Li et al. 2026, "From Word to World: Can Large Language Models be Implicit Text-based World Models?"
  (ACL 2026, arXiv 2512.18832; code at github.com/X1AOX1A/Word2World):** the simulator we use, and the framing
  that a world model's usefulness depends on behavioural coverage and environment complexity.
- (The unrelated umair-nasir14/Word2World, arXiv 2405.06686, is a story-to-2D-level generator with no TextWorld
  model.)

**What Li et al. report for TextWorld:**
- Table 1: next-state exact-match accuracy **70.60%** for the Qwen2.5-7B SFT model and 70.45% for
  Llama-3.1-8B. For comparison, few-shot GPT-5 gets 44.27% and 3-shot Claude Sonnet 4.5 gets 49.12%.
- Table 2: agents' success inside the world model is **~99.9%** on average, vs ~99.5% in the real engine.
- Exact match is "a conservative lower bound" for TextWorld.
- Training data: 2.5K training games, 200 test games, ~40K trajectories. The test data shows these are all
  `tw-simple` games.

**How the released checkpoints behaved in our tests:**

| Test | Qwen2.5-7B (used) | Llama-3.1-8B |
|---|---|---|
| Their test data (`textworld_test_173`): exact-match accuracy | 62.3% (paper 70.6%) | **71.8%** (paper 70.45%) |
| Their test data: win steps where `[SUCCESS]` is predicted (teacher-forced) | **32/171 = 19%** | 171/171 |
| Our `tw-make custom` games: free-run wins | **0/44** | — |
| Our `tw-make custom` games: teacher-forced wins | 11/20 | 0/38 |
| `tw-simple`, oracle walkthrough: free-run wins | 10/10 | 10/10 |
| `tw-simple`, oracle walkthrough: teacher-forced wins | **0/10** | 10/10 |
| The study (Angle 1: `tw-simple`, brief goal, Gemma) | sim 0.20–0.80 vs real 0.00–0.20, mean gap **+0.45** | — |

**These numbers measure different things. In particular, 19% is not a paper number.**
- **70.6%** (paper): the share of individual steps whose predicted text exactly matches the real game's text.
- **~99.9%** (paper): agents' win rate when playing entirely inside the simulator.
- **19%** (our extra test; the paper doesn't report it): on the paper's own test data, of the steps where the
  real game was won, how often the simulator said "win". It missed the other 81%.
- **20–80%** (our study): per design, the share of games the simulator calls won. The real engine gives 0–20%.

**Why the simulator both misses wins and invents them: teacher-forced vs free-running.**
- **19% is teacher-forced.** The simulator sees the real game's text for every earlier step and predicts only
  the next one. Fed real text, this Qwen checkpoint rarely emits the win marker (also 0/10 on `tw-simple`).
- **The study is free-running.** The simulator sees only its own earlier answers, which is how the paper's
  Table 2 and our TWMEnv use it. Here it declares wins readily: 10/10 on walkthroughs, and far above the real
  rate for our agents. Its imagined game becomes easier than the real one.
- **The paper's ~99.9% is consistent with this.** Their agents won almost always in both engines, so a
  generous simulator showed no gap. Our agents win only 0–20% in the real engine, so the generosity shows up
  as a large optimistic gap.
- **Conclusion: the released Qwen checkpoint is miscalibrated in both directions.** It under-calls wins on
  real history and over-calls them on its own history. Since the study uses it free-running, our simulated
  scores are optimistic. The released Llama checkpoint reproduces the paper; the released Qwen one doesn't.
- **Mismatch types (exact match).** Most mismatches are harmless rewordings of TextWorld's random flavour
  text, e.g. "You find yourself in a living room" vs "Well I'll be, you are in the place we're calling the
  living room". Some are real errors, e.g. "That's not a verb I recognise" for the winning move
  "put milk on stove".

### For the project report: which of the three error sources dominates (interim, after Angle 1)
The proposal names three sources:
- **(i) evaluation error:** wrong transitions or success labels;
- **(ii) selection bias**, the optimizer's curse: the max of noisy scores is optimistic;
- **(iii) adaptive distribution shift:** search moves to behaviour the simulator wasn't validated on.

**Interim view: (i) evaluation error dominates.**
- **Angle 1 has no selection and no search.** Its gaps are evaluation error plus zero-mean sampling noise.
- **Yet the mean gap is +0.45** (CI [+0.25, +0.64]), and it is positive for all 12 designs. Only a biased
  simulator can produce a gap that large and that one-sided.
- **Selection bias can't explain it.** (ii) inflates only the selected maximum; it can't raise the average of
  all designs or invert the ranking.
- **τ_b and disagreement point the same way.** τ_b = −0.41 and 59% paired disagreement mean the simulator
  misjudges individual games, which is not a selection effect.
- **The two earlier failures were also evaluation error, caused by distribution shift in the environment**
  rather than in agent behaviour:
  - the simulator never reported a win on `custom` games;
  - the brief goal is a milder prompt shift, since all training prompts carried the detailed goal.
- **Still to confirm:**
  - Angle 2 measures (ii) directly as A−B (luck) next to (i) as B−C (simulator error). Expectation: B−C ≫ A−B.
  - Angle 3's Figure 3 shows whether the sim-vs-hidden-real gap *grows* over generations, which is (iii).
  - Angle 4's error bins will show which kind of evaluation error dominates: false success labels or lenient
    transitions (the simulator accepting actions the real engine rejects).
- **Caveat:** real success near the floor (0–0.20) compresses the real scores. τ_b is then noisy, and regret
  (0.13) may understate the cost of selecting by simulated score.

### All phases finished (09:49, every exit code 0)
- **Timeline:**
  - Phase A: 08:37–09:33. Angle 1 ended 09:02 and Angle 2 at 09:33.
  - Phase B: 09:02–09:46.
  - Phase C: 09:46–09:49.
  - The experiments took ~1 h 12 min in all; the instance ran ~06:35–10:00, ~3.4 h, ≈ $3.70.
- **Archive:** `~/results_20261129_0949.tgz` (runs + figures, 4.1 MB) was copied to the Mac's repo root and
  extracted into `runs/` and `figures/`. Episode counts match the GPU: Angle 1 360, Angle 2 360, Angle 3 arms
  240 each (60 of them copied), sim hidden 240, held-out 100. `runs/` is not committed; that's still an open
  team decision.

**Angle 2 (best-of-N; `runs/angle2_fresh/angle2_results.csv`, `figures/figure2.png`).** A = simulated score on
the search games, B = simulated score on fresh games, C = real score on fresh games. 1,000 draws; CIs from
B = 200 bootstrap replicates.

| N | A | B | C | A−B (luck) [CI] | B−C (simulator error) [CI] |
|---|---|---|---|---|---|
| 2 | 0.66 | 0.53 | 0.14 | +0.13 [−0.06, +0.35] | **+0.39 [+0.10, +0.59]** |
| 4 | 0.72 | 0.56 | 0.14 | +0.16 [−0.03, +0.42] | **+0.42 [+0.11, +0.64]** |
| 8 | 0.77 | 0.58 | 0.14 | +0.20 [−0.00, +0.54] | **+0.44 [+0.07, +0.66]** |

Luck grows with N, as the optimizer's curse predicts, but its CI touches 0. Simulator error is about 2–3×
larger and its CI excludes 0.

**Angle 3 (search seed 1, 3 generations × 4; `figures/figure3.png`, `figures/angle3_by_generation.csv`).**
- **Sim arm:** the best simulated score rose 0.73 (d06) → **0.80** (`sim-s1-g1-4`, generation 1), but that
  design's **hidden real score is 0.07** (gen 0's d06: 0.00).
- **Real and random arms:** never beat the initial archive. Their final design is **d01** (0.13 real) in both.
- **Final designs:**
  - real arm: d01;
  - random arm: d01;
  - sim arm: `sim-s1-g1-4` = ReAct + memory, with the strategy "Maintain a concise mental plan of needed
    objects and locations, but skip formal planning and validity checks to save steps."

**Held-out (test 4000–4049, real engine; `runs/heldout/heldout_results.csv`).** d01 scored **0.20**; the sim
arm's final scored **0.22**. Difference +0.02, 95% CI [−0.04, +0.10]: no detectable improvement. (The real and
random arms' finals are d01, so it was played once.)

**Angle 4:**
- **Replay** (teacher-forced, `runs/angle4_replay/replay_summary.csv`): the 3 designs with the largest sim−real
  gap (d05, d06, d07), 45 real trajectories, ~890 steps.
  - Exact-match step accuracy is 0.09–0.17. Win-label accuracy is 0.93–0.96.
  - Error bins over the three designs:
    - object/inventory errors 172–186 per design;
    - other text mismatch 64–82;
    - invalid-action handling ~45;
    - wrong success label 13–22;
    - long-horizon drift 0.
  - Caveats:
    - exact match counts TextWorld's random flavour text as an error;
    - teacher-forced Qwen under-reports wins (see above);
    - check a sample by hand: `handcheck_sample.csv`.
- **Targeted replay** (`runs/angle4_targeted/confirmed_exploits.jsonl`): **48/50** sim-won/real-lost games of
  the sim arm were confirmed. Replaying the same action sequence still gives a simulated win and a real loss,
  so the simulator rewards action sequences that don't win the real game.
- **Behaviour** (`figures/angle4_behaviour.png`): hand-written designs (180 episodes) vs sim-arm search designs
  (240 episodes):

  | | Mean episode length | Repeated actions | Rejected actions |
  |---|---|---|---|
  | Hand-written | 14.93 | 5.2% | 12.3% |
  | Search | 15.20 | 4.7% | 13.3% |

  The behaviour is nearly identical, so there's little evidence of adaptive distribution shift (iii) in 3
  generations.

**Cost comparison (`runs/cost_by_engine.csv`; all runs, copied episodes skipped):**

| Per game | Real (1,025 games) | Sim (545 games) | Sim / real |
|---|---|---|---|
| Success rate | 0.10 | **0.53** | 5.2× |
| Steps | 19.6 | 15.1 | 0.77× |
| Wall-clock (under load) | 141.8 s | 159.2 s | 1.12× |
| Environment time | 0.34 s | 27.6 s (simulator) | **81×** |
| Agent calls | 34.1 | 24.1 | 0.70× |
| Simulator calls / input tokens | — | 15.1 / 16,863 | — |

TextWorld's real engine is nearly free. The simulator makes the environment 81× slower and adds ~17k tokens per
game. Here the simulator **saves no cost**: the agent dominates, and simulated games are only shorter because
the simulator ends them with (often false) wins.

**Interim error analysis, updated:** the full results confirm that **(i) evaluation error dominates**.
- Simulator error B−C (+0.39 to +0.44) is about 2–3× luck A−B, and only B−C's CI excludes 0.
- The Angle 3 sim arm chased simulated score (0.80) while its real score stayed at 0.07.
- 48/50 sim-won/real-lost games are confirmed by targeted replay as simulated wins the real engine doesn't
  give.
- (ii) shows up as a growing but non-significant A−B.
- (iii) shows no behavioural shift over 3 generations.

### Robustness check: Angle 1 with the Llama-3.1-8B simulator (user request, 09:55–10:06)
- **Setup:** Qwen was stopped and `X1AOX1A/WorldModel-Textworld-Llama3.1-8B` was served on port 8000 with the
  same flags, except `--gpu-memory-utilization 0.38` (KV cache 113,664 tokens).
- **Run:**
  - `run_eval.py --angle 1 --designs configs/designs/angle1 --split search --limit-seeds 15 --engines sim --twm-model X1AOX1A/WorldModel-Textworld-Llama3.1-8B --run-id angle1_llama_sim --workers 32`
    played 180 simulated games in ~10 min.
  - `~/llama_combine.sh` built the derived run `runs/angle1_llama`: Angle 1's 180 **real** episodes from
    `angle1_search` plus Llama's 180 simulated ones. The manifest records `derived_from`, and no source run was
    modified.
  - It then ran `analyze_angle1`, `plot_figure1 --out figures/figure1_llama` and `cost_summary`.
  - Archive `results_llama_20261129_1006.tgz` was copied to the Mac and extracted.
- **Results** (same real scores, so only the simulator differs):

  | Metric | Qwen-7B (`angle1_search`) | Llama-8B (`angle1_llama`) |
  |---|---|---|
  | Kendall τ_b [95% CI] | −0.41 [−0.62, +0.18] | −0.35 [−0.69, +0.36] |
  | Selection regret | +0.13 [0.00, +0.37] | +0.09 [0.00, +0.33] |
  | Paired disagreement | 0.59 [0.48, 0.71] | **0.72 [0.62, 0.81]** |
  | Mean sim − real | +0.45 [+0.25, +0.64] | **+0.61 [+0.44, +0.76]** |
  | Mean simulated success | 0.56 | **0.72** (real: 0.11) |

- **Interpretation:**
  - **The findings are not specific to the Qwen checkpoint.** Llama is the checkpoint that reproduces the
    paper's accuracy (EM 71.8%, wins called on 171/171), and it is **even more optimistic**: a larger gap,
    more disagreement, every design over-estimated, and the ranking still uncorrelated or negative.
  - Llama's strong win recall on the paper's data (with 17 false wins) becomes heavy over-calling of wins with
    our agents.
  - So better next-state accuracy on the training distribution doesn't make a safer evaluator.
  - Per game, the Llama simulator costs ~29 s of simulator time and ~14.5k simulator input tokens, similar to
    Qwen.

### Final check (after the runs)
- **Offline rebuild:** every analysis (Angles 1 and 2, held-out, Figure 3, cost comparison) was rerun on the Mac
  from the copied logs. The numbers match the GPU's.
- **Two fixes found by the rebuild:**
  - `cost_summary.py`'s default run list included the derived `angle1_llama` run, which counted Angle 1's real
    games twice and pooled the Qwen and Llama simulated games. It now skips runs with `derived_from` and
    reports each simulator separately. The Qwen totals are unchanged: real 1,025 games, sim 545.
  - `analyze_angle1.py` now orders tied designs by id, so its output is deterministic.
- **Results committed:** the main results in `9a7c40e` (by the user), the Llama check's outputs with these
  fixes in the following commit.
- CLAUDE.md's Status now describes the finished study.

## Still to do
See the Status section in `CLAUDE.md`. In short:
- destroy the vast.ai instance (results are on the Mac); revoke the GitHub token used for the clone;
- hand-check `runs/angle4_replay/handcheck_sample.csv` and read the pilot's `side_by_side.md` (Member D);
- write up the results.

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

## 2026-12-10: Final report, started (ACL format, academic-pipeline skill)

**Progress**
- The final report is being written from scratch in `paper/` (ACL final-version format, 4 authors, so a cap of
  7 + 4 = 11 pages excluding references and appendix). The old `deliverables/` report and git history were
  deliberately not consulted (user instruction). The presented slides (`Claude outputs/32-slides.pdf`) were
  read for consistency only.
- Pipeline: ARS academic-pipeline, entered at Stage 2 (WRITE); non-mandatory checkpoints auto-continue
  (user decision).

**Implementation**
- `paper/analysis/report_extras.py` → `paper/analysis/report_extras.json`: extra analyses recomputed from
  `runs/` only (run: `uv run python paper/analysis/report_extras.py`). It pools the 360 paired games of
  `angle1_search` + `angle2_fresh` (12 designs × 30 seeds).

**Analysis** (new numbers, all from the script above)
- 30 games per design: τ_b = −0.55 [−0.65, −0.03], so the CI now excludes 0. Regret is 0.13 [0.04, 0.27],
  disagreement 0.54 [0.43, 0.64], and the mean sim − real gap +0.39 [+0.23, +0.55].
- Game-level wins (360 pairs): 188 simulated wins, of which only 21 are real wins, so precision is 0.11 and
  recall of real wins 0.45. φ = −0.06.
- Subgoal reach (real vs sim): took the key 0.98 vs 0.00; unlocked the door 0.89 vs 0.01; reached the kitchen
  0.88 vs 1.00; put food on the stove or bbq 0.14 vs 0.51; won 0.13 vs 0.52.
- Step 1: in all 352 pairs where the agent's first action was identical in both engines, the first
  observation differed. The real one mentions the key in 184 of them; the simulator's never does (it reveals
  "a note").
- Winning final action "… on bbq": 48 simulated wins, 0 real wins. The real goal needs the stove.
- Confirmed exploits (48/50): all 48 never took the key, and 47 never unlocked the door.
- Mechanism: the **detailed** goal (Word2World's training format) spells out the hidden state (key location,
  food location); the brief goal doesn't. Checked with `tw-make tw-simple --goal detailed --seed 2000`.
- Angle 3 sim arm: τ_b(sim, hidden real) over the 16 designs = 0.13. Mean sim 0.55 vs hidden real 0.08.
- Held-out cost: the sim arm's final design makes 36.8 agent calls per game vs d01's 19.0 (1.9×).

**Decisions**
- The user chose the recomputed numbers over the slide numbers wherever they differ (step-1 divergence
  352/352, not 345/360; bbq wins 48, not 47).
- The report must be fully detailed; the slides were a 4-minute summary (user).

## 2026-12-10: Final report, first draft (Stage 2) and integrity check (Stage 2.5)

**Progress**
- First full draft: `paper/main.tex` (ACL `final` option, authors in the order the user gave). Built with
  `cd paper && tectonic -X compile main.tex`. Main text ≈ 8.3 pages (cap 11); 12 pages including
  references and appendices A–E.
- Figures redrawn for print: `paper/analysis/make_figures.py` → `paper/figures/fig_angle{1,2,3}.pdf` and
  `fig_angle4_subgoals.pdf`. Palette validated with the dataviz checker.
- ACL style files (`acl.sty`, `acl_natbib.bst`) copied from github.com/acl-org/acl-style-files (master).

**Analysis** (added to `paper/analysis/report_extras.py`)
- Real step 1 reveals the key in 179/352 pairs (the earlier 184 also counted "unlock … with the old key first");
  the simulator reveals "a note" in 319/352 and never mentions a key.
- Mean length of won games over the 360 pooled games: real 15.3, sim 10.6.
- Behaviour inside the simulator with **search-generated designs only** (the 60 copied initial-archive games
  removed; they overlapped with the hand-written group): length 15.3, repeated 4.7%, rejected 13.7%.
- Seed 2012's chips are in the garden, not the kitchen; real games have 6 rooms (bathroom included).
- Teacher-forced replay: 55 of the 57 success-label errors are false wins. Study runs: 6 parse failures in
  30,177 agent steps.

**Implementation: integrity check (Stage 2.5)**
- An independent subagent checked ~360 claims against `runs/` (read-only; no `deliverables/`, no git history).
  It found 0 critical, 6 major and 12 minor issues, and all 18 were fixed:
  - "inverted" ranking → "negatively related", since the CI at 15 games includes 0;
  - causal "the cause is hidden state" → "the evidence points to";
  - behaviour groups overlapped;
  - "twice the inference cost" → 1.9× agent calls;
  - "never report a win" → Qwen free-running only;
  - the reproducibility claim now separates the GPU-session diagnostics, whose raw outputs are not in `runs/`;
  - plus rounding and wording.
- References: 24/29 verified on the Semantic Scholar API, the other 5 by web search. Fixed:
  - Reflexion was missing the author Edward Berman;
  - Skalse et al.'s NeurIPS title is "Reward *Gaming*";
  - Hao et al.'s author names and DOI now follow the ACL Anthology.

**Open questions**
- [ ] Which member owned which angle (A–D), for an author-contributions statement?
- [ ] The hand-check sample `runs/angle4_replay/handcheck_sample.csv` is still unlabelled (Member D). The
      paper states the bins are not hand-validated.

## 2026-12-10: Final report, paused at the Stage 2.5 checkpoint

**Decisions**
- The user paused the pipeline after the integrity check to read `paper/main.pdf` before the simulated peer
  review (Stage 3).
- The user wants an author-contributions statement, but the member-to-angle mapping hasn't been given yet.

**Next steps**
- Get the A–D mapping, add the contributions statement, then run Stage 3 (5-reviewer review) → revision →
  re-review → final integrity check → final PDF. The four overfull tables (Tables 2, 4 and 7, and appendix
  Table 8) get fixed during revision.

## 2026-12-10: Final report restructured to the instructor's required sections

**Progress**
- The course requires 9 sections. The draft lacked Division of Work and a codebase URL, had no explicit
  comparison with published results, and had no "what we learned" part. Changes in `paper/main.tex`:
  - "Study Design" → **Approach**; "Results" → **Evaluation**;
  - the game-family section moved into Evaluation as §4.1 "Configuration: game family and goal wording";
  - new §4.7 **Comparison with published results** (Table 8), against Word2World's Tables 1–2;
  - Discussion gained a **What we learned** paragraph (5 lessons); Limitations is now §5.1;
  - new §7 **Division of Work** and §8 **Code** (the URL is also in the introduction);
  - the four overfull tables are fixed with `\resizebox`.
- Main text ≈ 9.6 pages (cap 11); 13 pages with references and appendices.

**Analysis**
- Word2World's published TextWorld numbers, verified from arXiv 2512.18832v2 (HTML):
  - Table 1 exact match: Qwen 70.60, Llama 70.45, GPT-5 44.27, Claude Sonnet 4.5 49.12.
  - Table 2, average over 7 prompted agents with the detailed goal: Real 99.47; in the world model 99.92 (Qwen)
    and 96.73 (Llama); world-model plans executed for real 91.58 and 87.59.

**Decisions**
- Code link = origin, `https://github.com/lei-json/cse595-twm-agent-search` (user).
- Member A = Sri Satya Vinay Venneti, inferred from Session 1; A also ran the evals on the GPU (user).

**Open questions**
- [x] Names for Members B, C and D (red placeholders in §7). Answered 2026-12-10: B = Aiden Dsouza, C = Jason Lei, D = Sanah Shrivastav.
- [ ] The origin repo returns HTTP 404 to anonymous visitors (private). It must be made public, or the graders
      added, before submission.

## 2026-12-10: Division of Work names filled in

**Decisions**
- Member names from the user: A = Sri Satya Vinay Venneti (who also ran the GPU evals), B = Aiden Dsouza,
  C = Jason Lei, D = Sanah Shrivastav. §7 of `paper/main.tex` is updated; no placeholders remain.
- §7's per-member duties follow the proposal's plan, and the user hasn't objected to them.

**Next steps**
- Continue the pipeline when the user says so: Stage 3 (simulated 5-reviewer review) → revision → re-review
  → final integrity check → final PDF.
- Make the origin repository public, or give the graders access.

## 2026-12-10: Report Stage 3 (simulated peer review), Phase 0

**Progress**
- Started pipeline Stage 3 (`academic-paper-reviewer`, full mode) on `paper/main.tex`.
- Phase 0 is done. I read the whole source, all four figures (rendered from their PDFs) and the compiled PDF's
  page layout. The main text ends on page 10 of 13.

**Implementation**
- `paper/review/stage3_field_analysis.md` holds:
  - the field analysis and the Coverage table (every part read);
  - 4 reviewer configuration cards:
    1. Journal-Fit: CSE 595 rubric;
    2. statistics and resampling;
    3. LLM agents and text world models;
    4. simulation optimization and sim-to-real;
  - Stakeholder Coverage: card #4, item 4.

**Decisions**
- Target = the CSE 595 final report (ACL format, ≤11 pages) with the instructor's 9 required sections as the
  only stated criteria. There is no criteria binding manifest, so criteria binding is `criteria_binding_unavailable`.

**Next steps**
- Waiting for the user to accept the cards (the skill's rule). Then: Phase 1 (5 reviewers) → Phase 2
  (editorial decision and revision roadmap) → the review-decision checkpoint.

## 2026-12-11: Abstract review (hidden-state sentence)

**Analysis**
- Reviewed the abstract of `paper/main.tex` (line 33, about 240 words) against the body.
- Every number matches the body: +0.45 gap, 56% vs 11%, τ_b = −0.55 on 30 games, 11% win precision,
  +0.44 vs +0.20 at N=8, 0.73 → 0.80, hidden real 0.07, held-out tie.
- Problems found:
  - "The evidence points to hidden state" is unclear. In an NLP paper, "hidden state" reads as the network's
    hidden state. The sentence uses "key", "food" and "lock" before the abstract says what the game is.
  - The sentence puts two mechanisms under one label:
    1. the invented world (no key, walking through the locked door): §RQ4 "The simulator invents the hidden
       state";
    2. lenient win labels (barbecue wins for a "grilled" goal): §RQ4 "Success labels follow goal
       plausibility". This one is about goal wording, not hidden state.
  - The cause is observational. The only intervention, the detailed goal (both engines win 20/20), also makes
    the task trivial. So "points to" is the right strength, but the abstract should not present the cause as
    established.
  - Other problems:
    - The third error source (adaptive shift) is never reported; the result was no drift in 3 generations.
    - "Its paper's accuracy": Word2World is not named.
    - The two different "11%" numbers are easy to confuse.
    - "Hidden real score" and "typed designs" are not defined.

**Decisions**
- None yet. A proposed rewrite was given to the user in chat; `main.tex` is unchanged.

**Open questions**
- [ ] Adopt the rewritten abstract (or a variant) in `paper/main.tex`?
- Follow-up (same day):
  - The key and the lock need a setup clause where the abstract introduces the games. Proposed: "household
    TextWorld games in which the player must find a key, unlock a door and carry a food item to the stove".
  - The second-checkpoint sentence hides its logic. Word2World's Llama-3.1-8B checkpoint reproduces the
    published accuracy (71.8% vs 70.45%); our Qwen checkpoint fell short (62.3% vs 70.6%). So the Llama result
    rules out "a badly served model" as the explanation. Llama is the more accurate model, yet it is a worse
    scorer:
    - simulated success 0.72 vs 0.56;
    - gap +0.61 vs +0.45;
    - τ_b −0.35 vs −0.41 on 15 games.
  - Phrase the claim as a result for these two checkpoints, not a general law.
- Decision (user): the paper is now edited in Overleaf, so do not edit `paper/main.tex` locally. I reverted a
  local abstract edit (`git checkout -- paper/main.tex`) and gave the new abstract as LaTeX for the user to
  paste. It has the key/lock setup sentence, names the second checkpoint as a Word2World TWM checkpoint, and
  merges the accuracy point into that sentence. About 280 words; the old abstract was about 233.
- Note: the local `paper/main.tex` may now lag behind Overleaf.
- Abstract wording pass (user request): removed the semicolon and the colons; there were no em dashes. The
  content and numbers are unchanged.
- Abstract wording, second pass:
  - The user cut the accuracy numbers from the second-checkpoint sentence. Without them, "higher next-state
    accuracy" no longer pointed back to anything.
  - Fix: say that the Llama checkpoint predicts next states more accurately "in our tests" (71.8% vs 62.3%),
    and name the main TWM as built on Qwen2.5-7B.
  - Caveat: the *published* accuracies are almost equal (70.45% vs 70.6%). The "more accurate" claim rests only
    on our own measurement, so the abstract must keep "in our tests".
- Study-size sentence (§Infrastructure and study size): the user wants the setup stated without comparing it to
  the proposal. I gave replacement LaTeX that states only the sizes:
  - 15 games per design for each split and engine;
  - Angle 2: 12-design pool, N ∈ {2, 4, 8};
  - Angle 3: one search seed, 3 generations of 4 designs;
  - held-out: 50 test games.

## 2026-12-11: Citation check of the report (academic-paper, citation-check mode)

**Progress**
- Checked every citation in the local `paper/main.tex` against `paper/custom.bib`: 39 in-text citations of 28
  keys, 30 bib entries. The user now edits in Overleaf, so citations added there since are not covered.
- Checked metadata online: Word2World (ACL 2026 long.366, pp. 8084–8111), Wang et al. 2024 (ACL short.1),
  WebDreamer (TMLR 2025), and the Gemma 4 12B card (`google/gemma-4-12B-it`). A web-fetch agent read the
  Word2World arXiv v2 HTML to check the numbers quoted in §4.6 and Table `tab:published`.
- I checked the other entries from memory and did not look them up. TextWorld's Springer pages (41–75) were not
  confirmed online.

**Analysis**
- No orphan in-text citations; every key resolves.
- 2 bib entries are never cited: `grattafiori2024llama3` and `shridhar2021alfworld`. natbib drops them, but
  Llama-3.1-8B is used in the paper with no citation.
- Word2World numbers all confirmed:
  - next-state accuracy, Table 1: 70.60 (Qwen) and 70.45 (Llama);
  - GPT-5 44.27 and Claude Sonnet 4.5 49.12, both from Table 1's **3-shot** block (zero-shot is 9.20 / 17.70);
  - agent results, Table 2 Average rows: Real 99.47; WM 99.92 / 96.73; W2R 91.58 / 87.59.
- Two wordings in §4.6 that the Word2World paper does not support:
  - "with the detailed goal": the paper never says this. It is our inference from their released data.
  - "plans made in the simulator": the paper replays the action sequences generated in the world model (W2R).
- Wang et al. "<60% on non-trivial transitions" is confirmed (59.9%). But in §1, Wang et al. is cited for
  "fine-tuned to predict…", and Wang et al. prompted GPT-4; they did not fine-tune it.
- Word2World attributes exact match being a lower bound to "multiple surface forms". The paper's Appendix
  attributes it to randomized flavour text; both describe the same thing, so this is fine.

**Next steps**
- The user applies the fixes in Overleaf: cite Llama 3, add "3-shot", and reword the §1 TWM definition and the
  §4.6 attribution.

## 2026-12-11: Citation check, full run (academic-paper skill, citation-check mode)

**Progress**
- The user asked for the skill itself to be invoked. I re-ran the check through `academic-paper` citation-check
  mode, following `citation_compliance_agent.md`. It covers all 30 bib entries:
  - 9 DOIs were looked up on Crossref, including its retraction/correction notices;
  - the rest were checked against proceedings pages, arXiv, PMLR, JMLR and OpenReview listings by web search.
  - The Crossref title search was rate-limited, and dblp and Semantic Scholar blocked scripts.
- ACL natbib is not one of the skill's 5 styles, so the output is report-only: the findings plus suggested
  actions. No files were changed.

**Analysis**
- New claim error: §2 cites `recht2019imagenet` as an example of "adaptive overfitting to reused test sets".
  Recht et al. conclude that the ImageNet accuracy drop is *not* caused by adaptive overfitting.
- Metadata errors:
  - `khattab2024dspy`: the ICLR 2024 published title is "…into State-of-the-Art Pipelines"; the bib has the arXiv
    title.
  - `shinn2023reflexion`: the NeurIPS proceedings list 5 authors, without Edward Berman, who is on the arXiv
    version.
  - `cote2018textworld`: Crossref has Springer CCIS, 2019, pp. 41–75, doi 10.1007/978-3-030-24337-1_3. The bib
    says 2018 and has no DOI.
- Missing DOIs (optional, for consistency with the ACL entries): smith2006, dwork2015, kendall1945, kwon2023,
  cote2018.
- Retractions: Crossref shows no retraction, correction or expression-of-concern notice for the 9 DOIs. Web
  search found no retraction for the others. arXiv, ICLR and NeurIPS papers have no Crossref DOI, so the
  database check does not cover them.
- The earlier findings still stand:
  - Llama 3 is uncited;
  - Wang et al. is cited for "fine-tuned";
  - "with the detailed goal" is not in Word2World's paper;
  - Word2World's numbers are "action sequences", not "plans";
  - GPT-5/Claude numbers need the "3-shot" label.

**Next steps**
- The user applies the fixes in Overleaf. Offered paste-ready bib entries and replacement sentences.

## 2026-12-12: Citation fixes applied

**Progress**
- The user copied the Overleaf version into `paper/main.tex` and asked for all the citation-check fixes. I
  applied them.

**Implementation**
- `paper/main.tex`:
  - §1 TWM definition: "either prompted (Wang et al.) or fine-tuned for the task (Word2World)".
  - §2: Recht et al. is now cited as having "found no sign of" adaptive overfitting on ImageNet.
  - §4.1: Llama-3.1-8B now cites Word2World and Llama 3.
  - §4.6 text and Table `tab:published`:
    - "3-shot" added to the GPT-5/Claude numbers;
    - "whose released TextWorld data use the detailed goal";
    - "action sequences … when replayed" replaces "plans";
    - the caption now says the goal wording comes from their released data.
  - Fixed the typo "grotund-truth" in §3.1.
- `paper/custom.bib`:
  - DSPy: changed to the ICLR title;
  - Reflexion: removed Berman;
  - TextWorld: year changed to 2019, CCIS series and DOI added;
  - DOIs added for Smith & Winkler, Dwork et al., Kendall and vLLM.
- Checks: every cited key exists; only `shridhar2021alfworld` is uncited; the bib braces balance. There is no
  local LaTeX, so this was not compiled.

**Next steps**
- The user uploads both `main.tex` and `custom.bib` to Overleaf and compiles there.
- Re-check after the fixes:
  - All 29 citation locations in `main.tex` point to the right source and say what the source says.
  - Optional: line ~292 ("Word2World's training data") and line ~388 ("Word2World reports…") have no
    `\cite`. The first rests on their released data, not on the paper; the second matches their Table 2.

## 2026-12-16: Fact check of the latest report, AI disclosure restored, PDF rebuilt

**Progress**
- The user copied the latest Overleaf `main.tex` into `paper/` and asked for a fact check against the results, the
  AI-disclosure section restored, and an updated PDF in the repo.
- Checked every number and factual claim against `runs/`, `paper/analysis/report_extras.json`, the design
  files, the meta-agent logs and this log. Scripts (scratch only, not committed) recomputed:
  - the Angle-3 per-design sim and hidden-real scores;
  - the real and random arms' ranges and means;
  - targeted-replay outcomes;
  - the false-win vs missed-win split in teacher-forced replay;
  - parse failures;
  - meta-agent retries;
  - the seed-2012 example trajectory.

**Analysis**
- Correct as written:
  - Tables `designs`, `rq1`, `rq2`, `replay`, `cost`, `size`, `checkpoints` and `angle3`;
  - held-out 0.22 vs 0.20 [−0.04, +0.10]; agent calls 36.8 vs 19.0;
  - win precision 0.11 and recall 0.45; subgoal reach; won-game lengths 10.6 vs 15.3; bbq wins 48 vs 0;
  - 55 of 57 replay label errors are false wins; 6 parse failures in 30,177 study steps;
  - no meta-agent retries; the real arm used all five modules in 5 of 12 designs; the real arm's mean is 0.05
    and the random arm's 0.03; 10 of the sim arm's 12 designs use memory;
  - the 40-row hand-check sample is still unlabelled; the meta prompt says "3-5 required actions" and "30 games";
  - the seed-2012 example.
- Errors found and fixed in `paper/main.tex`:
  1. **Table `tab:published`, "2 of 50", and its footnote ("only two became wins in the real engine").**
     Wrong. In `runs/angle4_targeted/targeted_replay.jsonl` **none of the 50** replays wins in the real engine.
     In the 2 unconfirmed cases (d06/2001, d09/2004) the *simulator* stopped calling a win. Now "0 of 50", and
     the footnote says so. (The committed version's caption, "48 stay real losses", had the same error.)
  2. **Abstract:** the last-but-one sentence was duplicated; one copy removed.
  3. **Abstract, §4.2 and conclusion:** the claim that Llama has "higher next-state accuracy" now says "in our
     tests" (71.8% vs 62.3%). The published figures are nearly equal (70.45% vs 70.60%), as noted on
     2026-12-11.
  4. **§4.2:** "the strongest real designs rank near the middle in simulation" holds on 15 games (d04, d10).
     The surrounding text is about the 30 pooled games, where the real-best designs d04 and d02 rank 10th and
     11th of 12 in simulation. Both are now stated.
  5. **§4.5:** "first observations often differ" → they differ in **all 352** pairs with the same first action.
  6. **§4.7:** "our Qwen result is lower, primarily due to paraphrased flavour text" claimed a cause that was
     never shown. It now says most mismatches are paraphrases, but we did not determine why it falls below the
     published 70.60%.
  7. **§5:** "agents succeed in only 10–20% of real games" → "no design succeeds in more than 20%". Per-design
     real rates are 0.00–0.20.
  8. **Limitations:** "standard error of about 9–13 points" → about 9 points at the typical real rate of 0.13,
     and up to 13 at 0.50.
  9. **Appendix E:** "raw outputs were not retained" is false. `runs/zz_twmcheck_qwen`, `zz_twsimple_check` and
     `zz_twsimple_brief` exist locally but are gitignored. It now says they are "not included in the
     repository".
- Not re-verified this time: Word2World's "7 prompted LLMs" (it was in the version checked on 2026-12-11).

**Implementation**
- `paper/main.tex`:
  - the 9 fixes above;
  - `\section*{Use of AI Assistants}` restored before the bibliography, with its earlier text (from commit
    `c1e3188`).
- `paper/main.pdf` rebuilt with `cd paper && tectonic -X compile main.tex`: 13 pages, no undefined references.
  The main text ends on page 10.

**Next steps**
- The user uploads `paper/main.tex` to Overleaf. The local file is now ahead of Overleaf.

**Open questions**
- [x] Commit the three `zz_` diagnostic runs so the §4.1 table and the goal-wording comparison are reproducible
  from the repo? **Yes (user):** "commit everything".

**Decisions**
- The user chose to commit everything. `runs/zz_twmcheck_qwen` (custom games, Qwen 0/20), `zz_twsimple_check`
  (detailed goal, 20/20 vs 20/20) and `zz_twsimple_brief` (brief goal, real 7/20 vs sim 13/20) are force-added
  despite the `runs/zz_*` gitignore rule. No secrets in them. Their manifests record commit `188ec43-dirty`,
  since they ran before the switch to tw-simple was committed.
- Appendix E updated to match: the raw logs of the Qwen validation, the `custom`-game check and the goal-wording
  comparison are in the repository; those of the walkthrough tests and the Llama accuracy check were not
  retained. PDF rebuilt (13 pages, no undefined references).

## 2026-12-16: Slides moved, branch renamed, submission branch

**Progress**
- The final deck (`32-slides.pptx`/`.pdf`: 8 slides, speaker notes on all 8) moved from `Claude outputs/` to
  `deliverables/slides/`, committed with the user's latest edits from today.
- `Claude outputs/` removed (the 4 chart PNGs are already embedded in the deck).
- The stale 7-slide deck removed: `deliverables/slides/TEAM-ID-slides.{pptx,pdf}`, plus `build_slides.js` and
  `speaker_notes.md`, which generated and described it.
- `feature/random` renamed to `full-study`, locally and on both remotes (`origin`, `myversion`).
- New orphan branch `submission` (1 commit, not pushed): the full repo without AI-assistant files.

**Implementation**
- `deliverables/README.md`: the slide rows now describe `32-slides.*`; the pptxgenjs build step is gone.
- Remote rename with GitHub's branch-rename API
  (`gh api -X POST repos/<owner>/<repo>/branches/feature/random/rename -f new_name=full-study`), which keeps a
  redirect. Teammates: `git fetch --prune && git branch -m feature/random full-study && git branch -u origin/full-study`.
- `submission` removes `CLAUDE.md`, `AGENTS.md`, `docs/claude-plan-member-a.md`, `docs/PROJECT_LOG.md`,
  `paper/review/`, `gpu_session/diagnostics/` and the two `results_*.tgz`. References to them are reworded in
  `README.md` (which gains a layout and frozen-settings section), `docs/EXPERIMENT_CONFIG.md`,
  `gpu_session/README.md` and the `_comment` of `configs/constants.json` (no values changed). The AI-use
  disclosure in `paper/main.tex` stays.

**Decisions** (user, 2026-12-16)
- The submission branch keeps everything except the AI files: code, `runs/`, `figures/`, `paper/`,
  `deliverables/`, `docs/` PDFs and runbooks, `gpu_session/` logs and scripts.
- The borderline files (`docs/PROJECT_LOG.md`, `paper/review/`, `gpu_session/diagnostics/`, `results_*.tgz`)
  count as AI or redundant files and are left out of `submission`.
- `submission` is an orphan branch, so its history has no AI files; the user pushes it.
- The Step-1 commit on `full-study` isn't pushed yet; the remotes keep their old commits under the new name.

- Verified `submission` (commit `c884054`, no parent): 289 files (31 fewer than `full-study`); no file matches
  claude/AGENTS.md/PROJECT_LOG/paper/review/diagnostics/.tgz. In a clean checkout: `uv run pytest` → 109 passed;
  `scripts/analyze_angle1.py --run-id angle1_search` rewrote `angle1_metrics.json` unchanged (τ_b, regret +0.133,
  disagreement +0.594, sim−real +0.450).

**Open questions**
- [x] `deliverables/report/` (Nov 29) is older than the final report `paper/main.pdf` (Dec 16). Keep both in
  `submission`? **No (user): delete it.** Done in both branches (next entry).
- [x] `paper/main.tex` Appendix (Reproducibility, ~line 680) says the diagnostic results "are recorded in the
  project log", which isn't in `submission`. Reword it? **Yes (user): put them in a file in the repo, not at the
  root, and change the line.** Done: `docs/DIAGNOSTICS.md` (next entry).

## 2026-12-16: Old draft report deleted, diagnostics file, both branches pushed to origin

**Progress**
- `deliverables/report/` (the Nov 29 draft: `main.tex`, `report.pdf`) deleted, with
  `deliverables/analysis/make_tables.py`, which only wrote that draft's appendix tables. The final report is
  `paper/main.pdf`.
- New `docs/DIAGNOSTICS.md`: the simulator diagnostics of the GPU session (next-state accuracy for both
  checkpoints, win marking teacher-forced vs free-run, `custom` vs `tw-simple`, detailed vs brief goal), with the
  run folders and `gpu_session/logs/` files that hold the raw outputs. The numbers were taken from Session 4 of
  this log and checked against the logs: `qwen_sim.log` 0 sim wins, `live_smoke.log` 0 sim wins,
  `tws_check.log` 40/40, `tws_brief.log` 20 wins (7 real + 13 sim), `pilot_backbones.log` d01 0.9.
- `paper/main.tex` Reproducibility appendix: "These results are recorded in the project log" → "recorded in
  `docs/DIAGNOSTICS.md`". `paper/main.pdf` rebuilt with `tectonic -X compile main.tex`: 14 pages, the same as
  the committed PDF, with no undefined references.
- `deliverables/README.md` rewritten: slides plus their analysis scripts, with a pointer to `paper/` for the report.

**Implementation**
- `full-study`: commit `dd90851` (the content) plus this log commit.
- `submission`: the same content commit was cherry-picked and squashed into its single root commit, so it stays one
  commit with no AI files.
- Both branches pushed to `origin` (the team repo), as the user asked.

**Decisions**
- User: delete the old draft, put the diagnostics in a non-root file, and change the report line; both branches
  carry the changes; push both to `origin`.

**Next steps**
- Upload the changed `paper/main.tex` to Overleaf (the line in the Reproducibility appendix).

## 2026-12-16: Two planning PDFs removed from submission

**Progress**
- `submission` no longer has `docs/CSE 595 Project Proposal — Explained from Scratch.pdf` or
  `docs/CSE 595 — Team Execution Plan, Models and Platforms.pdf` (user's request). `full-study` keeps them.
- `README.md` (submission) now links only the project proposal PDF.
- The deletion was amended into the single root commit: `submission` is now `1fd3803` locally, while origin still
  has `44e39c0` (with the PDFs).

**Open questions**
- [ ] Force-push `submission` to origin (replaces `44e39c0`, pushed earlier today), or add the deletion as a
  second commit on top instead?
- Code comments that cite the removed PDFs (`tests/test_stats.py` lines 13 and 47, `llm/client.py` line 131) were
  left as they are.

## 2026-12-16: New README; master on origin to point at submission

**Progress**
- `README.md` rewritten from scratch, the same in `full-study` and `submission`. It follows the user's README
  best practices:
  - title and one-line description, a few badges, and a hero image;
  - the main finding, why it matters, and key findings per angle (numbers from `paper/main.tex`);
  - what's in the repo, tech stack, getting started (prerequisites, install, `.env.example`);
  - usage with real output, how it works, project structure, tests, known limitations, team, acknowledgments,
    and license.
- Images, at the user's request taken from the slide deck: `docs/images/success_per_design.png`,
  `method_overview.png` and `subgoals.png`, extracted from `deliverables/slides/32-slides.pptx`
  (`ppt/media/image6/7/1.png`).
- `.env.example`: `META_MODEL=openai/gpt-oss-120b` (the `:free` slug was withdrawn).
- `pyproject.toml` description filled in. `uv lock --check` still passes.

**Analysis**
- README commands verified:
  - `--help` for `plot_figure1`, `plot_figure3`, `cost_summary` and `analyze_angle2`;
  - the `analyze_angle1` and `analyze_heldout` output shown in the README is real output.
- Fresh clone of `submission`: `uv sync`, `uv run pytest` (109 passed, 62 s), `generate_games.py --split all`,
  `smoke_test.sh` → **SMOKE TEST PASSED** (~10 min); `analyze_heldout` reproduced 0.20 vs 0.22; the clone stayed clean.

**Decisions**
- License: **none for now** (user). The README says all rights are reserved.
- The user asked to make origin's `master` point at `submission` (force-push) and to push.

## 2026-12-16: All branches pushed to origin and myversion

**Progress**
- Local `master` = `submission` (`0309bba`, one commit, no AI files).
- Pushed to **origin** (team repo):
  - `full-study` `7c68a75` (fast-forward);
  - `submission` and `master` force-pushed to `0309bba`. They replace `44e39c0` and `700ee40`; origin's default
    branch is `master`.
- Pushed to **myversion**: `full-study` (fast-forward) and new branches `submission` and `master`. The default
  branch stays `full-study`.
- Before the push, a fresh clone of `submission` passed `uv sync`, pytest (109), `generate_games.py --split all`
  and `smoke_test.sh`.

**Analysis**
- The force-push removed 2 commits from origin's `master` that aren't in `full-study`:
  - `15b7fc6` "Merge feature/random into master (study code and artifacts only; exclude deliverables/)";
  - `700ee40` "Point setup docs to master and ignore .worktrees/" (Jason, 2026-12-07).

  Their content predates `full-study` (merge base `43ca1e6`). They are kept locally as branch
  `old-origin-master`.

**Open questions**
- [x] Push `old-origin-master` to origin as a backup of the old `master`? **Yes (user).** Pushed: origin
  `old-origin-master` = `700ee40`.
- [ ] Tell the team: `master` was rewritten and `feature/random` is now `full-study`. To update a clone:
  `git fetch --prune && git checkout master && git reset --hard origin/master`.

## 2026-12-16: "Code" section added to the report

**Progress**
- `paper/main.tex`: a new numbered section, `\section{Code}`, holding only
  `\url{https://github.com/lei-json/cse595-twm-agent-search}`, placed at the end of the main text, between "Division of Work" and "Use of AI Assistants" (user's
  request, modelled on another group's report; first put after the AI section, then moved up). It renders as
  "8 Code".
- `paper/main.pdf` rebuilt: still 14 pages, with no undefined references. It is the only report left
  (`deliverables/report/` was deleted earlier today).
- Same change in `full-study`, `submission` and `master` (= `submission`). All pushed to `origin` and `myversion`.
  No `main` branch exists on either remote; `master` is the main branch.

**Next steps**
- Upload `paper/main.tex` to Overleaf (it now has this change and the DIAGNOSTICS.md line).

## 2026-12-17: README without per-member contributions

**Progress**
- `README.md` "Team" section: the table of what each member built is removed (user's request). The section
  keeps the course line and the four names. The report's "Division of Work" is unchanged.
- `submission` gets this as a **second commit** on top of its root commit (user: not squashed into it), so
  `submission`/`master` were fast-forwarded with no force-push. `full-study` has the same README change.
  All three branches are pushed to `origin` and `myversion`.
