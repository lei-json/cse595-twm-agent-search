#!/bin/bash
# Llama robustness check for Angle 1: pair Angle 1's REAL episodes (angle1_search) with the Llama simulator's
# episodes (angle1_llama_sim) in a derived run dir, then run the usual Angle 1 analysis and Figure 1.
# Neither source run is modified.
source ~/study.env
cd ~/cse595
D=runs/angle1_llama
rm -rf "$D" && mkdir -p "$D"
uv run python - <<'EOF'
import json
from pathlib import Path
src_real, src_sim, dst = Path("runs/angle1_search"), Path("runs/angle1_llama_sim"), Path("runs/angle1_llama")
real = [l for l in (src_real / "episodes.jsonl").read_text().splitlines() if l.strip() and json.loads(l)["engine"] == "real"]
sim = [l for l in (src_sim / "episodes.jsonl").read_text().splitlines() if l.strip() and json.loads(l)["engine"] == "sim"]
(dst / "episodes.jsonl").write_text("\n".join(real + sim) + "\n")
m = json.loads((src_sim / "manifest.json").read_text())
m.update(run_id="angle1_llama", derived_from={"real": "angle1_search", "sim": "angle1_llama_sim"})
(dst / "manifest.json").write_text(json.dumps(m, indent=2) + "\n")
from runner.tables import build_tables
build_tables(dst)
print(f"angle1_llama: {len(real)} real + {len(sim)} sim episodes")
EOF
uv run python scripts/analyze_angle1.py --run-id angle1_llama
uv run python scripts/plot_figure1.py --run-id angle1_llama --out figures/figure1_llama
uv run python scripts/cost_summary.py --runs angle1_llama_sim --out-dir runs/angle1_llama | tail -4
tar czf ~/results_llama_$(date +%Y%m%d_%H%M).tgz runs/angle1_llama_sim runs/angle1_llama figures/figure1_llama.png figures/figure1_llama.pdf
echo LLAMA_COMBINE_DONE
