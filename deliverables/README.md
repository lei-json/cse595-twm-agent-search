# Deliverables: slides and their analysis

The final report is in [`../paper/`](../paper/) (`main.pdf`, source `main.tex`). Everything here is generated
from the committed experiment logs in `../runs/`.

| File | What it is |
|---|---|
| `slides/32-slides.pptx` | Final 8-slide deck, with speaker notes on every slide (Presenter View). |
| `slides/32-slides.pdf` | PDF export of the deck. |
| `analysis/extra_analysis.py` | Reads `runs/` → `analysis/results.json`. It asserts that the committed Angle-1 metrics are reproduced. |
| `analysis/make_figures.py` | Draws large-type figures from `results.json` and `runs/` into `figures/`. |

## Rebuild
```bash
# from the repo root
uv run python scripts/generate_games.py --seeds $(seq 2000 2014) $(seq 3000 3014) --games-dir /tmp/tw_games
uv run python deliverables/analysis/extra_analysis.py --games-dir /tmp/tw_games   # walkthroughs: food location (analysis only)
uv run python deliverables/analysis/make_figures.py
```
The slides were edited by hand in PowerPoint; the PDF is exported from the pptx.

## New analyses beyond the original pipeline (all in `results.json`)
- **Game-level confusion:** only 11% of simulated wins are real wins (φ ≈ −0.06).
- **Pooled 30-game ranking:** τ_b = −0.55, with a CI that excludes 0.
- **Replication:** design scores replicate across game sets in the simulator (τ = 0.54) but not in the real engine
  (τ = 0.09).
- **Variance decomposition:** the design explains 1.4% of real outcome variance, against 7.7% in the simulator.
- **Module effects:** they flip sign between engines (ReAct, planning).
- **First divergence:** paired games diverge at step 1 in 345 of 360; the simulator invents container contents.
- **Win endings:** the simulator awards 47 "put X on bbq" wins; the real engine gives none.
- **Error-analysis funnel:** real agents stall at finding the food; simulated games skip the key and lock entirely.
- **Food location decides real success:** 56% when the food is in the kitchen fridge (6 games), 4% on the couch (6),
  2% outdoors (18). The simulator scores these groups at 40%, 56% and 55%.
- **Key replacement:** when the real first container holds the door key, the simulator reports a note or food
  instead (179 of 179 games); the key never appears in simulation.
