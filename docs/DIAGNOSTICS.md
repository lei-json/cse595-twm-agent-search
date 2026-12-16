# Simulator diagnostics (GPU session, 2026-11-29)

These checks ran before the main experiments, on a vast.ai A100-SXM4-80GB. They decided the game family and goal
wording used in the study. The report cites them in §4.1 (Tables "goal" and "published") and Appendix A
("Simulator Validation Details"). Agent: Gemma 4 12B with design `d01` (ReAct baseline). Simulators: the two released
Word2World TextWorld checkpoints, `X1AOX1A/WorldModel-Textworld-Qwen2.5-7B` (used in the study) and
`X1AOX1A/WorldModel-Textworld-Llama3.1-8B` (robustness check), served with vLLM and the same flags.

## 1. Next-state accuracy on Word2World's test split
`uv run python scripts/twm_single_step_accuracy.py` on `textworld_test_173` (173 conversations, 1,993 prefix
predictions), exact match after stripping whitespace.

| Checkpoint | Exact match (ours) | Published |
|---|---|---|
| Qwen2.5-7B | 62.3% | 70.60% |
| Llama-3.1-8B | 71.8% | 70.45% |

- Qwen by step: 0.97–0.99 at steps 1–2, 0.91 at step 4, 0.39–0.53 at steps 5–9.
- Mismatches inspected on 40 conversations. Most are paraphrases of TextWorld's randomized room text ("You find
  yourself in a living room" vs "Well I'll be, you are in the place we're calling the living room"). Some are
  real errors: the winning command "put milk on stove" answered with "That's not a verb I recognise".
- We did not determine why the Qwen result is below the published figure.

## 2. Win marking (`[SUCCESS]`) by checkpoint
Teacher-forced = the simulator sees the real game's text for every earlier step. Free-run = it sees only its own
earlier answers, as in the study (`env/twm_env.py`).

| Test | Qwen2.5-7B | Llama-3.1-8B |
|---|---|---|
| W2W test split: win steps marked `[SUCCESS]` (teacher-forced) | 32/171 (19%) | 171/171 |
| `tw-make custom` games: free-run wins | 0/44 | — |
| `tw-make custom` games: teacher-forced wins | 11/20 | 0/38 |
| `tw-simple`, oracle walkthrough, 10 games: free-run wins | 10/10 | 10/10 |
| `tw-simple`, oracle walkthrough, 10 games: teacher-forced wins | 0/10 | 10/10 |

- The 0/44 free-run Qwen games on `custom` are 24 from the first live smoke test and 20 from the pilot check
  below. On those games the real engine won 29/38 and 18/20.
- So the Qwen checkpoint under-calls wins on real history and over-calls them on its own history.

## 3. Game family and goal wording
All 173 conversations in Word2World's test split are TextWorld's built-in `tw-simple` game (fixed five-room house,
bedroom start, "put the food on the stove" goal). Our original `tw-make custom` games were outside that family.
Gemma + `d01` on the 20 dev seeds (1000–1019), Qwen simulator:

| Games and goal | Real | Simulated | Run |
|---|---|---|---|
| `tw-make custom` (5 rooms, 10 objects, quest length 3–5) | 18/20 | 0/20 | `runs/zz_twmcheck_qwen` (sim); real from the backbone pilot |
| `tw-simple`, detailed goal | 20/20 | 20/20 | `runs/zz_twsimple_check` |
| `tw-simple`, brief goal (used in the study) | 7/20 | 13/20 | `runs/zz_twsimple_brief` |

- The detailed goal lists every step, so every design would score near 100% in both engines.
- The brief goal (e.g. "The dinner is almost ready! It's only missing a grilled half of a bag of chips.") makes the
  agent explore; both engines give signal and the simulator over-estimates.
- Decision (team, before any real result): `tw-make tw-simple --rewards balanced --goal brief`
  (`configs/constants.json`). Seeds, step budget, models and protocol were unchanged.

## Where the raw outputs are
| Check | Raw output |
|---|---|
| Qwen next-state accuracy | `runs/twm_validation/`, `gpu_session/logs/twm_val.log` |
| `custom` games, Qwen free-run | `runs/zz_twmcheck_qwen/`, `gpu_session/logs/qwen_sim.log`, `gpu_session/logs/live_smoke.log` |
| `custom` games, real engine (backbone pilot) | `gpu_session/logs/pilot_backbones.log` |
| `tw-simple` detailed vs brief goal | `runs/zz_twsimple_check/`, `runs/zz_twsimple_brief/`, `gpu_session/logs/tws_check.log`, `gpu_session/logs/tws_brief.log` |
| Walkthrough tests, teacher-forced `custom` checks, Llama accuracy and win marking | not retained; the numbers above are the record |
