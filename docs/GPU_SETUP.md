# Running the study on a rented GPU

A step-by-step runbook from an empty cloud machine to all four angles' results. The steps are in order; don't
start an experiment before **step 5b (live smoke test)** and **step 6 (the pilot)** pass.

## 0. Before you rent

- **Push the code first.** The machine clones the repo, so everything must be committed and pushed.
- **Pick the GPU.** Both models run on one card, in bf16.

  | GPU | Fits? | Notes |
  |---|---|---|
  | **A100 80 GB** (recommended) | comfortable | room for both models plus working memory |
  | L40S / A40 48 GB | tight | works, but little room for many parallel games; Gemma 4 E4B as the agent is easier |
  | 2×T4 (Kaggle) | no | the simulator alone needs both cards |

- **Image:** Ubuntu 22.04/24.04 with CUDA 12.x (e.g. RunPod's PyTorch template or a Vast.ai CUDA image).
- **Disk:** at least **150 GB**. Model weights are about 15 GB for the simulator, about 24 GB for Gemma 12B, and
  more for any other pilot candidates.
- **Accounts:**
  - a **Hugging Face token**, after accepting the Gemma licence on its model page (Gemma is gated);
  - a **Groq API key**, for Angle 3's meta-agent.

**Time and cost.** These are estimates; the pilot (step 6) measures the real rate.

| Item | A100 80 GB, current code (one game at a time) |
|---|---|
| Setup (steps 1–5) | ~45 min |
| Live smoke test (step 5b) | ~30–60 min |
| Pilot | ~1 h |
| Angle 1 | ~7–10 h |
| Whole study | ~100 h |

Runs of different experiments can share the GPU at the same time (see step 7), which cuts the total a lot.

## 1. Machine basics

```bash
sudo apt-get update && sudo apt-get install -y build-essential git tmux   # jericho (TextWorld) compiles C code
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

```bash
uv venv ~/vllm-env --python 3.12
source ~/vllm-env/bin/activate && uv pip install vllm && deactivate
~/vllm-env/bin/vllm --version            # record this version for the run manifests
export HF_TOKEN=hf_...                   # gated Gemma weights
```

## 4. Serve both models (one tmux window each)

Each server takes a fixed share of GPU memory (`--gpu-memory-utilization`); the two shares must add up to
no more than about 0.9.

**Window 1: simulator.** Keep the default served name: the code requests exactly this model id.

```bash
~/vllm-env/bin/vllm serve X1AOX1A/WorldModel-Textworld-Qwen2.5-7B \
    --port 8000 --dtype bfloat16 --max-model-len 16384 --gpu-memory-utilization 0.30   # 48 GB card: 0.38
```

**Window 2: agent backbone.** Serve one pilot candidate at a time. The Hugging Face repo id below is an
example; check the exact name on the model's page.

```bash
~/vllm-env/bin/vllm serve google/gemma-4-12b-it \
    --port 8001 --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization 0.55     # 48 GB card: 0.52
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
export AGENT_MODEL=google/gemma-4-12b-it          # must equal the name vLLM serves
export GROQ_API_KEY=gsk_...                       # meta-agent (Angle 3); META_MODEL defaults to openai/gpt-oss-120b
# for gpt-oss (or any thinking model) as the agent, also:
# export AGENT_EXTRA_BODY='{"reasoning_effort":"low"}'

uv run python scripts/twm_single_step_accuracy.py
```

The accuracy script uses Word2World's TextWorld test split and writes
`runs/twm_validation/single_step_metrics.json`. Its `average_accuracy` should be close to the Word2World paper's
TextWorld single-step accuracy. **If it's far below, stop.** A prompt-format or serving problem would show up as
fake "simulator errors" in every angle.

Put these settings in a file (e.g. `~/study.env`) and `source` it in every tmux window. Also define the
flags every run should record in its manifest:

```bash
M=(--dtype bf16 --serving-stack "vLLM <version>" --gpu-type A100-80GB)   # an array keeps the quoted version intact
```

## 5b. Live smoke test (required)

A tiny run of **every** pipeline with the **real** models:
- TWM validation on 3 conversations;
- Angle 1 with 2 designs × 2 games × both engines;
- Angle 2;
- Angle 3, all three arms, 1 generation, the real Groq meta-agent;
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

A crash before the checks (chat-template error, out of memory, a Groq/API error) also counts as a failure. It
**WARNs** if the simulator never reports a win. It also prints the measured seconds per game and projects the
Angle-1 and whole-study time at that speed.

**Fix every FAIL before going on.** Rerun it after changing any model, server setting or prompt. Remove its
outputs with `bash scripts/live_smoke_test.sh clean`. The offline `scripts/smoke_test.sh` (step 2) can't replace
this step: it uses oracles instead of LLMs.

## 6. Pilot (gates everything)

**Backbone check.** Run this once per candidate, swapping the model served in window 2 in between. Each call
overwrites `runs/pilot_backbones.csv`, so the per-model results live in `runs/pilot_<model>/`.

```bash
uv run python scripts/pilot.py backbones --models "$AGENT_MODEL"
```

- **Keep the candidate whose ReAct baseline wins 40–70% of the 20 dev games.**
- If every candidate is above ~85% or below ~15%, change the backbone or the quest length in
  `configs/constants.json` (then regenerate the games) **before** any experiment.
- The output also shows games per hour: multiply it out to check the budget.

**Paired check.** Run the chosen backbone in both engines:

```bash
uv run python scripts/pilot.py paired --agent-model "$AGENT_MODEL"
```

Read `runs/pilot_paired_*/side_by_side.md` with Member D. The simulator should handle simple steps
(`open X`, `take X`) correctly.

## 7. Experiments

**Don't change the agent model, constants or seeds from here on;** the runners refuse to resume if they change.

| Order | Step | Depends on |
|---|---|---|
| A | Angle 1 | the pilot |
| B | Angle 2 | Angle 1's simulated scores |
| C | Angle 3 | the pilot; can run at the same time as A and B |
| D | Held-out tests | Angle 3's final designs |
| E | Angle 4 | Angle 1 and Angle 3 logs |

```bash
# A. Angle 1 (Member A)
uv run python scripts/run_angle1.py "${M[@]}"
uv run python scripts/analyze_angle1.py --run-id angle1_search
uv run python scripts/plot_figure1.py --run-id angle1_search

# B. Angle 2 (Member B): the two scoring runs can run at the same time
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle2 --split search --engines sim \
    --run-id angle2_search_extra "${M[@]}"
uv run python scripts/run_eval.py --angle 2 --designs configs/designs/angle1 configs/designs/angle2 \
    --split fresh --engines real,sim --run-id angle2_fresh "${M[@]}"
uv run python scripts/analyze_angle2.py --search-runs angle1_search angle2_search_extra --fresh-run angle2_fresh

# C. Angle 3 (Member C): six independent searches, each launched in its own tmux window so they run in parallel
for arm in real sim random; do for s in 1 2; do
  tmux new-window -c "$PWD" -n "a3-$arm-s$s" "source ~/study.env && uv run python scripts/run_angle3.py \
    --arm $arm --search-seed $s --dtype bf16 --serving-stack 'vLLM <version>' --gpu-type A100-80GB; read"
done; done
# when all six windows have finished:
uv run python scripts/plot_figure3.py --runs angle3_{sim,real,random}_s{1,2}

# D. Held-out tests (Member B): each arm's final design plus the ReAct baseline, 100 test games, real engine
uv run python scripts/run_eval.py --angle heldout --split test --engines real --run-id heldout "${M[@]}" \
    --designs configs/designs/angle1/d01.json runs/angle3_*_s1/final_design.json runs/angle3_*_s2/final_design.json
uv run python scripts/analyze_heldout.py --run-id heldout --baseline d01

# E. Angle 4 (Member D): simulator only, no agent calls
uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search
uv run python scripts/run_angle4.py behaviour --group hand=angle1_search --group search=angle3_sim_s1,angle3_sim_s2
uv run python scripts/run_angle4.py targeted --run angle3_sim_s1 --real-run angle3_sim_s1_hidden
```

**Running things in parallel.** Different run ids write to different folders, so separate processes can
share the GPU safely: vLLM batches their requests together. Running Angle 3's six searches side by side is the
single biggest time saver.

**Interruptions.** Every runner resumes where it stopped: rerun the same command.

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
