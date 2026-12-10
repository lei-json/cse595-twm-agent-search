# Field Analysis Report (Stage 3, Phase 0)

Manuscript: `paper/main.tex` (LaTeX source, read in full), `paper/main.pdf` (13 pages; used for the page layout),
`paper/figures/*.pdf` (rendered and viewed), `paper/custom.bib`.

## Paper Basic Information
- **Title**: Can Text World Models Reliably Guide Automated Agent Design?
- **Abstract length**: about 225 words
- **Full text length**: about 6,800 words of main text (source count, including table cells) plus about 1,300 words of appendices; the main text ends on PDF page 10 (cap: 11)
- **Number of references**: 29

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | Natural language processing: evaluation of LLM agents |
| Secondary Disciplines | Learned world models / text-game simulation, automated agent design (ADAS-style search), statistical evaluation methodology (rank correlation, resampling, selection bias) |
| Research Paradigm | Quantitative, empirical measurement study (paired comparison of two evaluators on the same games) |
| Methodology Type | Controlled paired experiment with four sub-studies: fixed-pool ranking, best-of-N decomposition, three-arm archive search with a hidden real score and a held-out test, and error analysis (teacher-forced replay, targeted replay, behaviour statistics); paired bootstrap intervals throughout |
| Target Journal Tier | Author-confirmed target: CSE 595 (NLP) final project report, University of Michigan; track: none given; article type: final report in ACL final-version format, ≤11 pages of main text. No `ReviewCriteriaBindingManifest` exists, so criteria binding is `criteria_binding_unavailable`; the instructor's 9 required sections (supplied by the user) are the only stated criteria. Maturity is that of a near-final workshop-length empirical paper. |
| Paper Maturity | Pre-submission final draft: complete, compiled, all numbers recomputed from logs, and a Stage 2.5 integrity check already applied |

## Target Journal
Venue: CSE 595 (NLP) final project report, University of Michigan. Track: none given. Article type: final report, ACL final-version format, ≤11 pages main text (references and appendices excluded).
Criteria binding: `criteria_binding_unavailable` (no binding manifest). User-supplied rubric: (1) Introduction, (2) Related Work, (3) detailed description of approaches, (4) Evaluation, with comparisons between approaches and configurations and a comparison with published baseline results, (5) Discussion including what was learned, (6) Conclusion, (7) Division of Work, (8) URL to the codebase, (9) References.

## Coverage

| Part | Status |
|------|--------|
| Abstract | read |
| §1 Introduction (incl. RQs, Findings, Code paragraph) | read |
| §2 Related Work | read |
| §3 Approach (§3.1–§3.5) | read |
| §4 Evaluation (§4.1–§4.7) | read |
| §5 Discussion, incl. "What we learned" and §5.1 Limitations | read |
| §6 Conclusion | read |
| §7 Division of Work | read |
| §8 Code | read |
| Use of AI Assistants (unnumbered) | read |
| References (`custom.bib`, 29 entries) | read |
| Table 1 (designs, S_real / S_sim at 15 and 30 games) | read |
| Table 2 (games played) | read |
| Table 3 (game family and goal wording) | read |
| Table 4 (Angle-1 metrics, Qwen 15/30, Llama 15) | read |
| Table 5 (best-of-N decomposition) | read |
| Table 6 (teacher-forced replay bins) | read |
| Table 7 (cost per game) | read |
| Table 8 (comparison with published results) | read |
| Table 9, App. A (win marking by checkpoint) | read |
| Table 10, App. C (sim-arm designs) | read |
| Figure 1 (Angle 1 dumbbells, Qwen and Llama panels) | read (vector PDF, rendered) |
| Figure 2 (best-of-N A/B/C) | read (vector PDF, rendered) |
| Figure 3 (Angle 3 search trajectories) | read (vector PDF, rendered) |
| Figure 4 (subgoal reach by engine) | read (vector PDF, rendered) |
| Other embedded images | none |
| Appendix A Simulator validation | read |
| Appendix B Prompts | read |
| Appendix C Angle 3 designs | read |
| Appendix D Example game (d01, seed 2012) | read |
| Appendix E Reproducibility | read |

No part is `not read` or `not readable`.

## Reviewer Configuration Cards

### Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Course instructor-style editor for the CSE 595 (NLP) final project report (ACL final-version format, ≤11 pages), a senior NLP researcher who has chaired empirical-evaluation tracks and reads student reports for scope, honesty of claims and completeness against a stated rubric.
**Review Focus**:
  1. Check that each of the instructor's 9 required sections is present and substantive, in particular the comparison between approaches and configurations [§4.1–§4.6, Tables 3–7] and the comparison with published baseline results [§4.7, Table 8].
  2. Check whether the contribution statement and the five numbered findings are supported by the evidence each points to, and whether the abstract's wording of the ranking result matches the wording in the body [Abstract; §1 "Findings"; §4.2].
  3. Check whether "What we learned" reports lessons from doing the project rather than restating results [§5 "What we learned"].
  4. Check whether the page limit, author block, Division of Work, code URL and AI-assistance disclosure meet the course's format requirements [PDF pp. 1, 10; §7; §8; Use of AI Assistants].
**Will particularly care about**: Whether a reader who knows only the proposal can follow why the study changed (game family, goal wording, reduced sizes) and whether those deviations are disclosed where they matter.
**Possible blind spots**: Statistical validity of the intervals and the decomposition; the domain accuracy of the Word2World reproduction.

### Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1
**Identity Description**: Statistician specialising in paired evaluation designs and resampling inference for small-sample ML benchmarks, with work on rank-correlation uncertainty and ranking-and-selection bias (optimizer's curse).
**Review Focus**:
  1. Check the paired bootstrap over games: unit of resampling, B, handling of replicates where τ_b is undefined, and whether percentile intervals are adequate at 15 and 30 games per design [§3.4 Angle 1; Table 4].
  2. Check the best-of-N decomposition: whether A−B identifies selection luck only under the stated unbiasedness assumption, how the 1,000 subset draws and 200 bootstrap replicates interact, and whether "2.2–3 times" follows from Table 5 [§3.4 Angle 2; §4.3; Table 5].
  3. Check whether pooling the Angle-2 fresh games into the 30-game τ_b re-uses data that also feeds the Angle-2 B and C estimates, and whether the paper treats the 30-game result as confirmatory or exploratory [§4.2; Table 4; §5.1 "Sample size"].
  4. Check the game-level confusion statistics (precision 0.11, recall 45%, φ = −0.06) and the claim that a simulated win is "about as informative as a coin weighted to the base rate" [§4.2 "Game-level labels"].
  5. Check the power of the held-out comparison and of the Angle-3 generation means (one search seed, 15 games) relative to the conclusions drawn [§4.4; Figure 3; §5.1].
  6. Check which reported numbers rest on diagnostic runs whose raw outputs were not kept, and how they are used in the argument [§4.1; Table 3; Appendix A Table 9; Appendix E].
**Will particularly care about**: Whether interval-includes-zero results are worded as such everywhere they are cited (abstract, introduction, discussion), and whether forking-path decisions (game family, goal wording, pooling) were made before outcomes were seen.
**Possible blind spots**: Whether the simulator protocol is faithful to Word2World; whether the mechanism story is domain-plausible.

### Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2
**Identity Description**: NLP researcher working on LLM agents in interactive text environments (TextWorld, ALFWorld, ScienceWorld) and on LLMs as world models / environment simulators, familiar with the Word2World line of work and with ADAS / AFlow / AgentSquare.
**Review Focus**:
  1. Check whether the reproduction of Word2World's interaction protocol is described precisely enough to judge faithfulness, and whether the explanation of the 62.3% vs. 70.6% exact-match gap is supported [§3.2; §4.7; Appendix A].
  2. Check the choice of free-running over teacher-forced simulation and how the checkpoint-specific win-marking behaviour affects the conclusions [§3.2; Appendix A Table 9].
  3. Check the hidden-state mechanism argument (first-step divergence, subgoal reach, barbecue wins) against alternative explanations, such as an agent-side or prompt-side cause [§4.5; Figure 4; Appendix D].
  4. Check related-work coverage and positioning: performance predictors in agent search, LLM-as-simulator evaluations, and whether the claimed novelty ("TWM as the selection signal") is accurately differentiated [§2].
  5. Check whether the comparison with Word2World's agent-level results is like-for-like (goal wording, agents, success definition), and whether Table 8's "2 of 50" row is comparable to their plan-execution metric [§4.7; Table 8].
  6. Check whether the Angle-4 error bins are defined clearly enough to interpret, given that the hand-check sample is unlabelled [§3.4 Angle 4; Table 6; §5.1].
**Will particularly care about**: Whether the paper's general claims about TWMs ("next-state accuracy did not predict usefulness") are scoped to one environment, one game family and two checkpoints.
**Possible blind spots**: Formal statistical properties of the bootstrap; practical cost trade-offs.

### Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3
**Identity Description**: Researcher in simulation-based optimization and sim-to-real transfer (operations-research ranking-and-selection and robotics simulators), who evaluates when a cheap surrogate model can be trusted to choose among alternatives and how to allocate real-world confirmation budget.
**Review Focus**:
  1. Check whether the recommendations (screen in the simulator, confirm finalists for real, size the real budget by B−C) connect to established surrogate-assisted optimization and ranking-and-selection practice, and whether they follow from the evidence [§5 "What would make a TWM usable as a scorer?"; §3.4 Angle 2].
  2. Check the cost analysis: what is counted (environment time, agent calls, tokens, wall-clock under load), whether the engines are compared on the same designs, and whether "saves no cost" follows [§4.6; Table 7].
  3. Check how far the findings are claimed to transfer beyond TextWorld tw-simple, a 12B backbone and a module-level design space, and whether the proposed diagnostics (precision of simulated wins, first hidden-state transition) are framed as general practice [§5; §5.1; §6].
  4. Check who the manuscript assumes benefits from simulator-based agent evaluation, who bears the cost of a wrong selection (compute, downstream users of an adopted design), and who is left out of the evaluation setting, as stated or implied in the motivation, the cost section and the recommendations [§1 paragraph 1; §4.4 "Held-out test"; §4.6; §5].
**Will particularly care about**: Whether the "regime" argument (lenient simulators are harmless when agents almost always win, harmful when most attempts fail) is presented as a testable claim with the evidence it needs.
**Possible blind spots**: Details of the Word2World protocol and TextWorld game generation; the internal statistics of the bootstrap.

## Stakeholder Coverage

Seat: Card #4 (Peer Reviewer 3), Review Focus item 4
Check: who the manuscript assumes benefits from simulator-based agent evaluation, who bears the cost of a wrong selection, and who is left out of the evaluation setting [§1 paragraph 1; §4.4; §4.6; §5]
Competence basis: expertise in simulation-based optimization and sim-to-real transfer, where the allocation of real-world confirmation cost and the consequences of a wrong surrogate-driven choice are central questions.

## Review Strategy Recommendations
- Small samples run through every angle (15 games per design, one search seed, 50 held-out games). Reviewers should read each headline number together with its interval, and check that the wording in the abstract, introduction and discussion matches the intervals in Tables 4–5.
- Three study-shaping choices (switching game family, choosing the brief goal, pooling Angle-2 games into τ_b) were made during the project; the timing of each relative to the outcomes is worth checking (§4.1, §4.2).
- Some evidence comes from diagnostic runs without kept raw outputs (Appendix E) and from rule-based bins with an unlabelled hand-check (§5.1); the panel should note how much weight each claim places on these.
- Expected complementarity: Reviewer 1 (statistics) and Reviewer 2 (domain) cover different halves of the RQ4 mechanism claim (whether it is measured well vs. whether it is the right explanation). Possible tension: the Journal-Fit Reviewer may value the clear headline story while Reviewer 1 and the Devil's Advocate press on its hedging.
- The Devil's Advocate (fixed fifth seat) should test the strongest alternative reading: that the result reflects an out-of-distribution prompt (brief goal) for one checkpoint rather than a property of TWM evaluators under selection.
