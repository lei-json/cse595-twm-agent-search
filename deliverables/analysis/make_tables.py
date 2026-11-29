"""LaTeX tables for the report appendix, generated from results.json (never hand-entered).

    uv run python deliverables/analysis/make_tables.py
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "report"
R = json.load(open(HERE / "results.json"))
MODS = ["planning", "react", "reflection", "memory", "validity_check"]


def esc(t: str) -> str:
    t = t.replace("‑", "-").replace("→", "->").replace("’", "'")
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"),
                 ("$", r"\$"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")):
        t = t.replace(a, b)
    return t


def trunc(t: str, n: int = 78) -> str:
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


hidden = {d["design_id"]: d["hidden_real"] for d in R["angle3"]["sim_arm_per_design"]}
rows = [r"\begin{tabular}{@{}llccccccl@{}}", r"\toprule",
        r"arm & design & P & R & F & M & V & score (hidden) & strategy \\", r"\midrule"]
for arm in ("sim", "real", "random"):
    finals = R["angle3"]["archives"][arm + "_final"]["id"] if "id" in R["angle3"]["archives"][arm + "_final"] else None
    for i, x in enumerate(R["angle3"]["archives"][arm]):
        if x["generation"] == 0 and arm != "sim":
            continue
        marks = " & ".join(r"\checkmark" if x[m] else "" for m in MODS)
        sc = f"{x['score']:.2f}"
        if arm == "sim":
            sc += f" ({hidden[x['id']]:.2f})"
        did = esc(x["id"])
        if x["id"] == finals:
            did = r"\textbf{" + did + "}"
        strat = esc(trunc(x["strategy"])).replace("…", r"\ldots") or "--"
        rows.append(f"{arm if i == 0 or (arm != 'sim' and i == 4) else ''} & {did} & {marks} & {sc} & {strat} \\\\")
    rows.append(r"\midrule" if arm != "random" else r"\bottomrule")
rows.append(r"\end{tabular}")
(OUT / "archive_table.tex").write_text("\n".join(rows) + "\n")

a1 = {d["design_id"]: d for d in R["angle1"]["per_design"]}
a2 = {d["design_id"]: d for d in R["angle2_fresh_per_design"]}
ll = {d["design_id"]: d for d in R["angle1_llama"]["per_design"]}
rows = [r"\begin{tabular}{@{}lccccc@{}}", r"\toprule",
        r"design & real S & sim S & sim S (L) & real F & sim F \\", r"\midrule"]
for d in sorted(a1):
    rows.append(f"{d} & {a1[d]['S_real']:.2f} & {a1[d]['S_sim']:.2f} & {ll[d]['S_sim']:.2f} & "
                f"{a2[d]['real']:.2f} & {a2[d]['sim']:.2f} \\\\")
rows += [r"\midrule",
         f"mean & {R['angle1']['mean_real']:.2f} & {R['angle1']['mean_sim']:.2f} & {R['angle1_llama']['mean_sim']:.2f} & "
         f"{sum(a2[d]['real'] for d in a2) / len(a2):.2f} & {sum(a2[d]['sim'] for d in a2) / len(a2):.2f} \\\\",
         r"\bottomrule", r"\end{tabular}"]
(OUT / "perdesign_table.tex").write_text("\n".join(rows) + "\n")
print("tables ->", OUT)
