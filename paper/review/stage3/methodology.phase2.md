contract_role: methodology

## Dimension Scores

### D1: methodology_rigor
score: block
block_class: repairable
trigger: "a headline conclusion rests on a point estimate with no interval or test"

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: warn
trigger: "wording overreaches the evidence in secondary claims"

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

Peer Reviewer 1 (methodology). Identity per Configuration Card #2: statistician working on paired evaluation designs, resampling inference for small ML benchmarks, rank-correlation uncertainty and ranking-and-selection bias. Calibration status: NOT_CALIBRATED. No venue criteria were bound, so I make no venue-alignment claim.

Summary assessment. This is a carefully engineered paired measurement study. Every simulated game has a real twin on the same seed. Seed splits are frozen and disjoint, success is the engine's flag only, and the search arm's designs are also scored in a hidden real log that the search never reads. Most headline quantities come with paired-bootstrap intervals that resample games, which is the right unit. Within the paper's own procedure I could recompute most reported numbers from the committed logs and scripts: Table 1 rates, tau_b of -0.41 (15 games) and -0.545 (30 games), the 21/167/26/146 win confusion table, phi = -0.0585, the Angle-2 A, B and C values, the 2.2-3x ratios, and the Angle-3 means and tau_b = 0.128.

The weaknesses are in inference, not bookkeeping:
- The paper's central comparison, that simulator error is about twice the selection bias, is a ratio of two point estimates. It has no interval or test. When I bootstrap the contrast with the paper's own code, the interval includes zero at every N.
- At 30 games, the 12 designs' real success rates are statistically indistinguishable from one another. So the "inverted ranking" is measured against a real ranking that is mostly noise.
- The 30-game tau_b that "just excludes zero" comes from pooling games that were collected for Angle 2. The paper does not say this pooling was pre-specified.
- Several secondary claims are worded as established effects or established absences: the Llama "more accurate yet worse evaluator" generalisation, "no better than" on held-out, phi as "no information", and "no behavioural shift". Their intervals or designs do not support that wording.

All of these can be repaired with analyses the committed logs already allow, so I score D1 block (repairable) and D3 warn.

Statistical reporting judgement (Step 4a; criterion source: statistical_reporting_standards.md sections 1 and 4):

| Criterion | Judgement | Basis |
|---|---|---|
| Effect sizes | MEETS | Gaps, rates, tau_b and differences are reported as effect sizes |
| Confidence intervals | PARTLY_MEETS | Intervals on components; none on the decisive contrast (W1), phi (W6), sim-vs-hidden tau_b (section 4.4) or Figure 1 points |
| Power / Type II | PARTLY_MEETS | Section 5.1 acknowledges small samples, but absence claims are not tied to detectable-effect sizes (W5, W14) |
| Unit of resampling | MEETS | Games resampled, designs fixed; search and fresh games resampled separately in Angle 2 |
| Multiplicity / forking paths | PARTLY_MEETS | Pooling (W3), goal wording (W11) and sample-size mixing in the abstract (W13) |
| Reproducibility | PARTLY_MEETS | Study logs and scripts complete; diagnostic runs not kept (W9); run-to-run nondeterminism unquantified (W7) |

### S1: Paired design with a hidden real log for the search arm
**Evidence Anchor**: text: §3.4 Angle 3 "every one of its designs is also played in the real engine into a log the search never reads"
Pairing every simulated game with a real twin on the same seed removes game-difficulty variance from every sim-real comparison. The hidden log lets the paper measure what a simulator-guided search actually buys without contaminating the search. This is the design choice that makes the three-way error decomposition possible at all.

### S2: Frozen, disjoint seed splits with an engine-only success definition
**Evidence Anchor**: text: §3.1 "Seeds come from frozen, disjoint splits"
The four splits keep design selection (search), luck estimation (fresh), and the final test (test) on separate games. The won-flag-only success definition removes judge subjectivity. Both are what the Angle-2 decomposition needs.

### S3: Resampling at the correct unit
**Evidence Anchor**: text: §3.4 Angle 1 "from a paired bootstrap that resamples"
Games are shared across designs, so resampling games (not design-game cells) keeps the cross-design dependence intact. Angle 2 resamples search and fresh games separately while keeping B and C paired on the same fresh games (confirmed in `stats/selection.py`). The tau_b variant and the expectation over argmax ties in the regret are appropriate for heavily tied success rates.

### S4: Protocol validation against an oracle and committed, rebuildable logs
**Evidence Anchor**: text: §3.2 "an oracle that answers from the real engine in this exact format reproduced every real outcome"
The oracle check separates protocol bugs from simulator errors. I could regenerate the main Angle-1, Angle-2 and Angle-3 quantities from the committed `runs/` logs with the repository code, which supports the reproducibility claim for the study runs.

### S5: Candid disclosure of deviations
**Evidence Anchor**: text: §5.1 "The meta-agent prompt still described the original task"
The paper discloses the reduced study size, the game-family switch, the stale meta-agent prompt, the unlabelled hand-check sample and the unkept diagnostic outputs. That makes the weaknesses below auditable.

### W1: The headline contrast between simulator error and selection bias has no interval or test
**Severity**: Major
**Evidence Anchor**: text: §4.3 "Simulator error is 2.2--3 times as large"
**Confidence**: 4 — recomputed with the repository's own `stats/selection.py` functions on the committed `angle1_search` and `angle2_fresh` outcomes
**Problem**: The abstract ("about twice the selection bias"), the RQ2 heading ("simulator error outweighs selection bias") and the Discussion ("a third to a half of the size") all rest on the ratio of two point estimates. Each component has its own interval: B-C excludes zero, and A-B touches it. But the claim is about their difference, and no interval or test is given for it. I bootstrapped (B-C)-(A-B) jointly within the same replicates (2,000 replicates resampling search and fresh games separately, 300 subset draws each). The 95% percentile intervals are [-0.15, 0.63] at N=2, [-0.23, 0.63] at N=4 and [-0.35, 0.66] at N=8. The share of replicates with the contrast at or below zero is 0.12, 0.18 and 0.27.
**Why it matters**: The ordering of error sources is the answer to RQ2 and part of the abstract's first claim ("Evaluation error dominates"). Overlapping component intervals do not establish an ordering, and here the contrast itself is unresolved at 15 games per design. The qualitative point survives: the Angle-1 gap is present before any selection, with an interval far from zero. The quantitative "about twice" does not.
**Suggestion**: Report the paired-bootstrap interval of (B-C)-(A-B), or of the ratio, from the same replicates. Reword "about twice" and "outweighs" to say the point estimate is larger but the difference is not resolved at this sample size. Base "Evaluation error dominates" on the Angle-1 gap argument, which does not need the contrast.

### W2: The real success rates of the 12 designs are not shown to differ, so "inverted ranking" lacks a real ranking to invert
**Severity**: Major
**Evidence Anchor**: text: §4.2 "The simulator's favourite designs are the real engine's worst."
**Confidence**: 4 — chi-square homogeneity test computed on the committed 30-game real outcomes
**Problem**: At 30 games per design, real wins range from 2 to 6 per design (47 in total). A chi-square test of equal real success across the 12 designs gives chi-square(11) = 4.97, p = 0.93 (my computation; the paper reports no such test). The real "ranking" against which tau_b and regret are computed is statistically indistinguishable from a 12-way tie. The paper describes this as a floor effect in §5.1, yet the abstract, the introduction and §4.2 interpret tau_b as the simulator ordering designs against their real quality ("inversely related", "favourite designs are the real engine's worst").
**Why it matters**: A significantly negative tau_b against a near-null real ranking says the simulator's scores anti-correlate with the realised wins on these 30 games. It does not show that the simulator prefers worse designs. The RQ1 interpretation and the regret figure both depend on that distinction.
**Suggestion**: Report a heterogeneity test (or a between-design variance-component estimate) for the real scores. Add a permutation null for tau_b that permutes design labels within games. Rephrase RQ1 as "the simulator's ranking does not track, and on these games anti-correlates with, realised real outcomes". Keep "the real engine's worst" only if real differences can be shown.

### W3: The significant 30-game tau_b comes from pooling games collected for Angle 2, and this is read as confirmatory
**Severity**: Major
**Evidence Anchor**: text: §5 "pooling the Angle-2 games showed that the negative rank correlation is real"
**Confidence**: 4 — bootstrap distribution re-generated from the committed logs; no pre-specification statement found in §3.4, §4.2 or §5.1
**Problem**: The planned Angle-1 analysis (15 search games) gives tau_b = -0.41 with an interval of [-0.62, +0.17]. The pooled 30-game figure, which "just excludes zero" ([-0.65, -0.03]), is what the abstract reports. The paper does not state that this pooling was planned before the 15-game result was seen, and the fresh games also feed Angle-2's B and C. Re-running the bootstrap, I find a replicate mean of -0.37 against a point estimate of -0.545. The percentile interval is therefore strongly skewed, and only 1.9% of replicates are at or above zero. With B = 1000 and the point estimate near the lower bound, the "excludes zero" verdict depends on a few tail replicates and on the interval method. The fresh-only 15 games alone give tau_b = -0.45, which is directionally consistent.
**Why it matters**: The rank-inversion claim in the abstract is a single post hoc pooled interval that barely excludes zero, presented as confirming the effect ("showed ... is real").
**Suggestion**: State whether pooling was pre-specified. Report the search-only and fresh-only tau_b with intervals side by side as two replications. Use a BCa or permutation interval and more replicates. Describe the 30-game result as exploratory, or as consistent across two disjoint game sets, rather than as proof.

### W4: The "accuracy does not predict usefulness" generalisation rests on two checkpoints and an accuracy gap that the paper itself attributes mostly to paraphrase
**Severity**: Major
**Evidence Anchor**: text: Abstract "Next-state accuracy did not predict usefulness as a selection signal."
**Confidence**: 4 — paired Llama-minus-Qwen difference recomputed from `angle1_search` and `angle1_llama_sim`; accuracy provenance from Appendix E
**Problem**: The comparison has n = 2 checkpoints. The "more accurate" side has three problems:
- The Llama checkpoint's 71.8% comes from a diagnostic run whose raw outputs were not kept (Appendix E).
- Word2World reports the two checkpoints as equally accurate (70.60 vs 70.45, Table 8).
- The paper attributes most of Qwen's 8-point shortfall to paraphrased flavour text, that is, to the metric rather than to real errors (§3.2, Appendix A).

The optimism difference itself is solid: on the same 15 games, the paired Llama-minus-Qwen simulated success is +0.16, 95% CI [0.07, 0.24] (my computation). But the Llama tau_b of -0.35 [-0.69, +0.36] is described as "again negatively related", although its interval spans zero and much of the positive range.
**Why it matters**: The closing sentence of the abstract and of the conclusion generalises from a two-point comparison whose x-axis difference may be a measurement artefact.
**Suggestion**: Report the paired optimism difference with its interval. Describe Llama's tau_b as inconclusive. Rephrase the claim as "a checkpoint at least as accurate on the training distribution was a more optimistic evaluator". Keep the Llama accuracy run's outputs, or drop the number.

### W5: The held-out result is worded as equivalence in the abstract
**Severity**: Minor
**Evidence Anchor**: text: Abstract "on 50 held-out games it was no better than a ReAct baseline"
**Confidence**: 4 — interval read from Table and `runs/heldout/heldout_results.csv`
**Problem**: The paired difference is +0.02 [-0.04, +0.10]. That interval does not exclude a 10-point gain, which would be a 50% relative improvement over d01's 0.20. Section 4.4 correctly says "no detectable improvement". The abstract says "no better", which reads as an established absence.
**Suggestion**: Use the §4.4 wording in the abstract, and report the smallest gain the 50-game test could detect.

### W6: "Carry no information" is read off a point estimate of phi with no interval and with clustered observations
**Severity**: Minor
**Evidence Anchor**: text: §1 "its game-level win labels carry no information about real wins"
**Confidence**: 4 — phi and precision re-bootstrapped over the 30 shared games
**Problem**: The 360 pairs are 12 designs × 30 shared games, not 360 independent units. A game-level (cluster) bootstrap gives phi 95% [-0.26, +0.16] and precision of simulated wins [0.02, 0.25] (my computation). The data are consistent with no association, but also with a weak positive one. The coin analogy is apt for the point estimate: precision of 0.11 against a base rate of 0.13.
**Suggestion**: Report intervals for phi and precision using games as the resampling unit, and word the claim as "no detectable association".

### W7: Run-to-run nondeterminism at temperature 0 is asserted to be rare but not measured, and the paper reports two different counts for the same condition
**Severity**: Minor
**Evidence Anchor**: table: Table 3, row tw-simple brief goal (used), column Real
**Confidence**: 4 — the two counts come from separate committed runs (`runs/zz_twsimple_brief`: 7/20; `runs/pilot_google-gemma-4-12b-it`: 8/20)
**Problem**: d01 on the same 20 dev seeds with the brief goal in the real engine is reported as 7/20 (Table 3) and as 8/20, "inside our pre-set 40--70% band" (§3.3). The pilot gate passed at its exact lower edge; the other run of the identical condition would have failed it. Section 5.1 says batch non-invariance changes a token "rarely". Here it changed a game outcome in 1 of 20 games, and the game bootstrap does not include this source of variance.
**Suggestion**: Reconcile the two counts in the text. Quantify run-to-run variance by replaying one Angle-1 design-game block twice, and report it as an additional variance component or as a sensitivity check on the intervals.

### W8: The targeted-replay sample is the first 50 of 122 candidates and is conditioned on outcome, yet Table 8 sets it beside an unconditional rate
**Severity**: Minor
**Evidence Anchor**: text: §3.4 Angle 4 "the action sequences of up to 50 games that the sim arm won in simulation and lost in reality are replayed verbatim"
**Confidence**: 4 — candidate count from the committed sim-arm and hidden-run episodes; selection rule from `scripts/run_angle4.py` (first `--limit` in log order)
**Problem**:
- The sim arm has 122 sim-win/real-loss pairs (of 131 simulated wins). The replay used the first 50 in log order, which covers only the initial designs and generation 1. The paper does not state the total or the selection rule.
- The "2 of 50" row in Table 8 is conditioned on a real loss. It is therefore not comparable to Word2World's unconditional 91.58% plan-execution rate, which is placed beside it, even though the table's footnote discloses the conditioning.
**Suggestion**: Replay all 122 candidates, or a random sample, and report the denominator. For Table 8, report an unconditional figure: the share of all simulated wins whose action sequence wins in the real engine.

### W9: Diagnostic results without kept raw outputs carry argumentative weight, and one of them conflicts with a logged result
**Severity**: Minor
**Evidence Anchor**: text: Appendix E "their raw outputs were not kept, except the Qwen validation run"
**Confidence**: 3 — based on the manuscript's own statements; the unkept runs cannot be inspected by design
**Problem**: The game-family switch, the Llama accuracy (used in W4) and most of Table 9 come from runs that cannot be re-audited. Appendix A also says the Qwen checkpoint, "fed real observations, ... rarely marks a win" (0/10 tw-simple walkthroughs). Yet the logged Angle-4 teacher-forced replay produced 55 false wins (Table 6), and the custom-game teacher-forced test marked 11/20. Without the raw outputs, the reader cannot tell whether goal wording or another setting differed.
**Suggestion**: State the goal wording and settings of each Table 9 test. Mark unkept results as such in Table 9. Avoid using unkept results as premises for headline claims.

### W10: Monte Carlo settings of the Angle-2 bootstrap are thin
**Severity**: Minor
**Evidence Anchor**: text: §3.4 Angle 2 "Intervals come from 200 bootstrap replicates that resample search and fresh games separately."
**Confidence**: 4 — settings read from `runs/angle2_fresh/angle2_results.json` and `stats/selection.py`
**Problem**:
- With 200 replicates, each 2.5% tail rests on 5 replicates. The A-B lower bound at N=8 is -0.004, reported as "-.00", and is decided by those few replicates. Monte Carlo error is not reported.
- The 1,000 random N-subsets are drawn with replacement from 66 (N=2) or 495 (N=4, N=8) distinct subsets, which could be enumerated exactly.
**Suggestion**: Use 2,000 or more replicates, enumerate the subsets exactly, and report the Monte Carlo standard error of each interval endpoint.

### W11: The goal wording was chosen on dev after seeing both engines' outcomes, and the conclusion's scope does not carry this condition
**Severity**: Minor
**Evidence Anchor**: text: §4.1 "With it both engines win 20/20 dev games with d01, which leaves nothing to rank."
**Confidence**: 3 — timing inferred from the manuscript and run manifests; the reason given (a ceiling) is legitimate
**Problem**: The detailed goal gave perfect sim-real agreement for d01, and the brief goal gave a gap. Choosing the brief goal was reasonable, given the ceiling and the disjoint dev seeds. But the study's negative verdict is conditional on that choice. The Conclusion states the answer as "no" for "a released state-of-the-art TWM" without that condition. Section 5.1 acknowledges the shift, but the qualifier does not reach the conclusion.
**Suggestion**: Carry the condition into the abstract and conclusion: "with goals that omit hidden state". If budget allows, report all 12 designs under the detailed goal, or with an easier real task, to show whether the evaluator fails there as well.

### W12: The hidden-state mechanism is supported descriptively but not isolated
**Severity**: Minor
**Evidence Anchor**: text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are"
**Confidence**: 3 — methodological judgement; domain plausibility is outside my remit
**Problem**: First-step divergence and subgoal reach show that the simulated world lacks the lock-and-key subtask. They do not show that the goal's omission of hidden state is the cause rather than, for example, the checkpoint's prior under any free-running prompt. The isolating contrast would be the same designs with hidden state supplied, through the detailed goal or the game's initial facts. It exists only for d01 at ceiling (Table 3). The wording is appropriately hedged ("points to").
**Suggestion**: Run the 12-design Angle-1 block with the initial facts injected into the simulator's system message. Keep the brief goal for the agent, so that only the simulator's information changes.

### W13: The abstract mixes sample sizes, quoting the stronger number from each
**Severity**: Minor
**Evidence Anchor**: text: Abstract "The simulator overestimates every design by 45 points on average"
**Confidence**: 4 — both values are in Table 4
**Problem**: The abstract's gap (+0.45, 56% vs 11%) is the 15-game figure, while its tau_b (-0.55) is the 30-game figure. At 30 games the gap is +0.39 [+0.23, +0.55], and the 15-game tau_b interval includes zero. Each quoted number is the more favourable of its two sample sizes.
**Suggestion**: Quote both statistics at the same sample size, preferably the larger, or say explicitly which sample size each comes from.

### W14: The absence of behavioural shift is read off a descriptive comparison with no test
**Severity**: Minor
**Evidence Anchor**: text: §4.5 "Source (iii) is not what broke the evaluator here."
**Confidence**: 3 — design-level counts from §4.5; no interval or test reported
**Problem**: The hand-written and generated groups are compared by means of episode length, verb shares and rates, with 12 designs per group, no intervals and no equivalence margin. The Discussion's wording ("did not appear within three generations") is better scoped than §4.5's.
**Suggestion**: Bootstrap over designs, which are the unit of the search, and report intervals for the differences, or state an equivalence margin. Keep the scoped wording throughout.

### W15: The error-bin results lack validation, and the drift bin cannot fire by construction
**Severity**: Minor
**Evidence Anchor**: text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled."
**Confidence**: 3 — bin definitions from §3.4 Angle 4; counts from Table 6
**Problem**:
- The bins in Table 6 use exact text match, and flavour text is randomised. The "object/inventory" bin (different entities mentioned) may therefore absorb paraphrase.
- "Long-horizon drift" requires the first error at step 8 or later. With 9-17% exact-match accuracy, that bin is almost guaranteed to be empty.
- The hand-check that would validate the bins is unlabelled.
**Suggestion**: Label the 40-step sample and report per-bin agreement. Define drift relative to the first entity-level error rather than the first text mismatch.

Questions for authors:
1. Was the 30-game pooled tau_b specified before the 15-game result was seen?
2. What is the interval of (B-C)-(A-B) from your own replicates?
3. Under which goal wording were the Table 9 walkthrough tests run?
4. How were the 50 targeted-replay candidates chosen from the 122 available?

Further minor points, below the finding threshold: Figure 1 shows per-design points without intervals; Appendix A's step-accuracy summary skips step 3 (0.64); and "about ±7 points wide" for the held-out interval would read more clearly as "14 points wide, asymmetric".

## Arithmetic Receipts

### AR1
procedure_id: grim
evidence_anchor: text: §4.4 "On 50 unseen test games in the real engine, d01 wins 0.20"
reported_inputs: success rate 0.20; n = 50 test games; binary won outcome
assumptions: one binary outcome per game (success is the engine's won flag only, §3.1); n = 50 stated; rounding rule unstated
derivation: achievable values are k/50; 9/50 = 0.18, 10/50 = 0.20, 11/50 = 0.22; 10/50 lies inside the rounding interval
derived_value_or_range: 10/50 = 0.2000
comparison_rule: reported two-decimal value must contain at least one k/50 within its rounding interval; value is not on a .005 boundary so the rounding rule cannot change the verdict
rounding_interval: [0.195, 0.205)
nearest_achievable: 9/50 = 0.18, 10/50 = 0.20, 11/50 = 0.22
status: consistent

### AR2
procedure_id: grim
evidence_anchor: text: §4.4 "the sim arm's final design 0.22"
reported_inputs: success rate 0.22; n = 50 test games; binary won outcome
assumptions: one binary outcome per game (§3.1); n = 50 stated in §4.4; rounding rule unstated
derivation: achievable values are k/50; 11/50 = 0.22 lies inside the rounding interval
derived_value_or_range: 11/50 = 0.2200
comparison_rule: at least one k/50 inside the two-decimal rounding interval; not on a .005 boundary
rounding_interval: [0.215, 0.225)
nearest_achievable: 10/50 = 0.20, 11/50 = 0.22, 12/50 = 0.24
status: consistent

### AR3
procedure_id: grim
evidence_anchor: text: §4.2 "the simulator reports 188 wins and the real engine 47" "Only 21 games are won in both"
reported_inputs: precision of simulated wins 0.11; 188 simulated wins; 21 joint wins
assumptions: precision = joint wins / simulated wins as defined in §4.2; denominator 188 stated; rounding rule unstated
derivation: achievable values are k/188; 20/188 = 0.10638 and 21/188 = 0.11170 lie inside the interval; the stated counts give 21/188 = 0.11170
derived_value_or_range: 21/188 = 0.1117
comparison_rule: stated counts must yield a value inside the two-decimal rounding interval of the reported precision
rounding_interval: [0.105, 0.115)
nearest_achievable: 20/188 = 0.10638 (below 0.11), 21/188 = 0.11170 (above 0.11), 22/188 = 0.11702 (outside)
status: consistent

### AR4
procedure_id: grim
evidence_anchor: text: §4.2 "it recovers 45"
reported_inputs: recall of real wins 45%; 47 real wins; 21 joint wins
assumptions: recall = joint wins / real wins as described in §4.2; denominator 47 stated; integer-percent precision as printed; rounding rule unstated
derivation: achievable values are k/47; 21/47 = 0.44681 lies inside the interval; 20/47 = 0.42553 and 22/47 = 0.46809 lie outside
derived_value_or_range: 21/47 = 0.4468
comparison_rule: stated counts must yield a value inside the integer-percent rounding interval of 45%
rounding_interval: [0.445, 0.455)
nearest_achievable: 21/47 = 0.44681 (below 0.45), 22/47 = 0.46809 (above 0.45)
status: consistent

### AR5
procedure_id: grim
evidence_anchor: table: Table 1, row mean, column 15 games S_sim
reported_inputs: mean simulated success 0.56 over 12 designs; 15 games per design
assumptions: equal n of 15 games per design (Table 1 caption) so the mean of design rates equals total wins / 180; rounding rule unstated
derivation: achievable values are k/180; 100/180 = 0.55556 and 101/180 = 0.56111 lie inside the interval; the Table 1 column sums to 101/180
derived_value_or_range: 101/180 = 0.5611
comparison_rule: at least one k/180 inside the two-decimal rounding interval; not on a .005 boundary
rounding_interval: [0.555, 0.565)
nearest_achievable: 100/180 = 0.55556 (below 0.56), 101/180 = 0.56111 (above 0.56)
status: consistent

### AR6
procedure_id: grim
evidence_anchor: table: Table 1, row d06, column 30 games S_sim
reported_inputs: d06 simulated success 0.73; 30 games
assumptions: 30 games per design as stated in the Table 1 caption; binary outcome; rounding rule unstated
derivation: achievable values are k/30; 22/30 = 0.73333 lies inside the interval; 21/30 = 0.70 and 23/30 = 0.76667 do not
derived_value_or_range: 22/30 = 0.7333
comparison_rule: at least one k/30 inside the two-decimal rounding interval; not on a .005 boundary
rounding_interval: [0.725, 0.735)
nearest_achievable: 21/30 = 0.70, 22/30 = 0.7333, 23/30 = 0.7667
status: consistent

### AR7
procedure_id: grim
evidence_anchor: table: Table 6, row Won-flag accuracy, column d06
reported_inputs: won-flag accuracy 0.93; 300 steps replayed; 22 wrong success labels
assumptions: accuracy = correct won flags / steps replayed, one binary judgement per step (§3.4 Angle 4); rounding rule unstated
derivation: achievable values are k/300; 278/300 = 0.92667, 279/300 = 0.93000 and 280/300 = 0.93333 lie inside the interval; the stated counts give (300 - 22)/300 = 0.92667
derived_value_or_range: 278/300 = 0.9267
comparison_rule: stated counts must yield a value inside the two-decimal rounding interval of the reported accuracy
rounding_interval: [0.925, 0.935)
nearest_achievable: 278/300 = 0.92667, 279/300 = 0.93000, 280/300 = 0.93333
status: consistent

### AR8
procedure_id: grim
evidence_anchor: text: §4.4 "the hidden real mean moved 0.05"
reported_inputs: generation-3 mean hidden real success 0.12; 4 designs per generation; 15 games per design
assumptions: equal n of 15 games for each of the 4 generation-3 designs (§3.4 Angle 3), so the mean equals total wins / 60; rounding rule unstated
derivation: achievable values are k/60; 7/60 = 0.11667 lies inside the interval; 6/60 = 0.10 and 8/60 = 0.13333 do not
derived_value_or_range: 7/60 = 0.1167
comparison_rule: at least one k/60 inside the two-decimal rounding interval; not on a .005 boundary
rounding_interval: [0.115, 0.125)
nearest_achievable: 6/60 = 0.10, 7/60 = 0.1167, 8/60 = 0.1333
status: consistent
