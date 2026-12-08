# Running the study on a rented GPU

A step-by-step runbook from an empty cloud machine to all four angles' results. The steps are in order; don't
start an experiment before **step 5b (live smoke test)** and **step 6 (the pilot)** pass.

## 0. Before you rent

- **Push the code first.** The machine clones the repo, so everything must be committed and pushed.
- **Pick the GPU.** Both models run on one card, in bf16.

  | GPU | Fits? | Notes |
  |---|---|---|
  | **A100 80 GB** (the plan is sized for it) | comfortable | the agreed study ([EXPERIMENT_CONFIG.md](EXPERIMENT_CONFIG.md)) fits in ~2.6–2.8 h |
  | H100 80 GB | comfortable | same memory, about twice as fast: ~1.8–2 h for the same study |
  | L40S / A40 48 GB | tight | works, but little room for many parallel games; Gemma 4 E4B as the agent is easier |
  | 2×T4 (Kaggle) | no | the simulator alone needs both cards |

- **Image:** Ubuntu 22.04/24.04 with a recent NVIDIA driver. On **vast.ai**, pick a plain CUDA or PyTorch
  template in **SSH** mode. No open ports are needed: both servers run on `localhost`.
- **vast.ai search filters:**
  - GPU: **A100 80 GB** (SXM4 or PCIe);
  - **Max CUDA ≥ 13.0**: vLLM 0.34.0 (step 3) uses torch built for CUDA 13.0;
  - reliability ≥ 99%;
  - download speed ≥ 500 Mbps (~40 GB of weights).
- **Disk: 120 GB recommended; 90 GB works if only one agent model is downloaded.** vast.ai can't grow the
  disk of a running instance, so choose it when renting. Rough budget:

  | Item | Size |
  |---|---|
  | Simulator weights | ~15 GB |
  | Gemma 4 12B weights | ~23 GB |
  | vLLM environment (torch + CUDA libraries) | ~10–12 GB |
  | Project environment, games, runs | ~3 GB |
  | OS image | ~10 GB |
  | **Total** | **~60–65 GB** |
  | gpt-oss-20b weights, only if the pilot needs the alternative | +13 GB |

- **Accounts:**
  - a **Hugging Face token** (read access), after accepting the Gemma licence on the
    [google/gemma-4-12B-it](https://huggingface.co/google/gemma-4-12B-it) page (Gemma is gated);
  - an **OpenRouter API key with a little credit** for Angle 3's meta-agent: `openai/gpt-oss-120b` (paid; the
    `:free` variant was withdrawn and returns 404 "unavailable for free"). It costs ~$0.00001 per call, so the
    study's ≤~40 meta-agent calls cost well under $0.10.
- **On the clock:** vast.ai bills storage even while an instance is stopped. **Destroy** it after step 8.

**Time and cost.** These are estimates for the agreed study, **v2 in [EXPERIMENT_CONFIG.md](EXPERIMENT_CONFIG.md)**:
~1,410 games, with `--workers` keeping ~48 games in flight. Angle 1's progress lines give the measured rate.

| Item | A100 80 GB (~800 games/h) | H100 80 GB (~1,600 games/h) |
|---|---|---|
| Setup (steps 1–5) | ~45 min | ~45 min |
| Live smoke test (step 5b) | ~10–15 min | ~10 min |
| Pilot | ~10 min | ~5–10 min |
| Phase A: Angle 1 + Angle 2 (720 games) | ~55 min | ~30 min |
| Phase B: Angle 3, real + sim arms (540 games) | ~40 min | ~20–25 min |
| Phase C: held-out (≤150 games) + Angle 4 | ~10–15 min | ~10 min |
| **Total** | **~2.6–2.8 h (~$7)** | **~1.8–2 h (~$8)** |

With many games in flight, the GPU itself is the limit: every game is ~12 steps × ~2 agent calls of ~1,100
prompt tokens and ~100 output tokens, plus a simulator call per simulated step. That's why more workers stop
helping beyond ~48–64 games in flight. Earlier, larger plans (archived in EXPERIMENT_CONFIG.md, not to be
followed) needed ~6.5–7 h (v1) and ~12–16 h (v0, the proposal's full size) on an A100.

## 1. Machine basics

```bash
apt-get update && apt-get install -y build-essential git tmux   # jericho (TextWorld) compiles C code; prefix sudo if not root (vast.ai: root)
curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.bashrc
nvidia-smi                                                               # confirm the GPU and driver
```

Do everything inside `tmux` (`tmux new -s main`). The runs take hours, and an SSH drop would kill them.

## 2. Code and project environment

```bash
git clone https://github.com/srisatyavinay/my-nlp-version.git cse595 && cd cse595
git checkout feature/random
uv sync                       # uv downloads its own Python 3.13 plus TextWorld, openai, scipy, ...
uv run pytest -q              # ~100 tests should pass
bash scripts/smoke_test.sh && bash scripts/smoke_test.sh clean   # every pipeline offline, ~7 min
uv run python scripts/generate_games.py --split all --jobs 16    # 180 games, a minute or two
```

For a private repo, clone with a GitHub token (`https://<token>@github.com/...`) or run `gh auth login` first.

## 3. vLLM, in its own environment

vLLM pins its own torch/CUDA stack, so keep it out of the project's environment.

**Stable vLLM 0.34.0 (PyPI, 2026-11-16) serves both models**, Gemma 4 12B (`Gemma4UnifiedForConditionalGeneration`)
and the simulator (Qwen2.5); no nightly build is needed. This was tested on a vast.ai A100-SXM4-80GB (driver 595,
CUDA 13.2) on 2026-11-29. vLLM 0.34.0 uses torch 2.14 built for **CUDA 13.0**, so the host driver must support
CUDA ≥ 13.0.

```bash
export HF_TOKEN=hf_...                   # gated Gemma weights; put it in ~/study.env too
# Window "dl": download both models while vLLM installs (they're cached for `vllm serve`)
uvx --from huggingface_hub hf download X1AOX1A/WorldModel-Textworld-Qwen2.5-7B
uvx --from huggingface_hub hf download google/gemma-4-12B-it
# Window "main": stable vLLM, plus the CUDA-13.0 build of torchaudio (vLLM pins torchaudio 2.11.0; PyPI's
# default build of it can mismatch torch's CUDA and crash vLLM at import)
uv venv ~/vllm-env --python 3.12
uv pip install --python ~/vllm-env/bin/python vllm==0.34.0
uv pip install --python ~/vllm-env/bin/python --no-deps --reinstall-package torchaudio \
    torchaudio==2.11.0+cu130 --index-url https://download.pytorch.org/whl/cu130
~/vllm-env/bin/vllm --version            # 0.34.0; record it for the run manifests (--serving-stack)
```

- **"PyTorch and TorchAudio were compiled with different CUDA versions"**: run the torchaudio line above. We hit
  this on the first run, after installing from the nightly cu129 index, which left torch on cu130 and torchaudio on
  cu129.
- vast.ai's base image sets `HF_HOME=/workspace/.hf_home`, so the weights are cached there, not in `~/.cache`.

## 4. Serve both models (one tmux window each)

Each server takes a fixed share of GPU memory (`--gpu-memory-utilization`); the two shares must add up to
no more than about 0.9.

**Window 1: simulator.** Keep the default served name: the code requests exactly this model id.

```bash
~/vllm-env/bin/vllm serve X1AOX1A/WorldModel-Textworld-Qwen2.5-7B \
    --port 8000 --dtype bfloat16 --max-model-len 16384 --gpu-memory-utilization 0.30   # 48 GB card: 0.38
```

**Window 2: agent backbone.** Serve one pilot candidate at a time. Gemma 4 12B (`google/gemma-4-12B-it`;
the capital **B** matters) is the default. It's text-only, takes a system role, and **doesn't think unless asked**,
which is what the agent needs. Don't add `--reasoning-parser`.

```bash
~/vllm-env/bin/vllm serve google/gemma-4-12B-it \
    --port 8001 --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization 0.55     # 48 GB card: 0.52
```

Only if the pilot rejects Gemma (step 6), try the alternative. Delete Gemma's weights first if the disk is
90 GB (`rm -rf ~/.cache/huggingface/hub/models--google--gemma-4-12B-it`):

```bash
~/vllm-env/bin/vllm serve openai/gpt-oss-20b --port 8001 --max-model-len 8192 --gpu-memory-utilization 0.55
# and set AGENT_MODEL=openai/gpt-oss-20b, AGENT_EXTRA_BODY='{"reasoning_effort":"low"}' in ~/study.env
```

**Check both are up:**

```bash
curl -s localhost:8000/v1/models && curl -s localhost:8001/v1/models
```

**If a server runs out of memory:** lower its `--max-model-len` first, then its memory share.

## 5. Point the code at the servers, then validate the simulator

```bash
export TWM_BASE_URL=http://localhost:8000/v1
export AGENT_BASE_URL=http://localhost:8001/v1
export AGENT_MODEL=google/gemma-4-12B-it          # must equal the name vLLM serves
# meta-agent (Angle 3): OpenRouter, paid (a few cents for the whole study)
export META_BASE_URL=https://openrouter.ai/api/v1
export META_API_KEY=sk-or-...
export META_MODEL=openai/gpt-oss-120b              # the same model for every arm; see EXPERIMENT_CONFIG.md
export META_EXTRA_BODY='{"reasoning": {"effort": "low"}}'   # gpt-oss reasons first; keep it short
# for gpt-oss (or any thinking model) as the AGENT, also:
# export AGENT_EXTRA_BODY='{"reasoning_effort":"low"}'

# one meta-agent call, and the key's credit:
curl -s $META_BASE_URL/chat/completions -H "Authorization: Bearer $META_API_KEY" -H "Content-Type: application/json" \
  -d "{\"model\": \"$META_MODEL\", \"messages\": [{\"role\": \"user\", \"content\": \"Reply with OK\"}]}" | head -c 600; echo
curl -s $META_BASE_URL/key -H "Authorization: Bearer $META_API_KEY"; echo

uv run python scripts/twm_single_step_accuracy.py
```

The accuracy script uses Word2World's TextWorld test split and writes
`runs/twm_validation/single_step_metrics.json`. Its `average_accuracy` should be close to the Word2World paper's
TextWorld single-step accuracy. **If it's far below, stop.** A prompt-format or serving problem would show up as
fake "simulator errors" in every angle.

Put these settings in a file (e.g. `~/study.env`) and `source` it in every tmux window. Also define the
flags every run should record in its manifest:

```bash
M=(--dtype bf16 --serving-stack "vLLM <version>" --gpu-type A100-80GB)   # your card; an array keeps the quoted version intact
```

## 5b. Live smoke test (required)

A tiny run of **every** pipeline with the **real** models:
- TWM validation on 3 conversations;
- Angle 1 with 2 designs × 2 games × both engines;
- Angle 2;
- Angle 3, all three arms, 1 generation, the real OpenRouter meta-agent;
- held-out;
- Angle 4.

It's about 70 short games, and it ends with automatic checks.

```bash
bash scripts/live_smoke_test.sh        # needs the env vars from step 5; ends with PASS/FAIL lines
```

It **FAILs** on:
- empty agent replies (a thinking model: set `AGENT_EXTRA_BODY`);
- more than 20% unparseable agent replies;
- empty simulator answers;
- missing final designs.

A crash before the checks (chat-template error, out of memory, an OpenRouter/API error) also counts as a failure. It
**WARNs** if the simulator never reports a win. It also prints the measured seconds per game and projects the
Angle-1 and whole-study time at that speed.

**Fix every FAIL before going on.** Rerun it after changing any model, server setting or prompt. Remove its
outputs with `bash scripts/live_smoke_test.sh clean`. The offline `scripts/smoke_test.sh` (step 2) can't replace
this step: it uses oracles instead of LLMs.

## 6. Pilot (gates everything)

**Backbone check.** Run this once per candidate, swapping the model served in window 2 in between. Each call
overwrites `runs/pilot_backbones.csv`, so the per-model results live in `runs/pilot_<model>/`.

```bash
uv run python scripts/pilot.py backbones --models "$AGENT_MODEL" --workers 20
```

`--workers 20` plays all 20 games at once, so the pilot finishes sooner (see "How many workers" in step 7).

- **Keep the candidate whose ReAct baseline wins 40–70% of the 20 dev games.**
- If every candidate is above ~85% or below ~15%, change the backbone or the goal setting (`tw_make.goal`: brief / detailed) in
  `configs/constants.json` (then regenerate the games) **before** any experiment.
- The output also shows `games_per_hour`: the throughput of that session at its `--workers`. 20 games
  can't fill the GPU, so for the real budget start Angle 1 with its planned `--workers` and read the
  `games/h` and `ETA` at the end of its progress lines after ~15 minutes.

**Paired check.** Run the chosen backbone in both engines:

```bash
uv run python scripts/pilot.py paired --agent-model "$AGENT_MODEL" --workers 10
```

Read `runs/pilot_paired_*/side_by_side.md` with Member D. The simulator should handle simple steps
(`open X`, `take X`) correctly.

## 7. Experiments

**Don't change the agent model, constants or seeds from here on;** the runners refuse to resume if they change.

**Study size: v2 in [EXPERIMENT_CONFIG.md](EXPERIMENT_CONFIG.md)** (agreed to fit in under 3 h on one A100).
Every number below, including each run's `--workers`, comes from that file; if the two disagree, that file
wins, and its archived plans are not to be followed. In short:
- 15 games per design on the search and fresh splits;
- Angle 2's pool is d01–d12;
- Angle 3 runs search seed 1 only, with the real and sim arms and 3 generations;
- the held-out tests use 50 test games.

The seed file and constants are unchanged.

| Order | Step | Games | Depends on |
|---|---|---|---|
| A | Angle 1 | 360 | the pilot |
| A | Angle 2, at the same time as Angle 1 | 360 | the pilot (its analysis reads Angle 1's simulated scores) |
| B | Angle 3, real + sim arms | 540 | Angle 1: its initial archive (d01, d03, d06, d09) is copied from Angle 1 |
| C | Held-out tests | ≤150 | Angle 3's final designs |
| — | Angle 4 | simulator only | replay: Angle 1 (run it during B); behaviour and targeted: Angle 3 |

**How many workers.** `--workers N` plays N games of one run at the same time (threads); vLLM batches
their requests. The code's outcomes don't depend on N: each game is independent and starts from a fresh agent
and environment (tested with oracles). One caveat: vLLM's temperature-0 decoding isn't batch-invariant, so a
rare token can come out differently under different load. That already holds whenever several processes share
a server, and it affects both engines alike, so it adds no bias to sim-vs-real comparisons. What matters is the
**total number of games in flight across every process sharing the GPU: aim for about 48** on an 80 GB card.
- Fewer than ~32 leaves the GPU partly idle.
- Beyond ~64 the agent server's KV cache fills up: vLLM queues the extra requests, so games/h stops rising.
  The vLLM log line `GPU KV cache usage` near 100% with requests `Waiting` means you're past that point.
- The Angle-3 **sim** arm counts twice: its hidden real-engine games run next to its simulated ones.

| Phase | Runs at the same time | `--workers` | Games in flight | A100 (est.) |
|---|---|---|---|---|
| A | Angle 1 + Angle 2 | 32 + 16 | 48 | ~55 min |
| B | Angle 3 real + sim arms; Angle-4 replay | 16 + 16; 8 | 16 + 32 (+8) | ~40 min |
| C | held-out; Angle-4 behaviour + targeted | 48; 8 | ≤48 (+8) | ~10–15 min |

**Check the budget early.** About 15 minutes into phase A, read the `games/h` and `ETA` at the end of Angle 1's
progress lines. The plan assumes ~800 games/h on an A100. Then follow the fallbacks in
[EXPERIMENT_CONFIG.md](EXPERIMENT_CONFIG.md):
- at **≥ 900 games/h**, you may add the random arm back;
- if it's **clearly below 800**, use `--generations 2` for both Angle-3 arms.

```bash
S=(--limit-seeds 15)   # 15 games per design on the search and fresh splits (EXPERIMENT_CONFIG.md v2)

# Phase A, in two windows at the same time
# A1. Angle 1 (Member A)
uv run python scripts/run_angle1.py "${M[@]}" "${S[@]}" --workers 32
uv run python scripts/analyze_angle1.py --run-id angle1_search
uv run python scripts/plot_figure1.py --run-id angle1_search
# A2. Angle 2 (Member B): pool = d01–d12, fresh games in both engines (their search scores come from Angle 1)
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 --split fresh --engines real,sim \
    --run-id angle2_fresh "${M[@]}" "${S[@]}" --workers 16
uv run python scripts/analyze_angle2.py --search-runs angle1_search --fresh-run angle2_fresh --Ns 2 4 8

# Phase B, after Angle 1 has finished
# B1. Angle 3 (Member C): search seed 1, real, sim and random arms, 3 generations; initial archive copied from Angle 1
#     (the random arm runs with --workers 8 instead of 16)
for arm in real sim random; do
  tmux new-window -c "$PWD" -n "a3-$arm" "source ~/study.env && uv run python scripts/run_angle3.py \
    --arm $arm --search-seed 1 --generations 3 --limit-seeds 15 --reuse-initial-from angle1_search --workers 16 \
    --dtype bf16 --serving-stack 'vLLM <version>' --gpu-type A100-80GB; read"
done
# B2. Angle 4 replay (Member D; simulator only)
uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search --workers 8
# when both Angle-3 windows have finished:
uv run python scripts/plot_figure3.py --runs angle3_sim_s1 angle3_real_s1 angle3_random_s1

# Phase C
# C1. Held-out tests (Member B): d01 + both final designs, 50 test games, real engine
uv run python scripts/run_eval.py --angle heldout --split test --limit-seeds 50 --engines real --run-id heldout \
    "${M[@]}" --workers 48 \
    --designs configs/designs/angle1/d01.json runs/angle3_real_s1/final_design.json runs/angle3_sim_s1/final_design.json
uv run python scripts/analyze_heldout.py --run-id heldout --baseline d01
# Cost comparison (proposal): sim vs real calls, tokens, wall-clock per game, over every run
uv run python scripts/cost_summary.py
# C2. Angle 4 (Member D), next to the held-out tests
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1
uv run python scripts/run_angle4.py targeted --run angle3_sim_s1 --real-run angle3_sim_s1_hidden --workers 8
```

**Running things in parallel.** Different run ids write to different folders, so separate processes can
share the GPU safely, and `--workers` adds parallel games inside each process.

**Interruptions.** Every runner resumes where it stopped: rerun the same command (with any `--workers`).
On Ctrl-C or an error, every game in flight stops after its current step; their partial steps stay in
`steps.jsonl` without an episode record (analysis drops them) and are replayed on resume.

**Held-out note.** If two final designs are identical (e.g. two arms both end on `d03`), the runner evaluates the
design once. Each arm's choice is still in its `final_design.json`.

## 8. Before you release the machine

```bash
tar czf results_$(date +%Y%m%d).tgz runs figures      # logs + figures; everything else can be regenerated
```

Copy the archive to your laptop (`scp`, `rsync`, or `runpodctl send`) and check it opens. Then **stop or
terminate the instance**: idle GPUs still bill.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Agent replies are empty; every action is `look` | a reasoning model spends its tokens thinking | `AGENT_EXTRA_BODY='{"reasoning_effort":"low"}'` (or `"none"`) |
| Many `parse_failed` steps | model ignores the `Action:` format or gets cut off | check `agent_raw_output` in `steps.jsonl`; try another backbone in the pilot |
| HTTP 400 "System role not supported" | the agent model's chat template has no system role | ask for the small change that merges the system prompt into the user message |
| Simulator context-length errors late in games | `--max-model-len` too small | raise it (Word2World trained with 12,288 tokens) |
| `refusing to resume ... frozen fields changed` | a model name, constant or seed file differs from the first run | restore the original setting, or start a new `--run-id` |
| CUDA out of memory at server start | memory shares too large for the card | lower `--gpu-memory-utilization` / `--max-model-len` |
| vLLM: `Gemma4Unified...` architecture not supported | vLLM older than 0.34.0 | reinstall per step 3 (`vllm==0.34.0`) |
| vLLM: CUDA driver too old / `torch.cuda.is_available()` False | host driver below CUDA 13.0 | rent a host with Max CUDA ≥ 13.0 |
| OpenRouter 404 "No endpoints found matching your data policy" | free endpoints not allowed for the key | Settings → Privacy → allow free endpoints |
| OpenRouter 404 "unavailable for free" | a `:free` slug that was withdrawn | use the paid slug `openai/gpt-oss-120b` |
| OpenRouter 402 / 429 | no credit left, or rate limited | add credit; the client already retries short bursts |
| OpenRouter: model not found | the `:free` model left the free list | choose another large free model, record it in EXPERIMENT_CONFIG.md, use it for both arms |
| games/h stops rising when you add workers | too many games in flight: the KV cache is full and vLLM queues requests | keep the total near 48; check `GPU KV cache usage` in the vLLM log |
| Connection errors only at high `--workers` | the server or the open-file limit is overwhelmed | `ulimit -n 65536` in every window; lower the workers |
