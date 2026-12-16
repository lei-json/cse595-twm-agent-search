contract_role: perspective

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: warn
trigger: "The core concepts are usable but adjacent-field links are thin or missing"

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Reviewer Identity

Peer Reviewer 3 (Perspective), Reviewer Configuration Card #4: a researcher in simulation-based optimization and sim-to-real transfer (operations-research ranking-and-selection and robotics simulators), who asks when a cheap surrogate can be trusted to choose among alternatives and how much real-world confirmation budget to keep. I also hold the panel's Stakeholder Coverage check (Card #4, Review Focus item 4). I am an outsider to the Word2World protocol and TextWorld game generation. I read the paired-engine design as a simulation-optimization experiment and leave the bootstrap internals to the methodology seat.

### Overall Recommendation

Major Revision (perspective seat only; the synthesizer decides). The core measurement findings hold up from my vantage point. The practical guidance and the transfer claims built on them do not yet follow from the evidence.

### Confidence Score

3. I am confident on the ranking-and-selection, multi-fidelity and reality-gap points, and less so on NLP-venue conventions for discussion sections.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status

`NOT_CALIBRATED`

### Summary Assessment

The manuscript asks whether a frozen text world model (TWM) can stand in for the real TextWorld engine when an automated agent-design search selects on its scores. It pairs every simulated game with a real game on the same seed and separates evaluator error, selection bias and adaptive shift over four angles. The main finding is that evaluator error dominates: a +0.45 mean optimism, a rank correlation with the real scores that is inversely related, and a precision of 0.11 for simulated wins. To a reader from simulation optimization the experiment is well built. Paired seeds play the role of common random numbers, and the hidden real log is an honest reality check that most surrogate-guided search papers lack. The optimizer's-curse framing is also defined correctly. The weaknesses lie where the paper turns its measurements into guidance for neighbouring fields. First, the screen-then-confirm recommendation is contradicted by the paper's own inversely related ranking. Second, the best-of-N split counts selection on persistent, design-level simulator error as "simulator error". Third, the "regime" reconciliation with Word2World is asserted rather than tested, though the paper's own counts would let it be tested as a base-rate effect. Fourth, the stakeholder analysis counts only compute as the cost of a wrong selection. It also leaves out the parties the motivation names, who cannot run the real environment. All of these can be fixed with the existing logs and with rewriting, so I recommend Major Revision for this seat. D4 is scored warn because the core concepts are usable and the links to adjacent fields are thin.

### S1: Paired-seed design with a hidden real log

Every simulated game has a real twin on the same seed, and the sim arm's designs are also played in a real-engine log the search never reads. In simulation-optimization terms this is common random numbers plus an out-of-loop validation channel. That is exactly what makes the error decomposition and the targeted replay (48 of 50 gaps reproduced) auditable. Readers from surrogate-assisted optimization can reuse this protocol directly.
**Evidence Anchor**: text: §1 Research question "Every simulated score is paired with a real-engine outcome on the same game."

### S2: Optimizer's curse imported with its correct meaning

The paper defines selection bias as optimism that persists even for an unbiased evaluator. This matches the decision-analysis source it cites, so a decision-analysis or OR reader will not be misled about what (ii) means.
**Evidence Anchor**: text: §1 item (ii) "The maximum of noisy scores is optimistic even for an unbiased evaluator"

### S3: Decision-relevant validation proposed in place of average accuracy

The recommendation to validate a TWM on the events a selection decision depends on is the same lesson clinical trial methodology learned about surrogate endpoints ("a correlate does not a surrogate make"). The two concrete diagnostics are actionable, and the Llama checkpoint result (better next-state accuracy, worse evaluator) is a clean, transferable illustration.
**Evidence Anchor**: text: §5 Accuracy is not evaluator validity "We recommend that TWM-based evaluation report both, alongside exact-match accuracy."

### S4: The practitioner's cost of a wrong selection is made concrete

The held-out paragraph names who pays for trusting the simulator: the adopting practitioner, at 1.9x the agent calls for no measurable gain. Few surrogate-search papers quantify the downstream cost of a wrong pick.
**Evidence Anchor**: text: §4.4 Held-out test "A practitioner trusting the simulated 0.80 would have adopted a design that makes"

### S5: Cost conclusion scoped to the environment studied

The cost section does not claim savings the data cannot support, and it limits its "no saving" verdict to this environment.
**Evidence Anchor**: text: §4.6 "For this environment, the simulator saves no cost and adds bias."

### W1: The screen-then-confirm recommendation is contradicted by the paper's own ranking result and is not tied to ranking-and-selection practice

**Problem**: Discussion direction (3) recommends screening designs in the simulator, confirming finalists in the real engine, and sizing the real budget "by the B−C gap rather than the A−B gap". Two-stage screen-and-select procedures from ranking and selection (e.g., Nelson et al., 2001) and multi-fidelity methods (Peherstorfer et al., 2018) work only when the cheap stage keeps the true best with a controlled probability. Here the cheap stage's ranking is inversely related to the real one. From Table 1 (30 games), the real-best designs d02 and d04 (both .20) rank 11th and 10th of 12 in simulation. A top-4 simulator screen would keep d06, d09, d07 and d12 (real .07–.13) and discard both real-best designs, and no confirmation budget can recover a design the screen has already removed. Also, B−C is a bias magnitude. In R&S the second-stage budget is set by the variance of real outcomes and by the indifference-zone gap among survivors, not by the surrogate's mean bias. As written, the rule has no derivation.
**Evidence Anchor**: text: §5 What would make a TWM usable as a scorer? "Use the simulator to screen designs and confirm the finalists in the real environment"
**Why it matters**: This is the paper's main actionable guidance, and practitioners will read it as following from the evidence. On these data, applying it would make selection worse than a random pick.
**Suggestion**: Make direction (3) explicitly conditional on directions (1) and (2) having produced a positively rank-correlated simulator. Report, from the existing Angle-1/2 logs, the probability that a top-k simulator screen keeps the real-best design (k = 2, 4, 6). Replace "sized by B−C" with a statement tied to R&S (screening needs a bound on the surrogate's ranking error; the confirmation budget depends on real-outcome variance), or drop the sizing rule.
**Severity**: Major
**Confidence**: 4 — core expertise: ranking-and-selection and multi-fidelity optimization

### W2: The best-of-N split counts selection on persistent design-level error as "simulator error"

**Problem**: In decision analysis the optimizer's curse acts on all estimation error, including the part that is design-specific and persists across games. The A−B term removes only the game-to-game noise, because a design whose simulated score is high due to a persistent, design-level simulator error keeps that advantage on fresh games. In Table 5, B rises with N (.53, .56, .57) while C stays at .14. The fresh-game pool mean of simulated success implied by Table 1 is about .48 (2×.52 − .56), so at N=8 the selected design's B exceeds the pool by roughly 0.07–0.10. Part of the "+0.44 simulator error" is therefore selection acting on design-level bias. The headline "about twice the selection bias" overstates the ratio of non-selection error to selection error. (These numbers come from rounded table values. The methodology seat owns the exact quantification.)
**Evidence Anchor**: table: Table 5 (best-of-N decomposition) — B column .53/.56/.57 rises with N while C stays .14, so B−C grows from +.38 to +.44
**Why it matters**: Readers from OR and decision analysis will read "selection bias" as all selection-induced optimism. With the current wording they will misjudge how much a better selection procedure (e.g., shrinkage or winner's-curse corrections) could recover. The abstract repeats the ratio.
**Suggestion**: Split B−C into the pool-mean simulator bias (no selection) and the excess at the selected design, B − mean(B over the pool). Report A−C as the total post-decision disappointment, and qualify the "twice" ratio accordingly.
**Severity**: Major
**Confidence**: 3 — core expertise: optimizer's curse and R&S; computed from rounded table values

### W3: The "regime" reconciliation with Word2World is asserted rather than tested, and over-generalises to design search

**Problem**: The paper explains the conflict with Word2World's near-parity by a regime difference: lenient simulators cost nothing when agents almost always win. It then states that design search in general operates in the high-failure regime "where designs differ". This rests on a two-point comparison that also differs in goal wording, agents and prompt distribution. The paper's own Limitations also note that the real scores are compressed at the floor (0.00–0.20), so here the designs barely differ in reality. Diagnostic-test theory offers a testable form of the claim. From the reported counts, the simulator's sensitivity is about 21/47 ≈ 0.45 and its false-win rate about 167/313 ≈ 0.53. With those rates, the precision of a simulated win is about 0.11 at the observed 13% real success rate and about 0.99 at a 99% success rate. The regime story is therefore a prevalence (base-rate) effect, as with positive predictive values (Altman & Bland, 1994). It holds only if sensitivity and false-win rate carry over between regimes, and that can be checked.
**Evidence Anchor**: text: §4.7 "Ours is the regime a design search operates in, where designs differ and most attempts fail."
**Why it matters**: This is the explanation the paper offers for its main disagreement with published work, and the basis of the "accuracy is not evaluator validity" thesis. A general statement about "the regime a design search operates in" asserts an unsupported external fact about other design-search settings.
**Suggestion**: Restate the regime claim as a base-rate hypothesis and report sensitivity and specificity next to precision. Check whether they stay stable across conditions already in hand (dev pilot at 40% real success; detailed-goal configuration; per-design or per-seed strata). Then soften "the regime a design search operates in" to the conditions actually observed.
**Severity**: Major
**Confidence**: 3 — adjacent field: diagnostic-test evaluation applied to binary win labels

### W4: The proposed diagnostic depends on prevalence, so it does not transfer as stated

**Problem**: "Precision of simulated wins" is a positive predictive value. Its value depends on the real success rate of the agents being evaluated, so a single number such as 0.11 cannot serve as a portable threshold across tasks or backbones of different difficulty.
**Evidence Anchor**: text: §5 Accuracy is not evaluator validity "The first is the precision of simulated wins on the agent's"
**Why it matters**: The recommendation is framed as general practice for TWM-based evaluation. Adopters working at different success rates would read the same simulator very differently.
**Suggestion**: Recommend reporting sensitivity, specificity (or likelihood ratios) and the real base rate next to precision, all on the agent's own free-running trajectories.
**Severity**: Minor
**Confidence**: 4 — adjacent field: diagnostic-test evaluation

### W5: Stakeholder coverage: the motivating beneficiaries are the ones the recommendations leave out

**Problem**: The motivation names designers whose target environments are slow, expensive or unsafe. The study environment is nearly free (0.34 s per game), and the recommendations presuppose cheap access to the real engine ("confirm the finalists in the real environment"; "Pair everything and log a hidden real score"). The cost of a wrong selection is counted only as compute (agent calls, tokens). In the unsafe settings the motivation invokes, that cost also falls on downstream users or third parties affected by the adopted agent, and real-environment confirmation may be impossible or rationed. Those practitioners are the ones most dependent on simulator scores, and they get no guidance.
**Evidence Anchor**: text: §1 paragraph 1 "When the target environment is slow, expensive, or unsafe to explore, this cost limits what can be searched."
**Why it matters**: The practical implications serve the party that least needs a simulator. The premise about who benefits from simulator-based evaluation is not examined against the study's own findings. (I flag this premise for the argumentative-coherence seat without scoring D3.)
**Suggestion**: Add a short paragraph that names who benefits, who bears the cost of a wrong selection beyond compute, and what the findings imply for practitioners with little or no real access (e.g., report the precision and hidden-state diagnostics on whatever small real sample can be afforded, as in sim-to-real practice).
**Severity**: Minor
**Confidence**: 4 — core expertise: sim-to-real transfer where real trials are rationed

### W6: An unsupported transfer claim to expensive environments

**Problem**: The cost section concludes that where the real environment is far more expensive, "the bias we measure would still apply". The paper did not measure any such environment or simulator. Bias is a property of a particular simulator–task pair, and the Limitations section itself restricts the study to one game family and one simulator family.
**Evidence Anchor**: text: §4.6 "and there the bias we measure would still apply"
**Why it matters**: Readers from robotics or OR who work with expensive environments may cite this as evidence that learned simulators are biased in their settings.
**Suggestion**: Rephrase as a hypothesis ("we expect similar failure modes where hidden state is not given to the simulator; this is untested").
**Severity**: Minor
**Confidence**: 4 — core expertise: sim-to-real transfer

### W7: The cost comparison mixes designs when a paired comparison is available

**Problem**: Table 7 pools 1,025 real and 545 simulated games from different design sets, and the text admits the columns mix designs. Angle 1 already gives 180 same-design, same-seed games per engine, the natural paired comparison. Cost components that matter to an adopter (GPU hours to serve the simulator against CPU-only TextWorld; paid meta-agent API calls) are also not separated.
**Evidence Anchor**: text: §4.6 "the two columns also mix different designs"
**Why it matters**: The "saves no cost" verdict probably survives, but a practitioner cannot transfer the per-game numbers to their own cost structure.
**Suggestion**: Add a paired Angle-1 cost row and a short breakdown of cost per resource type.
**Severity**: Minor
**Confidence**: 3 — adjacent field: simulation-optimization cost accounting

### W8: Thin links to the reality-gap, ranking-and-selection and multi-fidelity literatures

**Problem**: The central phenomenon is an optimizer that exploits a simulator flaw: every design "walks through a door that should be locked". That is the classic reality gap studied in evolutionary robotics (Jakobi et al., 1995; Koos et al., 2013). Koos et al. found that the best solutions in simulation often exploit badly modelled phenomena, and they optimize a transferability measure jointly with simulated fitness. The screen-and-confirm proposal is a two-stage selection problem studied in R&S (Nelson et al., 2001) and multi-fidelity optimization (Peherstorfer et al., 2018). The accuracy-versus-validity lesson parallels surrogate-endpoint validation (Fleming & DeMets, 1996). None of these are connected. The links that are present (optimizer's curse, Goodhart, reward overoptimization) are correct but stop short of where the paper's recommendations go.
**Evidence Anchor**: absence: §2 Related Work and §5 Discussion — expected a connection to sim-to-real/reality-gap, ranking-and-selection or multi-fidelity surrogate literature; checked §1, §2, §5, §6 and custom.bib
**Why it matters**: Adjacent-field readers would recognise the problem immediately. Without these links the paper re-derives lessons those fields have already formalised, such as screening guarantees and transferability estimation, and misses ready-made fixes for its directions (1)–(3).
**Suggestion**: Add one Related Work paragraph and refer to it from the Discussion directions. Koos et al.'s transferability objective is a direct analogue of "calibrate success labels on agent trajectories".
**Severity**: Minor
**Confidence**: 4 — core expertise: reality gap and R&S

### Criterion-Bound Judgements

| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D4 cross_disciplinary_relevance: framing and definitions accessible | contract D4; Card #4 | MEETS | see S1, S2 | Error sources and metrics are defined in terms adjacent readers recognise | Outsider to Word2World specifics | no: already met |
| D4: interdisciplinary claims substantiated | contract D4; Card #4 focus 1, 3 | PARTLY_MEETS | see W1, W2, W3, W6 | Optimizer's curse used correctly, but the screen-and-confirm rule, the best-of-N split and the regime and transfer claims overreach | Values in W2 recomputed from rounded tables | yes: repairable by re-analysis of existing logs and rewriting |
| D4: implications usable by adjacent fields | contract D4; Card #4 focus 2 | PARTLY_MEETS | see S3, S4, W4, W7 | Diagnostics are actionable but depend on prevalence; cost is not paired | none identified | yes: repairable |
| Stakeholder coverage (benefit / cost / left out) | Card #4 focus 4 | PARTLY_MEETS | see S4, W5 | Practitioner compute cost is named; third-party cost and practitioners without real access are not | Judgement about implications only, not about measurements | no: improves implications, core claims unaffected |
| Links to adjacent literatures | contract D4; Card #4 focus 1 | PARTLY_MEETS | see W8 | Reality gap, R&S, multi-fidelity and surrogate endpoints are missing | Literature completeness proper belongs to the domain seat | no |

### Coverage note on manuscript integrity

I found no text in the manuscript addressed to reviewers or attempting to instruct the review. The AI-assistance disclosure is present and specific.

### Detailed Comments

#### Assumption Audit
- **Explicit assumptions**: Next-state accuracy is assumed to be a weak proxy for evaluator validity. The paper tests this directly (Llama checkpoint) and the test holds up. The brief goal is defended as "a small, realistic shift". From a sim-to-real standpoint that is plausible, but it is the very change that removes the hidden state, so the result is about this simulator under this prompt shift (the devil's-advocate seat may press this further).
- **Implicit assumptions**: (a) That a practitioner can always fall back on the real environment; see W5. (b) That bias measured on one simulator–task pair carries over to expensive environments; see W6. (c) That design search operates in a high-failure regime; see W3.
- **Paradigmatic assumptions**: The study treats the simulator as a fixed black-box scorer. Sim-to-real practice usually treats the simulator as something to be co-adapted (domain randomisation, transferability objectives). Saying this explicitly would point to fixes beyond direction (1).

#### Cross-Disciplinary Connections
- **Parallel research**: The evolutionary-robotics reality gap (Jakobi et al., 1995; Koos et al., 2013) documents the same "optimizer exploits simulator flaw" pattern, here the locked door. Surrogate-endpoint validation in clinical trials (Fleming & DeMets, 1996) parallels "accuracy is not evaluator validity".
- **Borrowing opportunities**: R&S screening guarantees (Nelson et al., 2001); multi-fidelity frameworks that keep the high-fidelity model in the loop for guarantees (Peherstorfer et al., 2018); the vocabulary of diagnostic-test predictive values (Altman & Bland, 1994) for the win-label analysis.
- **Methodological borrowing**: A transferability estimate, learned from a small number of paired real games and used as a second objective (as in Koos et al.), is a concrete alternative to fully trusting or fully discarding the TWM.

#### Practical Impact
- **Real-world application**: The clearest takeaway, "validate on the decision-relevant events", is sound and cheap to adopt. The screen-and-confirm guidance is not yet safe (W1).
- **Implementation feasibility**: The paired-seed, hidden-log protocol needs real access. It is cheap here and may be infeasible exactly where TWMs are motivated.
- **Stakeholders**: Beneficiaries assumed are agent designers facing costly environments. Cost bearers named are practitioners' compute budgets. Left out are downstream users of an adopted design and practitioners with little or no real-environment access (W5).

#### Broader Implications
- **Ethical dimensions**: In safety-relevant settings, a lenient simulator that awards false wins (55 of 57 label errors in replay are false wins) is a safety risk, not only a cost overhead. One sentence would make this visible.
- **Social impact**: No direct societal claims are made; none needed beyond W5.
- **Future directions**: Test whether sensitivity and specificity of simulated wins stay stable across task difficulty (W3). Evaluate a transferability-weighted selection rule. Test hidden-state conditioning as an analogue of domain randomisation.

### Cross-Disciplinary Reading Recommendations
- Jakobi, Husbands & Harvey (1995), "Noise and the reality gap: The use of simulation in evolutionary robotics", ECAL 1995, LNCS 929: the original statement of simulator exploitation by optimizers.
- Koos, Mouret & Doncieux (2013), "The Transferability Approach: Crossing the Reality Gap in Evolutionary Robotics", IEEE Transactions on Evolutionary Computation: optimize simulated fitness jointly with an estimated transferability.
- Nelson, Swann, Goldsman & Song (2001), "Simple Procedures for Selecting the Best Simulated System When the Number of Alternatives is Large", Operations Research 49(6): combined screening and selection with guarantees.
- Peherstorfer, Willcox & Gunzburger (2018), "Survey of Multifidelity Methods in Uncertainty Propagation, Inference, and Optimization", SIAM Review 60(3): keeping the high-fidelity model in the loop.
- Fleming & DeMets (1996), "Surrogate End Points in Clinical Trials: Are We Being Misled?", Annals of Internal Medicine 125(7): correlation with the true outcome is not validity for decisions.
- Altman & Bland (1994), "Diagnostic tests 2: Predictive values", BMJ 309: why precision depends on prevalence (W3, W4).

~~~yaml suggested-references
- title: "Noise and the reality gap: The use of simulation in evolutionary robotics"
  authors: ["Jakobi, N.", "Husbands, P.", "Harvey, I."]
  year: "1995"
  doi: "10.1007/3-540-59496-5_337"
  arxiv_id: null
- title: "The Transferability Approach: Crossing the Reality Gap in Evolutionary Robotics"
  authors: ["Koos, S.", "Mouret, J.-B.", "Doncieux, S."]
  year: "2013"
  doi: "10.1109/TEVC.2012.2185849"
  arxiv_id: null
- title: "Simple Procedures for Selecting the Best Simulated System When the Number of Alternatives is Large"
  authors: ["Nelson, B. L.", "Swann, J.", "Goldsman, D.", "Song, W."]
  year: "2001"
  doi: "10.1287/opre.49.6.950.10019"
  arxiv_id: null
- title: "Survey of Multifidelity Methods in Uncertainty Propagation, Inference, and Optimization"
  authors: ["Peherstorfer, B.", "Willcox, K.", "Gunzburger, M."]
  year: "2018"
  doi: "10.1137/16M1082469"
  arxiv_id: "1806.10761"
- title: "Surrogate End Points in Clinical Trials: Are We Being Misled?"
  authors: ["Fleming, T. R.", "DeMets, D. L."]
  year: "1996"
  doi: "10.7326/0003-4819-125-7-199610010-00011"
  arxiv_id: null
- title: "Diagnostic tests 2: Predictive values"
  authors: ["Altman, D. G.", "Bland, J. M."]
  year: "1994"
  doi: "10.1136/bmj.309.6947.102"
  arxiv_id: null
~~~

### Questions for Authors
1. From the existing Angle-1/2 logs, how often does a top-k simulator screen (k = 2, 4, 6) keep a real-best design? Does direction (3) survive that check?
2. If B−C is split into the pool-mean simulator bias and the excess at the selected design, how much of the +0.44 at N=8 is selection on design-level error?
3. Do the sensitivity and specificity of simulated wins stay roughly stable between the brief-goal study, the dev pilot and the detailed-goal configuration? That would turn the regime argument into a tested claim.
4. What guidance does the study give a practitioner who can afford only a handful of real episodes, the setting the introduction motivates?

### Minor Issues
- Abstract: "about twice the selection bias" should be qualified in line with W2.
- §4.6: report the GPU-hour cost of serving the simulator separately from the agent's.
- §5 direction (3): define "finalists" (top-k? threshold?) so the rule can be implemented.
