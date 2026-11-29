# Deliverables: final report, poster, slides

Everything here is generated from the committed experiment logs in `../runs/`. Nothing in `runs/`, `configs/` or
`docs/` was changed.

| File | What it is |
|---|---|
| `report/report.pdf` | Final report: ACL final (camera-ready) format, A4. Body = pages 1–11 (ends with §8 Code). The Limitations section, References and appendices don't count toward the page limit. |
| `report/main.tex` | Report source. Also: `overview.tex` (Figure 1, TikZ), `refs.bib`, `acl.sty`/`acl_natbib.bst` (from acl-org/acl-style-files), and `archive_table.tex`/`perdesign_table.tex` (generated). |
| `poster/poster.pdf` | Poster, 48 × 36 in landscape (`poster.tex`; preview in `poster_preview.png`). |
| `slides/TEAM-ID-slides.pptx` | 7-slide, 5-minute deck with speaker notes on every slide (Presenter View). |
| `slides/TEAM-ID-slides.pdf` | PDF export of the deck (exported by PowerPoint). |
| `slides/speaker_notes.md` | The speaker notes as a script: about 630 words, about 4.5 min, with per-slide timings. |
| `analysis/extra_analysis.py` | Reads `runs/` → `analysis/results.json`, the single source of every number. It asserts that the committed Angle-1 metrics are reproduced. |
| `analysis/make_figures.py` | Draws `figures/*.pdf` (report), `*_big.png` (slides) and `*_poster.pdf` (poster). |
| `analysis/make_tables.py` | Writes the appendix tables for the report. |

## Before submitting, replace the placeholders
Search all three deliverables for these strings:
- `TEAM-ID`: the team ID. It is in the title slide, the poster header, the report author block, and the slide file
  names (`<ID>-slides.pdf`/`.pptx`).
- `Member A` … `Member D` and the `memberA@umich.edu` … addresses: the names, with their roles. In the report's
  Division of Work, A = real env + Angle 1, B = stats + Angle 2 + held-out, C = agent + search + Angle 3,
  D = TWM adapter + logging + Angle 4.
- `<CODE-URL>`: the repository link. It is in report §8 and the poster header; the poster also has a dashed box for
  a QR code.

## Rebuild
```bash
# from the repo root
uv run python scripts/generate_games.py --seeds $(seq 2000 2014) $(seq 3000 3014) --games-dir /tmp/tw_games
uv run python deliverables/analysis/extra_analysis.py --games-dir /tmp/tw_games   # walkthroughs: food location (analysis only)
uv run python deliverables/analysis/make_figures.py
uv run python deliverables/analysis/make_tables.py
(cd deliverables/report && tectonic main.tex && mv main.pdf report.pdf)
(cd deliverables/poster && tectonic poster.tex)
# slides: needs pptxgenjs (npm i pptxgenjs); NODE_PATH must point to its node_modules
NODE_PATH=<dir>/node_modules node deliverables/slides/build_slides.js
```
Export the slide PDF from PowerPoint (File → Save As → PDF).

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
