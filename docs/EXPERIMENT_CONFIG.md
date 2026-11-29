# Experiment configuration: the numbers we actually run

**Current plan: v2, agreed 2026-11-29.** This is the single source of truth for the study's size and for the
`--workers` value of every run. The commands that apply these numbers are in [GPU_SETUP.md](GPU_SETUP.md) step 7.
If a number changes:
1. Move the old plan to the archive at the bottom of this file, marked as not to be followed.
2. Update this section.
3. Update those commands.
4. Note the change in [PROJECT_LOG.md](PROJECT_LOG.md).

Only this section is in force. The archived plans at the bottom are kept for the record and are **not to be
followed**.

## Goal of v2
The whole study must finish in **under 3 hours on one A100 80 GB**, about 2.6–2.8 h for ~$7. It plays about
**1,410 games**, down from ~4,360 in v1 and ~9,100 at the proposal's size.

## Deviations from the proposal (report all of them)
| What | Proposal | v2 | What it costs |
|---|---|---|---|
| Games per design (search and fresh splits) | 30 | **15** | A success rate's standard error is ~13 points at p = 0.5 (~9 at 30). τ_b, regret and the Angle-2 confidence intervals get wider, and the optimizer's curse gets stronger. |
| Angle 2 design pool | 24 (d01–d12 + e01–e12) | **12** (d01–d12); best-of-N with N ∈ {2, 4, 8} | Fewer designs to select from, so N stops at 8. |
| Angle 3 repeats (search seeds) | 2–3 | **1** | The search isn't replicated, so a result could be luck of that one run. |
| Angle 3 arms | real, sim, random | real, sim, **random** (the random arm was restored on 2026-11-29: the measured speed allowed it) | none |
| Angle 3 length | 5 generations × 4 designs | **3 generations × 4 designs** | Less room for the search to drift. |
| Held-out tests | ≥100 games; every arm's final design | **50 games** (4000–4049); d01 + 2 final designs | The standard error of a difference is ~7–10 points (~5–7 at 100), so only bigger effects show up. |

`configs/seeds.json` and `configs/constants.json` are **unchanged**. Runs use the first N seeds of a split via
`--limit-seeds`.

## Fixed settings (Step 0, unchanged)
| Setting | Value |
|---|---|
| Step budget | 20 actions per game |
| Temperature | 0 (agent and simulator) |
| History window | last 8 steps |
| Games (tw-make) | **`tw-make tw-simple --rewards balanced --goal brief --seed N`** (changed 2026-11-29 from `custom` 5 rooms / 10 objects / quest length 3–5: the simulator never reported a win on those; see PROJECT_LOG Session 4) |
| Simulator (TWM) | `X1AOX1A/WorldModel-Textworld-Qwen2.5-7B`, bf16, vLLM |
| Agent backbone | `google/gemma-4-12B-it` (bf16, vLLM 0.34.0; thinking off) unless the pilot rejects it (alternative: `openai/gpt-oss-20b`) |
| Meta-agent (Angle 3) | `openai/gpt-oss-120b` on **OpenRouter (paid; the `:free` variant was withdrawn by 2026-11-29)**, reasoning effort low, temperature 0.7, ≤5 attempts per proposal. The same model for both arms and the live smoke test. v2 makes ~6–30 meta calls (+ ~2–10 in the live smoke test), at ~$0.00001 each |
| GPU | **A100 80 GB**: simulator `--gpu-memory-utilization 0.30`, agent `0.55` |

## Seeds used
| Split | Seeds in `configs/seeds.json` | Used in v2 |
|---|---|---|
| dev | 1000–1019 | pilot only (all 20) |
| search | 2000–2029 | **2000–2014** (`--limit-seeds 15`) |
| fresh | 3000–3029 | **3000–3014** (`--limit-seeds 15`) |
| test | 4000–4099 | **4000–4049** (`--limit-seeds 50`) |

## Experiments
| Experiment | Run id | Designs | Seeds | Engines | Games | `--workers` |
|---|---|---|---|---|---|---|
| Pilot, backbones | `pilot_<model>` | d01 | dev 1000–1019 | real | 20 per candidate | 20 |
| Pilot, paired | `pilot_paired_<model>` | d01 | dev 1000–1004 | real + sim | 10 | 10 |
| **Angle 1** | `angle1_search` | d01–d12 (12) | search, 15 | real + sim | **360** | **32** |
| **Angle 2** | `angle2_fresh` | d01–d12 (12) | fresh, 15 | real + sim | **360** | **16** |
| **Angle 3**, real arm | `angle3_real_s1` | 4 initial (copied) + 12 new | search, 15 | real | **180** | **16** |
| **Angle 3**, sim arm | `angle3_sim_s1` (+ `_hidden`) | 4 initial (copied) + 12 new | search, 15 | sim (+ hidden real) | **360** | **16** (32 in flight) |
| **Angle 3**, random arm | `angle3_random_s1` | 4 initial (copied) + 12 random | search, 15 | real | **180** | **8** |
| **Held-out** | `heldout` | d01 + the 3 final designs (real, sim, random arms; played once if they're the same) | test, 50 | real | **≤200** | **48** |
| Angle 4, replay | `angle4_replay` | top 3 sim−real gap designs of Angle 1 | their 15 real games each | simulator only | ≤45 replays | 8 |
| Angle 4, targeted | `angle4_targeted` | sim-won / real-lost pairs of `angle3_sim_s1` | — | both | ≤50 replays | 8 |
| Angle 4, behaviour | figures only | Angle 1 vs `angle3_sim_s1` | — | — | none | — |
| **Total games** | | | | | **~1,640** (+ ~30 per pilot candidate) | |

**How each experiment works.**
- **Angle 2** draws N designs at random, keeps the one with the best simulator score on the search games, and
  looks up that winner's scores on the fresh games. The search-game scores are A, taken from Angle 1's
  simulated games. The fresh-game scores are B (simulator) and C (real engine). It repeats this over 1,000
  random draws. All 12 designs play the fresh games once up front, so every draw is just a lookup.
- **Angle 3** runs search seed 1 only.
  - The initial archive is d01, d03, d06 and d09. Their episodes are **copied from `angle1_search`**
    (`--reuse-initial-from angle1_search`), so Angle 1 must finish first.
  - Each generation, the meta-agent proposes 4 designs, played on 2000–2014. Over 3 generations that's 12 new
    designs.
  - The sim arm plays every design in the simulator **and**, unseen by the search, in the real engine.

## Workers and schedule (A100 80 GB, ~48 games in flight)
`--workers N` plays N games of one run at the same time. The target is the **total** number of games in
flight across every process sharing the GPU: about 48. The sim arm counts twice, because its hidden real
games run alongside its simulated ones.

| Phase | Runs at the same time | `--workers` each | Games in flight | Estimated time |
|---|---|---|---|---|
| 0 | setup, TWM validation, live smoke test (`WORKERS=4`), pilot (20 / 10) | — | — | ~1 h |
| A | Angle 1 + Angle 2 (Angle 2 doesn't wait for Angle 1) | 32 + 16 | 48 | ~55 min |
| B | Angle 3 real + sim + random arms (wait for Angle 1); Angle-4 replay | 16 + 16 + 8; 8 | 16 + 32 + 8 (+8) | ~40 min |
| C | held-out (waits for Angle 3); Angle-4 behaviour + targeted | 48; 8 | ≤48 (+8) | ~10–15 min |
| | **Total** | | | **~2.6–2.8 h (~$7)** |

The times assume about 800 games/h on an A100. An H100 runs at about twice that. The rate hasn't been
measured yet.

## Checks and fallbacks during the run
- **Measured speed:** about 15 minutes into phase A, read the `games/h` and `ETA` at the end of Angle 1's
  progress lines.
  - **≥ 900 games/h:** you may add the **random arm** back: `angle3_random_s1`, `--workers 8`, phase B, about
    180 games and 15 min. Record it in [PROJECT_LOG.md](PROJECT_LOG.md).
  - **Clearly below 800 games/h:** shorten Angle 3 to `--generations 2`. Ctrl-C both arms and rerun the same
    commands with the new value; each finishes from the generations already scored. Both arms must use the
    same number, and record it.
- **Too many games in flight:** if vLLM's `GPU KV cache usage` sits near 100% with requests `Waiting`, lower
  the workers. More games in flight won't go any faster.

## Analysis settings
| Script | Settings |
|---|---|
| `analyze_angle1.py` | bootstrap B = 1000, resampling seeds |
| `analyze_angle2.py` | `--search-runs angle1_search --fresh-run angle2_fresh --Ns 2 4 8`, 1000 draws, B = 200 |
| `plot_figure3.py` | `--runs angle3_sim_s1 angle3_real_s1` |
| `analyze_heldout.py` | baseline d01, B = 1000 |

---

# Archive: NOT TO BE FOLLOWED

The plans below were superseded. They're kept only to record what was considered and why the numbers
changed. **Don't run any command or number from this part of the file.**

## v1 (superseded on 2026-11-29 by v2): 15 games per design, ~4,360 games
> ⚠️ **ARCHIVED, NOT TO BE FOLLOWED.** Superseded because it needed ~3.5–4 h on an H100 and ~6.5–7 h on an
> A100, and the goal became under 3 h on an A100.

- **Deviation from the proposal:** only 15 games per design instead of 30. Designs, arms and generations were
  as proposed, and the held-out tests used all 100 test seeds.
- **Target:** ~3.5–4 h on one H100 (~$15); ~6.5–7 h on an A100.

| Experiment | Run id(s) | Designs | Seeds | Engines | Games | `--workers` |
|---|---|---|---|---|---|---|
| Angle 1 | `angle1_search` | d01–d12 | search 2000–2014 | real + sim | 360 | 48 |
| Angle 2, extras | `angle2_search_extra` | e01–e12 | search 2000–2014 | sim | 180 | 4 |
| Angle 2, fresh | `angle2_fresh` | d01–d12 + e01–e12 | fresh 3000–3014 | real + sim | 720 | 12 |
| Angle 3 | `angle3_{real,sim,random}_s{1,2}` | 4 initial (copied) + 5 generations × 4 | search 2000–2014 | arm's scorer (+ hidden real) | 2,400 | 4 per search |
| Held-out | `heldout` | d01 + 6 final designs | test 4000–4099 | real | ≤700 | 48 |
| Angle 4 | `angle4_replay`, `angle4_targeted` | — | — | simulator only | — | 8 |
| **Total** | | | | | **~4,360** | |

Schedule (H100):

| Phase | What ran | Time |
|---|---|---|
| A | Angle 1 alone | ~15 min |
| B | 6 Angle-3 searches + Angle 2's two runs | ~2 h |
| C | held-out | ~25 min |

## v0 (superseded on 2026-11-29 by v1): the proposal's full size, ~9,100 games
> ⚠️ **ARCHIVED, NOT TO BE FOLLOWED.** Superseded because it needed ~6–8 h on an H100, ~12–16 h on an A100,
> and ~100–150 h one game at a time.

| Experiment | Designs × games per design × engines | Games |
|---|---|---|
| Angle 1 | 12 × 30 (search 2000–2029) × 2 | 720 |
| Angle 2 | extras 12 × 30 (sim) + 24 × 30 (fresh 3000–3029) × 2 | 1,800 |
| Angle 3 | 2 search seeds × 3 arms × (4 initial + 5 × 4 new) × 30, sim arm + hidden | 5,760 |
| Held-out | d01 + 6 final designs × 100 (test 4000–4099) | 700 |
| **Total** | | **~9,100** |
