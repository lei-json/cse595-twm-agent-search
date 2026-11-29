// 5-minute CSE 595 deck with speaker notes.
// Build:  NODE_PATH=<dir with pptxgenjs> node deliverables/slides/build_slides.js
// Numbers come from deliverables/analysis/results.json (see the report); figures from deliverables/figures/*_big.png.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const HERE = __dirname;
const FIG = path.join(HERE, "..", "figures");
const R = JSON.parse(fs.readFileSync(path.join(HERE, "..", "analysis", "results.json"), "utf8"));
const OUT = path.join(HERE, "TEAM-ID-slides.pptx");

const NAVY = "0E3D7E", REAL = "257DE0", SIM = "F47230", INK = "191919", INK2 = "555555",
  TINT = "F3F6FB", WHITE = "FFFFFF", LINE = "C9D3E3";
const HEAD = "Arial", BODY = "Calibri";

const pct = (x) => `${Math.round(x * 100)}%`;
const a1 = R.angle1, conf = R.confusion.pooled, a2 = R.angle2;
const tau = a1.metrics.kendall_tau_b.point, gap = a1.metrics.mean_sim_minus_real.point;
const tau30 = R.reliability.pooled30_sim_vs_real_tau.tau;
const llamaGap = R.angle1_llama.metrics.mean_sim_minus_real.point;
const n8 = a2.find((r) => r.N === 8), n2 = a2.find((r) => r.N === 2);
const g3 = R.angle3_by_generation.find((r) => r.arm === "sim" && r.generation === 3);
const ho = R.heldout.find((r) => r.design_id !== "d01");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "Can Text World Models Reliably Guide Automated Agent Design?";
pres.author = "CSE 595 Team TEAM-ID";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: NAVY },
  objects: [],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: WHITE },
  margin: [0.5, 0.6, 0.5, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontFace: HEAD,
      fontSize: 30, bold: true, color: NAVY, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "CSE 595  |  Team TEAM-ID", options: { x: 0.6, y: 7.0, w: 5, h: 0.3, fontFace: BODY,
      fontSize: 11, color: "8A94A6", margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.45, h: 0.3, fontFace: BODY, fontSize: 11, color: "8A94A6", align: "right" },
});

function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, fontFace: BODY, color: INK, margin: 0, valign: "top" }, o));
}
function card(slide, x, y, w, h, fill, line) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
    line: { color: line || fill, width: 1.25 } });
}
function stat(slide, x, y, w, big, color, label) {
  text(slide, big, { x, y, w, h: 0.75, fontFace: HEAD, fontSize: 40, bold: true, color });
  text(slide, label, { x, y: y + 0.78, w, h: 0.62, fontSize: 15, color: INK2 });
}
function img(slide, file, x, y, h, wpx, hpx, alt) {
  const w = h * wpx / hpx;
  slide.addImage({ path: path.join(FIG, file), x, y, w, h, altText: alt });
  return w;
}

// ---------------------------------------------------------------- 1 title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
text(s, "Can Text World Models Reliably Guide Automated Agent Design?", { x: 0.8, y: 1.55, w: 11.2, h: 1.9,
  fontFace: HEAD, fontSize: 42, bold: true, color: WHITE, valign: "bottom" });
text(s, "A controlled study in TextWorld", { x: 0.8, y: 3.6, w: 11, h: 0.5, fontSize: 24, color: "CADCFC",
  italic: true });
text(s, "Member A   ·   Member B   ·   Member C   ·   Member D", { x: 0.8, y: 4.75, w: 11, h: 0.5, fontSize: 22,
  color: WHITE });
text(s, "CSE 595 (NLP), University of Michigan   |   Team TEAM-ID", { x: 0.8, y: 5.3, w: 11, h: 0.45,
  fontSize: 18, color: "CADCFC" });
// motif: real vs simulated chips
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: 6.25, w: 1.9, h: 0.5, rectRadius: 0.25, fill: { color: REAL } });
text(s, "real engine", { x: 0.8, y: 6.25, w: 1.9, h: 0.5, fontSize: 16, bold: true, color: WHITE, align: "center",
  valign: "middle" });
text(s, "vs", { x: 2.8, y: 6.25, w: 0.5, h: 0.5, fontSize: 16, color: "CADCFC", align: "center", valign: "middle" });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.4, y: 6.25, w: 1.9, h: 0.5, rectRadius: 0.25, fill: { color: SIM } });
text(s, "simulator", { x: 3.4, y: 6.25, w: 1.9, h: 0.5, fontSize: 16, bold: true, color: WHITE, align: "center",
  valign: "middle" });
s.addNotes(
  "[0:00-0:15] Hi, we are Team TEAM-ID. Our project asks whether text world models, which are LLMs that " +
  "simulate a game, can be trusted to choose AI agents for us.");

// ---------------------------------------------------------------- 2 problem
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
s.addText("The problem: can a simulator score agents for us?", { placeholder: "title" });
const steps = [
  ["1", "Automated agent design (ADAS) searches over prompts, reasoning modules and memory"],
  ["2", "Every candidate must be run to be scored: slow, costly, sometimes unsafe"],
  ["3", "A text world model (TWM) predicts a game's next screen, so it could score candidates in simulation"],
];
steps.forEach(([n, t], i) => {
  const y = 1.55 + i * 1.3;
  s.addShape(pres.shapes.OVAL, { x: 0.6, y, w: 0.7, h: 0.7, fill: { color: NAVY } });
  text(s, n, { x: 0.6, y, w: 0.7, h: 0.7, fontFace: HEAD, fontSize: 22, bold: true, color: WHITE, align: "center",
    valign: "middle" });
  text(s, t, { x: 1.5, y: y - 0.05, w: 4.9, h: 1.1, fontSize: 19, valign: "middle" });
});
card(s, 6.9, 1.45, 5.85, 1.5, NAVY);
text(s, [
  { text: "Research question\n", options: { fontSize: 15, bold: true, color: "CADCFC" } },
  { text: "Do TWM scores stay trustworthy when a search keeps selecting on them?", options: { fontSize: 21,
    bold: true, color: WHITE } },
], { x: 7.15, y: 1.6, w: 5.4, h: 1.25 });
const errs = [
  ["(i) Evaluation error", "the simulator predicts outcomes wrongly"],
  ["(ii) Selection luck", "the max of noisy scores is too high"],
  ["(iii) Search-induced shift", "the search drifts to unseen behaviour"],
];
errs.forEach(([h, t], i) => {
  const y = 3.25 + i * 1.12;
  card(s, 6.9, y, 5.85, 0.95, TINT, LINE);
  text(s, [{ text: h + "   ", options: { bold: true, color: NAVY } }, { text: t, options: { color: INK } }],
    { x: 7.15, y, w: 5.45, h: 0.95, fontSize: 18, valign: "middle" });
});
text(s, "Which error source dominates?", { x: 1.5, y: 5.6, w: 4.9, h: 0.5, fontSize: 19, italic: true,
  color: SIM, bold: true });
s.addNotes(
  "[0:15-0:55] Automated agent design, like ADAS, searches over agent designs: prompts, reasoning modules, " +
  "memory. The catch is that every candidate has to be run to be scored, which is slow and sometimes unsafe. " +
  "A text world model is an LLM trained to predict the next screen of a game, so we could score candidates in " +
  "simulation instead. But when a search keeps picking the highest simulated score, three things can go wrong. " +
  "The simulator can simply be wrong. The best of many noisy scores is optimistic by luck. And the search can " +
  "drift to behaviour the simulator never saw. Our question is which of these dominates.");

// ---------------------------------------------------------------- 3 related work
pres.addSection({ title: "Related work" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Related work" });
s.addText("Related work: what is new here", { placeholder: "title" });
const rw = [
  ["Agent-design search", "ADAS, AFlow, AgentSquare (ICLR 2025)", "Score every candidate in the real environment"],
  ["LLMs as world models", "Word2World (ACL 2026), Wang et al. (ACL 2024)", "Measure next-state accuracy and help to agents"],
  ["Optimizing noisy proxies", "Optimizer's curse; reward over-optimization", "Selecting on a noisy or learned score inflates it"],
];
rw.forEach(([h, who, what], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.5, 3.85, 3.05, TINT, LINE);
  text(s, h, { x: x + 0.25, y: 1.7, w: 3.4, h: 0.5, fontFace: HEAD, fontSize: 19, bold: true, color: NAVY });
  text(s, who, { x: x + 0.25, y: 2.3, w: 3.4, h: 0.8, fontSize: 15, italic: true, color: INK2 });
  text(s, what, { x: x + 0.25, y: 3.15, w: 3.4, h: 1.2, fontSize: 18 });
});
card(s, 0.6, 4.95, 12.1, 1.55, NAVY);
text(s, [
  { text: "Our difference\n", options: { fontSize: 15, bold: true, color: "CADCFC" } },
  { text: "We test the TWM as the selection signal inside agent search, with a paired real outcome for every " +
    "simulated score, and separate the three error sources.", options: { fontSize: 20, color: WHITE } },
], { x: 0.9, y: 5.1, w: 11.5, h: 1.3 });
s.addNotes(
  "[0:55-1:25] Prior agent-search methods, ADAS, AFlow and AgentSquare, all score candidates in the real " +
  "environment. Word2World, which released the simulator we use, measures how accurately it predicts the next " +
  "state and whether it helps agents. The optimizer's curse and reward-model over-optimization tell us that " +
  "selection itself inflates scores. What is new is testing the simulator as the selection signal, with a real " +
  "outcome paired with every simulated score.");

// ---------------------------------------------------------------- 4 method
pres.addSection({ title: "Method" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
s.addText("Method: same agents, same games, two engines", { placeholder: "title" });
card(s, 0.6, 1.5, 3.0, 1.7, TINT, LINE);
text(s, [{ text: "12 typed agent designs\n", options: { bold: true, color: NAVY, fontSize: 18 } },
  { text: "Gemma-4-12B; planning, ReAct, reflection, memory, validity check + strategy",
    options: { fontSize: 15 } }], { x: 0.8, y: 1.6, w: 2.65, h: 1.5 });
card(s, 0.6, 3.45, 3.0, 1.2, TINT, LINE);
text(s, [{ text: "TextWorld games\n", options: { bold: true, color: NAVY, fontSize: 18 } },
  { text: "frozen seed splits, 20 steps", options: { fontSize: 15 } }], { x: 0.8, y: 3.55, w: 2.65, h: 1.0 });
// merge node: every (design, game) pair goes to both engines
s.addShape(pres.shapes.OVAL, { x: 3.95, y: 2.85, w: 0.7, h: 0.7, fill: { color: NAVY } });
text(s, "×", { x: 3.95, y: 2.85, w: 0.7, h: 0.7, fontSize: 24, bold: true, color: WHITE, align: "center",
  valign: "middle" });
const arrow = (x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2),
  w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001, flipV: (y2 < y1) !== (x2 < x1),
  line: { color: "8A94A6", width: 1.75, endArrowType: "triangle" } });
arrow(3.6, 2.35, 4.0, 3.0);
arrow(3.6, 4.05, 4.0, 3.4);
arrow(4.6, 3.0, 5.0, 2.25);
arrow(4.6, 3.4, 5.0, 3.95);
card(s, 5.0, 1.55, 2.9, 1.35, WHITE, REAL);
text(s, [{ text: "Real TextWorld engine\n", options: { bold: true, color: REAL, fontSize: 18 } },
  { text: "ground-truth win flag", options: { fontSize: 15 } }], { x: 5.15, y: 1.7, w: 2.65, h: 1.1 });
card(s, 5.0, 3.3, 2.9, 1.35, WHITE, SIM);
text(s, [{ text: "Text world model\n", options: { bold: true, color: SIM, fontSize: 18 } },
  { text: "Word2World Qwen2.5-7B, free-running", options: { fontSize: 15 } }], { x: 5.15, y: 3.45, w: 2.65, h: 1.1 });
const angles = [
  ["1  Ranking", "12 designs, both engines: rank correlation, regret"],
  ["2  Best-of-N", "luck vs simulator error on fresh games"],
  ["3  Search", "simulator / real / random arms + held-out test"],
  ["4  Failures", "replay real games through the simulator"],
];
angles.forEach(([h, t], i) => {
  const x = 8.6 + (i % 2) * 2.1, y = 1.5 + Math.floor(i / 2) * 1.65;
  card(s, x, y, 2.0, 1.5, TINT, LINE);
  text(s, [{ text: h + "\n", options: { bold: true, color: NAVY, fontSize: 16 } },
    { text: t, options: { fontSize: 14 } }], { x: x + 0.12, y: y + 0.1, w: 1.8, h: 1.35 });
});
arrow(7.9, 3.1, 8.6, 3.1);
text(s, "paired", { x: 7.9, y: 2.75, w: 0.7, h: 0.3, fontSize: 14, color: INK2, align: "center" });
const facts = [["~1,720", "games played"], ["2", "simulator checkpoints"], ["1 A100", "72 GPU-minutes"]];
facts.forEach(([b, l], i) => {
  const x = 0.6 + i * 4.1;
  text(s, b, { x, y: 5.25, w: 3.8, h: 0.7, fontFace: HEAD, fontSize: 32, bold: true, color: NAVY });
  text(s, l, { x, y: 5.95, w: 3.8, h: 0.4, fontSize: 16, color: INK2 });
});
s.addNotes(
  "[1:25-2:10] We built twelve agent designs on one backbone, Gemma 4 12B, by switching five modules (planning, " +
  "ReAct, reflection, memory and a validity check) plus a strategy prompt. Every design plays the same TextWorld " +
  "games twice: in the real engine, which gives the ground-truth win flag, and in Word2World's Qwen 7B text world " +
  "model. Because the games are identical, every simulated outcome has a real twin. Four angles then isolate the " +
  "error sources: ranking a fixed pool, best-of-N selection, an archive search with simulator, real and random " +
  "arms, and a failure analysis. In total, about seventeen hundred games on one A100.");

// ---------------------------------------------------------------- 5 result 1
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("Result 1: the simulator ranks agents backwards", { placeholder: "title" });
img(s, "fig_ranking_big.png", 0.6, 1.35, 5.45, 1372, 1336,
  "Scatter of simulated vs real success for 12 designs; every design lies far above the diagonal.");
stat(s, 6.6, 1.5, 6.1, `+${Math.round(gap * 100)} points`, SIM,
  `every design overrated: ${pct(a1.mean_sim)} simulated vs ${pct(a1.mean_real)} real success`);
stat(s, 6.6, 3.0, 6.1, [{ text: "Kendall τ" }, { text: "b", options: { subscript: true } },
  { text: ` = ${tau.toFixed(2).replace("-", "−")}` }], NAVY,
  `ranking is anti-correlated (${tau30.toFixed(2).replace("-", "−")} with 30 games per design)`);
stat(s, 6.6, 4.5, 6.1, pct(conf.precision), REAL, "of simulated wins are real wins: per game, no information");
text(s, `A second checkpoint that matches the paper's accuracy is worse: +${Math.round(llamaGap * 100)} points.`,
  { x: 6.6, y: 6.1, w: 6.1, h: 0.6, fontSize: 16, italic: true, color: INK2 });
s.addNotes(
  "[2:10-2:55] First result: the simulator ranks agents backwards. Each dot is one design. Every one sits far " +
  "above the diagonal: 56 percent simulated success against 11 percent real, a 45-point gap. The rank " +
  "correlation is negative, minus 0.41, and minus 0.55 when we pool 30 games per design. Game by game, only 11 " +
  "percent of simulated wins are real wins, which carries essentially no information. And a second checkpoint " +
  "that reproduces the paper's accuracy is even more optimistic, at 61 points. Better next-step accuracy does " +
  "not give a better evaluator.");

// ---------------------------------------------------------------- 6 result 2
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("Result 2: luck is small, simulator error dominates", { placeholder: "title" });
img(s, "fig_bestofn_big.png", 0.6, 1.3, 4.75, 1562, 1452, "Best-of-N: simulated scores A and B vs real score C.");
text(s, [{ text: `Best-of-8:  luck +${n8.A_minus_B.toFixed(2)}`, options: { bold: true, color: INK } },
  { text: `   vs   simulator error +${n8.B_minus_C.toFixed(2)}`, options: { bold: true, color: SIM } }],
  { x: 0.6, y: 6.2, w: 5.4, h: 0.5, fontSize: 17 });
img(s, "fig_headline_big.png", 6.55, 1.45, 3.2, 1850, 978,
  "Bars: simulated vs real success for Angle 1 and for the sim-arm final design.");
card(s, 6.6, 4.95, 6.1, 1.75, TINT, LINE);
text(s, [
  { text: `Simulator-guided search "improves" to ${pct(g3.best_score)}; the same agent wins ${pct(g3.best_hidden_real)} ` +
    "of real games.\n", options: { bold: true, color: NAVY } },
  { text: `Held-out (50 games): +${Math.round(ho.diff_vs_baseline * 100)} points [${Math.round(ho.lo * 100)}, ` +
    `+${Math.round(ho.hi * 100)}] over plain ReAct, at 1.9× the LLM calls.`, options: { color: INK } },
], { x: 6.85, y: 5.1, w: 5.65, h: 1.5, fontSize: 17, valign: "middle" });
s.addNotes(
  "[2:55-3:45] Next: how much of this is luck, and how much is the simulator? When we pick the simulator's best " +
  "of N designs and replay it on new simulated games, it drops by up to 20 points. That is the optimizer's " +
  "curse, about the size theory predicts. But when we play those same games for real, it drops another 38 to " +
  "44 points. Simulator error is two to three times larger than luck. Then the search: the simulator-guided arm " +
  "climbs to 80 percent in simulation, while the same design wins 7 percent of real games. On 50 held-out games " +
  "it beats plain ReAct by just 2 points, which is not significant, and it costs almost twice the calls.");

// ---------------------------------------------------------------- 7 why + takeaways + plan
pres.addSection({ title: "Conclusion" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Conclusion" });
s.addText("Why: the simulator imagines a different game", { placeholder: "title" });
img(s, "fig_funnel_big.png", 0.6, 1.4, 3.45, 1773, 1045,
  "Share of games reaching each subgoal in the real engine vs the simulator.");
text(s, [
  { text: `Hidden state is invented: games diverge at step 1 in ${R.divergence.categories["sim invents hidden contents"]} of 360`,
    options: { bullet: true, breakLine: true } },
  { text: "The lock-and-key subtask vanishes in simulation", options: { bullet: true, breakLine: true } },
  { text: `Plausible endings win: "put food on bbq" (${R.wins.put_attempts["sim|bbq|won"]}×), never in the real game; ` +
    `${R.targeted.confirmed} of ${R.targeted.n} replayed sim-only wins reproduce`, options: { bullet: true } },
], { x: 0.6, y: 5.0, w: 5.6, h: 1.8, fontSize: 16, paraSpaceAfter: 6 });
card(s, 6.6, 1.4, 6.1, 2.35, NAVY);
text(s, [
  { text: "Take-home\n", options: { fontSize: 16, bold: true, color: "CADCFC" } },
  { text: "Evaluation error, present before any search, is the main risk. Selection luck is secondary, and we saw " +
    "no drift in 3 generations. Next-step accuracy is not evaluator validity.", options: { fontSize: 20,
    color: WHITE } },
], { x: 6.9, y: 1.6, w: 5.55, h: 2.0 });
card(s, 6.6, 4.05, 6.1, 2.1, TINT, LINE);
text(s, [
  { text: "Plan to finish\n", options: { bold: true, color: NAVY, fontSize: 18 } },
  { text: "Done: all experiments, analysis, report and poster", options: { bullet: true, breakLine: true } },
  { text: "Remaining: hand-check the error-bin labels", options: { bullet: true, breakLine: true } },
  { text: "Optional: more search seeds and generations; ALFWorld", options: { bullet: true } },
], { x: 6.85, y: 4.2, w: 5.7, h: 1.85, fontSize: 16, paraSpaceAfter: 4 });
s.addNotes(
  "[3:45-4:45] Why does this happen? The simulator never sees the hidden game state, so it invents it. In 345 of " +
  "360 games the very first step already differs, because it makes up what is inside a container. The " +
  "lock-and-key part of the task disappears completely, and it rewards plausible endings such as putting the " +
  "food on the barbecue, which never won in the real game. When we replayed 50 simulated-only wins, 48 reproduced. The " +
  "take-home: evaluation error, present before any search, is the main risk. Selection luck is secondary, and " +
  "we saw no drift in three generations. All experiments and the report are done. What remains is hand-checking " +
  "the error-bin labels, and optionally more search seeds and ALFWorld. Thank you.");

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote", f));
