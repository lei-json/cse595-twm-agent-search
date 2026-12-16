# Editorial Decision Package

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Current runtime boundary: this package is not upgraded from a candidate or prose-named profile. `PROFILE_MEASURED` is unavailable until a closed profile artifact and replay validator bind the exact target fields to the completed panel's `execution_topology_sha256`. All five seats report `NOT_CALIBRATED`.

## Mechanical Audit (sprint contract `reviewer/reviewer_full/v2`)

**Criteria binding.** This is an explicitly unbound run. All five cards (eic, methodology, domain, perspective, da) disclose `criteria_binding_unavailable`. This package therefore makes no venue-alignment claim. The instructor rubric supplied by the user is reported only as the Journal-Fit Reviewer's own criterion source. Binding conformance is not a score, failure condition, severity or verdict.

**Step 1: role-scoped scoring matrix.** Only assessed scores from eligible roles count. `not_assessed` values from ineligible seats are excluded from numerator and denominator.

| Dimension | Priority | Eligible roles | Assessed eligible scores | Verdict (worst) |
|---|---|---|---|---|
| D1 methodology_rigor | mandatory | methodology | methodology = block (repairable) | block |
| D2 domain_accuracy | mandatory | domain | domain = warn | warn |
| D3 argumentative_coherence | mandatory | da, methodology | da = block (repairable); methodology = warn | block |
| D4 cross_disciplinary_relevance | high | perspective | perspective = warn | warn |
| D5 writing_and_structure | normal | eic | eic = warn | warn |
| D6 venue_fit_and_contribution | mandatory | eic | eic = warn | warn |

No seat declared a fatal block. No dimension is unassessed.

**Step 2: failure conditions.**

| Condition | Severity | Quantifier | Expression | Evaluation | Fired |
|---|---|---|---|---|---|
| F1 | 95 | any | any mandatory dimension has a fatal block | No fatal block on D1, D2, D3 or D6 | false |
| F2 | 90 | any | any mandatory dimension scores 'block' | D1 (methodology = block) and D3 (da = block) each have at least 1 eligible seat at block | true |
| F3 | 70 | majority | two or more mandatory dimensions score 'warn' or worse | D1 (n=1, owner at block), D2 (n=1, warn), D3 (n=2, both seats at warn or worse), D6 (n=1, warn): 4 mandatory dimensions qualify, so at least 2 | true |
| F4 | 60 | any | any high-priority dimension scores 'block' | D4 = warn | false |
| F5 | 40 | any | any dimension scores 'warn' or worse | All six dimensions qualify | true |
| F0 | 10 | all | every dimension scores 'pass' | No dimension passes | false |

**Step 3: precedence.** The fired conditions are F2 (90), F3 (70) and F5 (40). The highest severity is F2, so the action is major revision. The DA's CRITICAL table has no rows, so the adjudication list is empty and no rejection rationale or accept-escalation marker applies.

```text
dimension_verdicts: [D1=block, D2=warn, D3=block, D4=warn, D5=warn, D6=warn]
fired_conditions: [F2, F3, F5]
da_critical_adjudications: []
editorial_decision=major_revision
```

**Cross-model blind decision check (#518).** `ARS_CROSS_MODEL` is not set in this session, so no cross-model check was run and nothing changes.

**Schema 6 criterion adapter (sprint-contract scale, copied verbatim; `judgement_scale: sprint_contract`).**

| Seat | D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|---|
| EIC (eic) | not_assessed | not_assessed | not_assessed | not_assessed | warn | warn |
| R1 (methodology) | block (repairable) | not_assessed | warn | not_assessed | not_assessed | not_assessed |
| R2 (domain) | not_assessed | warn | not_assessed | not_assessed | not_assessed | not_assessed |
| R3 (perspective) | not_assessed | not_assessed | not_assessed | warn | not_assessed | not_assessed |
| DA (da) | not_assessed | not_assessed | block (repairable) | not_assessed | not_assessed | not_assessed |

---

## Manuscript Information

- **Title**: Can Text World Models Reliably Guide Automated Agent Design?
- **Manuscript ID**: `paper/main.tex` (sha256 `3ccc8dc0182f731d7a214f124a58d01fdfeab7fea410c1d4f8632859cf949c3e`)
- **Target**: CSE 595 (NLP) final project report, University of Michigan; ACL final-version format, at most 11 pages of main text; criteria binding unavailable
- **Submission Date**: not stated in the manuscript
- **Decision Date**: 2026-12-10
- **Review Round**: Round 1 (pipeline Stage 3)

## Review Panel Provenance (#540/#740)

- **Typed artifact**: `paper/review/stage3/panel-provenance.json` (replay-validated in this run: `review-panel provenance: PASS`)
- **Artifact SHA-256**: `0dd616e6fd652a38f805d82d712fb910a6bfd566dd76924e6b8232c9f805d2e0`
- **Panel ID**: `stage3-round-1`
- **Normalized manifest SHA-256**: `bc68236eab0f38de38e78d53f7e85345824bbf4034b8551162503d9962c50851`
- **Execution topology SHA-256**: `ebae1fc076242790cbb50bb7fc5e6567a538bc3b47b7c2d290f0950e1ae3307f`
- **Fresh-context scope**: `within_panel_attempt_only` (does not compare retries or prior rounds)

| Seat | Role ID | Actor type | Context ID | Peer outputs visible | Model family | Provider | Human reviewer ID |
|---|---|---|---|---|---|---|---|
| EIC | eic | model | subagent-eic-phase2 | false | claude | anthropic | null |
| R1 | methodology | model | subagent-methodology-phase2 | false | claude | anthropic | null |
| R2 | domain | model | subagent-domain-phase2 | false | claude | anthropic | null |
| R3 | perspective | model | subagent-perspective-phase2 | false | claude | anthropic | null |
| DA | da | model | subagent-da-phase2 | false | claude | anthropic | null |

| Provenance axis | Status |
|---|---|
| Role-separated | true |
| Within-panel invocation-context separation | true |
| Blind to peer outputs | true |
| Model-family distinct | false |
| Provider distinct | false |
| Human-reviewer distinct | false |

- **Binary independence claim**: Not computed (`independence_claim: not_computed_from_personas`). Role diversity proves only `role_separated`. This panel is not described as independent.
- **Correlated-error disclosure** (required, reason `same_model_family`): All model-executed review seats used one model family; role separation does not remove correlated-error risk.

---

## Part 1: Editorial Decision Letter

Dear Authors,

Thank you for submitting "Can Text World Models Reliably Guide Automated Agent Design?" as your CSE 595 (NLP) final project report. Five role-separated review seats examined it: a Journal-Fit Reviewer (EIC), a methodology reviewer (R1), a domain reviewer (R2), a perspective reviewer (R3) and a Devil's Advocate (DA). Their execution provenance is reported above and is not reduced to a binary independence claim. All five ran on one model family, so agreement between seats is weaker evidence than agreement between independent reviewers would be.

### Decision: Major Revision

The contract action is fixed by condition F2: the methodology seat scored D1 (methodology rigour) as a repairable block, and the Devil's Advocate scored D3 (argumentative coherence) as a repairable block. No seat found a fatal flaw. Every block is labelled repairable, and every repair the panel asks for uses the committed logs or rewording, plus at most one small optional control run.

### Blocking Issues (0–3, immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---|---|---|---|---|
| R2 | RQ1 (and, per the DA, RQ2/RQ3) are read against a real design ranking that the data do not separate from a 12-way tie (chi-square p = 0.93). This is the unsupported premise behind the D3 block. | R1, EIC; DA M1 | `text: §4.2 "The simulator's favourite designs are the real engine's worst."` | REV-02 |
| R5 | The hidden-state mechanism (RQ4) is stated as settled, but no condition isolates it from the rival explanations. This is the "alternative explanation never addressed" part of the D3 block. | EIC, R1, R2; DA M3 | `text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are"` | REV-05 |
| R6 | The headline ordering "simulator error is about twice the selection bias" has no interval or test. R1 bootstrapped the contrast and its interval includes zero at every N. This is the trigger of the D1 block. | R1, EIC | `text: §4.3 "Simulator error is 2.2--3 times as large"` | REV-09 |

### Reviewer Summary

| Reviewer | Role | Recommendation | Confidence |
|---|---|---|---|
| Journal-Fit Reviewer (EIC) | Course-instructor-style editor; senior NLP empirical-evaluation researcher | Minor Revision (preliminary signal) | 4 |
| Reviewer 1 (R1) | Statistician: paired designs, resampling, rank-correlation uncertainty, selection bias | No recommendation line. Scores D1 block (repairable) and D3 warn. "All of these can be repaired with analyses the committed logs already allow." | No report-level score; per-finding 3–4 |
| Reviewer 2 (R2) | NLP researcher: LLM agents in text environments; LLMs as world models | Major Revision (domain view) | 4 |
| Reviewer 3 (R3) | Simulation-based optimization and sim-to-real transfer | Major Revision (perspective seat only) | 3 |
| Devil's Advocate | Fixed adversarial seat | N/A, findings only (0 CRITICAL, 9 MAJOR) | N/A, per-finding only (3–4) |

Confidence values are the seats' own scope and uncertainty disclosures. They are not weights and played no part in any count or arbitration below.

### Consensus Analysis

Consensus is counted per sub-claim over the four non-DA seats (EIC, R1, R2, R3). A seat that did not speak to a sub-claim is silent, not in agreement. DA rows are shown beside a sub-claim but are never counted. The full inventory is in Part 2, Step 1b.

#### Points of Agreement (Consensus)

**[CONSENSUS-4]**: None.

**[CONSENSUS-3]** (3 of 4 agree; the 4th is silent):
1. **SC-7. Table 8's "TWM plans executed for real" row is not like-for-like.** EIC W5, R1 W8 and R2 W5 agree; R3 is silent. "2 of 50" is a count over games selected because they were simulated wins and real losses. It sits beside Word2World's unconditional 91.58 / 87.59. The remedies are compatible: rename or move the row (EIC), report an unconditional figure (R1), or substitute the 0.11 precision of simulated wins (R2). → REV-07.

#### Below the Consensus Bar (#1100)

**[CORROBORATED]** (2 of 4 agree, none disputes):
1. EIC, R1: SC-1. The abstract's "inversely related" and §5's "showed that the negative rank correlation is real" overstate RQ1. → REV-01
2. EIC, R1: SC-2. The 12 real scores are close to a set of ties (chi-square p = 0.93), so there is no established real ranking to invert. DA M1 reports the same premise and extends it to RQ2/RQ3. → REV-02
3. EIC, R1: SC-6. The abstract and conclusion do not carry the brief-goal, off-training-format condition. DA M4 reports the same overgeneralisation at major severity. The seats rate it minor; the two ratings are shown side by side and no conflict is recorded. → REV-06
4. EIC, R1: SC-8. "All tables and figures are rebuilt from these logs" conflicts with Appendix E, which says the diagnostic outputs were not kept. → REV-08
5. EIC, R1: SC-10. The 40-step hand-validation sample for the error bins is unlabelled. → REV-10
6. R1, R2: SC-18. Appendix A's "rarely marks a win" (Table 9) is not reconciled with the 55 false wins in the Angle-4 replay, and Table 9's goal wording is not stated. DA M8 reports the same unexplained win-marking behaviour and adds a serving-discrepancy reading. → REV-18
7. R1, R2: SC-23. The "long-horizon drift" bin cannot fire under teacher-forced replay with step-1 divergence. → REV-23

**[SINGLE-REVIEWER]** (1 of 4 raises it, none disputes):
1. EIC: SC-11. The Figure 3 legend and markers are illegible at print size. → REV-11
2. EIC: SC-12. The abstract (about 230 words) exceeds ACL's 200-word guidance. → REV-12
3. R1: SC-13. The paper does not say whether the 30-game pooling was planned, and the skewed percentile interval rests on few tail replicates. → REV-13
4. R1: SC-14. The held-out result is worded as an established absence ("no better than"). → REV-14
5. R1: SC-15. φ is read as "no information" from a point estimate, without a game-clustered interval. → REV-15
6. R1: SC-16. Two runs of the same d01 condition give 7/20 and 8/20, and run-to-run variance is not quantified. → REV-16
7. R1: SC-17. The targeted replay used the first 50 of 122 candidates in log order, and the paper states neither the total nor the selection rule. → REV-17
8. R1: SC-19. The Angle-2 bootstrap has thin Monte Carlo settings: 200 replicates, and subsets sampled where they could be enumerated. → REV-19
9. R1: SC-20. The abstract quotes the gap at 15 games and τ_b at 30 games. → REV-20
10. R1: SC-21. "No behavioural shift" rests on a descriptive comparison without a test. DA-corroborated: the DA reports the same sub-claim (M6, which disputes "secondary"). The DA is not an independent seat and does not change the count. → REV-21
11. R1: SC-22. The object/inventory bin may absorb paraphrase, because flavour text is randomised and the bins use exact match. → REV-22
12. R2: SC-24. Walking through the closed door is an error on observable state, not hidden-state imputation: the closed door is in the simulator's system message, and "go east" and "open wooden door" are absent from the admissible list. DA-corroborated: the DA reports the same sub-claim (M3), checked on regenerated seeds 2000, 2005 and 2012. The DA is not an independent seat and does not change the count. → REV-24
13. R2: SC-25. A goal-text shortcut is a rival to the "prior" account, which fits poorly with a key that is always in a bedroom container. → REV-25
14. R2: SC-26. "Trained on a single TextWorld game" is inferred from the test split only, and it should say "game family". → REV-26
15. R2: SC-27. The frontier-model baselines are 3-shot, but they are labelled only "prompted". → REV-27
16. R2: SC-28. The NAS performance-predictor and surrogate-benchmark literature, and LLM experience-model environments, are missing. → REV-28
17. R2: SC-29. "State-of-the-art" is unsupported. → REV-29
18. R3: SC-30. The screen-then-confirm recommendation is contradicted by the inverse ranking, and "sized by B−C" has no derivation. → REV-30
19. R3: SC-31. The best-of-N split books selection on persistent, design-level simulator error as "simulator error". DA-corroborated: the DA reports the same sub-claim (M2). The DA is not an independent seat and does not change the count. → REV-31
20. R3: SC-32. The "regime" reconciliation with Word2World is asserted, not tested, and it can be stated as a testable base-rate hypothesis. DA-corroborated: DA M1 reports that "where designs differ" is contradicted by the homogeneous real scores. The DA is not an independent seat and does not change the count. → REV-32
21. R3: SC-33. Precision of simulated wins depends on prevalence, so it does not transfer as a portable threshold. → REV-33
22. R3: SC-34. Stakeholder coverage: practitioners with little or no real access, and costs beyond compute, are left out. → REV-34
23. R3: SC-35. "The bias we measure would still apply" in expensive environments is an untested transfer claim. DA-corroborated: the DA reports the same sub-claim (M9). The DA is not an independent seat and does not change the count. → REV-35
24. R3: SC-36. The cost comparison mixes designs when a paired Angle-1 comparison is available. → REV-36
25. R3: SC-37. Links to the reality-gap, ranking-and-selection, multi-fidelity and surrogate-endpoint literatures are missing. → REV-37

A small number of seats does not mean low importance. Several single-reviewer findings are major and must be fixed (REV-13, REV-24, REV-25, REV-30, REV-31, REV-32), because the named criterion and the anchored evidence carry them, not the count.

#### Points of Disagreement

**Disagreement 1 (SC-3): Does the paper support "a more accurate checkpoint is a worse evaluator"?**
- **EIC W2, R1 W4, R2 W2 view** (all major): no. Word2World publishes equal accuracy for the two checkpoints (70.60 vs 70.45). The 9.5-point gap exists only in the authors' Qwen reproduction, which the paper itself attributes mostly to paraphrase. With n = 2 checkpoints the generalisation does not follow.
- **R3 view** (S3 and the Assumption Audit): the Llama result ("better next-state accuracy, worse evaluator") is "a clean, transferable illustration", and "the test holds up".
- **Disagreement type**: existence disagreement.
- **Editor's Resolution**: the concern stands. Reword the claim (REV-03, must_fix).
- **Resolution Rationale**: Evidence first. The three raising seats cite Table 8's published numbers and the paper's own paraphrase explanation (§3.2, Appendix A). R3's position is a strength observation that takes the paper's framing at face value, and it does not engage with the published tie. Expertise first. The Word2World accuracy question is in the domain seat's remit, and R3 declares itself "an outsider to the Word2World protocol". R3's substantive point, that accuracy is not evaluator validity, survives in the narrower wording all three raisers propose.

**Disagreement 2 (SC-4): Is Llama "worse" as an evaluator, or only more optimistic?**
- **EIC W2, R1 W4 view** (major): Llama is worse on mean gap and disagreement, but slightly better on τ_b (−0.35 vs −0.41) and regret (0.09 vs 0.13). The intervals overlap, and Llama's τ_b interval [−0.69, +0.36] spans zero, so it should be called inconclusive.
- **R3 view**: "worse evaluator" is taken as established (S3).
- **Disagreement type**: existence disagreement.
- **Editor's Resolution**: the concern stands (REV-04, must_fix). Name the metrics on which Llama is worse, report the paired optimism difference with its interval, and call the Llama τ_b inconclusive.
- **Resolution Rationale**: Evidence first. Tables 4 and 8 support the raisers' reading directly. DA M7 reports the same sub-claim; it is shown for visibility and not counted.

**Disagreement 3 (SC-5): How severe is the missing isolating control for the hidden-state mechanism?**
- **EIC W3 and R1 W12 view** (minor, confidence 3): the mechanism is observational and appropriately hedged in the body. Call it the most likely explanation and name the missing ablation (brief goal plus initial facts) as future work or a small run.
- **R2 W3 view** (major, confidence 3): no control separates hidden-state imputation from a goal-text shortcut, and both the RQ4 answer and the claim's generality depend on which reading holds.
- **Disagreement type**: severity disagreement. The seats agree the control is missing, and their remedies are compatible.
- **Editor's Resolution**: major; must_fix (REV-05). Rewording satisfies the requirement: the mechanism is presented as the most likely explanation, the rival readings are named, and the isolating control is either run or stated as the missing test.
- **Resolution Rationale**: Expertise first. Whether the mechanism is right is a domain question, and both EIC and R1 explicitly defer it to the domain seat. Evidence first. R2 W1 (SC-24) independently shows that part of the "lock-and-key" symptom involves observable state, which raises the stakes of leaving the mechanism unisolated. All three remedies accept "run the control or reframe", so the resolution adds no burden beyond what the seats proposed.

**Disagreement 4 (SC-9): How severe is the missing interval on the "about twice" ratio?**
- **R1 W1 view** (major, confidence 4): the claim concerns the difference (B−C)−(A−B), which has no interval. R1's joint bootstrap with the repository's own code gives [−0.15, 0.63], [−0.23, 0.63] and [−0.35, 0.66] at N = 2, 4, 8, so the ordering is unresolved at 15 games.
- **EIC W7 view** (minor, confidence 3): the intervals overlap, but the claim that evaluation error dominates does not depend on the ratio, because the Angle-1 gap already shows it.
- **Disagreement type**: severity disagreement. Both seats agree that the qualitative Angle-1 argument survives and the quantitative ratio does not.
- **Editor's Resolution**: major; must_fix (REV-09). This is the D1 block's trigger.
- **Resolution Rationale**: Expertise first. The interval for a statistical contrast is in the methodology seat's remit, and EIC says so ("whether this test is the right one is the methodology seat's remit"). Evidence first. R1 recomputed the contrast from the committed logs.

### Devil's Advocate Findings

**DA CRITICAL findings: none.** The DA's CRITICAL table has no rows, so there is nothing to adjudicate and no CRITICAL can block or escalate this decision.

**DA MAJOR findings** (not counted in consensus; shown for visibility):

| DA row | Sub-claim it corroborates | Note |
|---|---|---|
| M1: no real-engine control; the pool has no reproducible real design differences | SC-2 (REV-02); also SC-32 (REV-32) | The DA adds a remedy no scoring seat proposed: a real-on-real best-of-N control (its computation: C = 0.153–0.164 against a pool mean of 0.15; real search-vs-fresh τ_b = 0.09). It is recorded beside REV-02 as DA input. It is not a requirement. |
| M2: optimism offset vs rank harm; persistent design bias booked as simulator error | SC-31 (REV-31) | |
| M3: the locked door is encoded in the simulator's input; behavioural-coverage rival | SC-24 (REV-24); rival-explanation part with SC-5 (REV-05) | |
| M4: the only in-distribution condition agreed 20/20; the general "no" is overgeneralised | SC-6 (REV-06) | DA major vs seats' minor, shown side by side |
| M5: search failure is not shown to be specific to simulator guidance | none | See below |
| M6: "secondary" adaptive shift is an absence-of-evidence inference | SC-21 (REV-21) | |
| M7: the accuracy-vs-validity claim rests on two checkpoints | SC-3, SC-4 (REV-03, REV-04) | |
| M8: a Qwen-specific serving or template discrepancy is not ruled out | SC-18 (REV-18) | |
| M9: beneficiary premise; transfer to expensive environments | SC-35 (REV-35) | |

**DA M5 has no scoring-seat counterpart.** The DA argues that the real and random arms also returned d01. It reports that the sim arm's proposals have a higher mean hidden real score (about 0.08; 0.12 in generation 3) than the real arm's (0.05) or the random arm's (0.03), and that the sim arm's final pick (g1-4, real 0.07, over the tied g3-2, real 0.13) is a tie-break artefact (anchor: `text: Appendix C "their real scores were 0.00--0.13 (mean 0.05). The random arm's 12 designs scored 0.00--0.13 (mean 0.03)."`). No non-DA seat raised this, so it creates no sub-claim and no roadmap item. It is recorded here so that it stays visible. Please acknowledge it in the response letter.

### Decision Rationale

The decision is fixed by the contract: F2 fires because two mandatory dimensions carry a repairable block, so the outcome is Major Revision. F3 and F5 also fire with lower severity. The panel agrees on what the paper does well. Its paired design with a hidden real log is sound (EIC S2; R1 S1; R2 S2; R3 S1). The core finding, that the released simulator overestimates every design by about 45 points before any selection, is robust; the DA explicitly does not contest it. Reporting, deviation disclosure and the rubric sections are complete (EIC S1, S3).

What needs revision is the step from measurement to interpretation, and every seat locates it there. Three issues block acceptance:
- RQ1 is read against a real ranking that R1 and the DA show is statistically indistinguishable from a tie (REV-02).
- The hidden-state mechanism is stated as settled. No control isolates it, and part of the symptom involves state the simulator could see (REV-05, REV-24).
- The headline ordering of error sources lacks an interval for the contrast it asserts (REV-09).

Around these sit several headline sentences that overstate their intervals or comparisons: the RQ1 wording, the pooling, the checkpoint claim, the B−C booking, the regime argument and the screen-then-confirm advice.

A Minor Revision, which EIC's preliminary signal suggests, is not available under the contract, and the substance supports the contract here. R1, R2 and R3 each ask for re-analysis of the committed logs (heterogeneity and permutation tests, a contrast interval, a split of B−C, sensitivity and specificity, a top-k screen check), not only rewording. A Reject is not warranted. No seat declared a fatal block, every block is labelled repairable, and the DA raised no CRITICAL. The four disagreements were resolved on evidence and on which seat's expertise the question falls under. Confidence labels played no role.

---

## Part 2: Revision Roadmap

### Step 1b: Weakness Sub-Claim Inventory

Seats not listed for a sub-claim are `not-mentioned`, which is silence, not opposition. Severity and confidence are transported from each seat's finding (DA: section band). `W` refers to the seat's weakness number; `.n` is the decomposed part.

| sub_claim_id | parent_weakness | reviewer_id | position | evidence_pointer | severity | confidence |
|---|---|---|---|---|---|---|
| SC-1 | RQ1 wording vs intervals | EIC | raised | W1; text: Abstract "its design ranking is inversely related to the real one" | major | 4 |
| SC-1 | 30-game τ_b read as confirmatory | R1 | corroborated | W3.1; text: §5 "pooling the Angle-2 games showed that the negative rank correlation is real" | major | 4 |
| SC-2 | RQ1 wording vs intervals | EIC | raised | W1.2; "the real ranking is close to a set of ties" | major | 4 |
| SC-2 | real rates not shown to differ | R1 | corroborated | W2; text: §4.2 "The simulator's favourite designs are the real engine's worst." | major | 4 |
| SC-2 | unexamined premise | DA | raised | M1; text: §4.3 "...because the simulated ranking carries no real signal" | major | 4 |
| SC-3 | checkpoint claim | EIC | raised | W2.1; text: §1 "A second released checkpoint with better next-state accuracy is an even more optimistic evaluator." | major | 4 |
| SC-3 | accuracy generalisation | R1 | corroborated | W4.1; text: Abstract "Next-state accuracy did not predict usefulness as a selection signal." | major | 4 |
| SC-3 | checkpoint claim | R2 | corroborated | W2; text: §4.2 "Better next-state accuracy on the training distribution did not make a better scorer." | major | 4 |
| SC-3 | (strength S3; Assumption Audit) | R3 | disputed | S3: "a clean, transferable illustration"; "the test holds up" | n/a (strength) | 3 (report-level) [CONFIDENCE-SOURCE: report-level] |
| SC-3 | overgeneralization | DA | raised | M7; text: §4.2 "A more accurate checkpoint is a worse evaluator." | major | 4 |
| SC-4 | checkpoint claim | EIC | raised | W2.2; text: §6 "A checkpoint with better next-state accuracy was worse as an evaluator." | major | 4 |
| SC-4 | accuracy generalisation | R1 | corroborated | W4.2; Llama τ_b −0.35 [−0.69, +0.36] "again negatively related" | major | 4 |
| SC-4 | (strength S3) | R3 | disputed | S3: "worse evaluator" taken as established | n/a (strength) | 3 (report-level) [CONFIDENCE-SOURCE: report-level] |
| SC-4 | overgeneralization | DA | raised | M7 | major | 4 |
| SC-5 | mechanism observational | EIC | raised | W3; text: §4.1 "gives evidence that this shift removes information the simulator relied on" | minor | 3 |
| SC-5 | mechanism not isolated | R1 | corroborated | W12; text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are" | minor | 3 |
| SC-5 | prior account / no control | R2 | disputed (severity) | W3.1; text: §4.5 "Without it, the simulator fills the gap from a prior, and the two worlds diverge immediately." | major | 3 |
| SC-5 | rival explanation | DA | raised | M3 (behavioural-coverage rival; no separating intervention) | major | 4 |
| SC-6 | abstract omits training-format shift | EIC | raised | W4; text: Abstract "our goals omit where the key and the food are" | minor | 4 |
| SC-6 | goal chosen on dev; conclusion scope | R1 | corroborated | W11; text: §4.1 "With it both engines win 20/20 dev games with d01, which leaves nothing to rank." | minor | 3 |
| SC-6 | overgeneralization | DA | raised | M4; text: §6 "In TextWorld, with a released state-of-the-art TWM, the answer is no, and the reason is not the one we expected." | major | 4 |
| SC-7 | Table 8 row | EIC | raised | W5; table: Table 8, row "TWM plans executed for real" | minor | 4 |
| SC-7 | targeted-replay sample | R1 | corroborated | W8.2; text: §3.4 Angle 4 "the action sequences of up to 50 games..." | minor | 4 |
| SC-7 | not like-for-like | R2 | corroborated | W5; table: Table 8, row TWM plans executed for real | minor | 4 |
| SC-8 | rebuilt-from-logs claim | EIC | raised | W6; text: §3.5 "All tables and figures are rebuilt from these logs." | minor | 4 |
| SC-8 | unkept diagnostics | R1 | corroborated | W9.1; text: Appendix E "their raw outputs were not kept, except the Qwen validation run" | minor | 3 |
| SC-9 | "about twice" ratio | R1 | raised | W1; text: §4.3 "Simulator error is 2.2--3 times as large" | major | 4 |
| SC-9 | "about twice" ratio | EIC | disputed (severity) | W7; text: Abstract "is about twice the selection bias (+0.20)" | minor | 3 |
| SC-10 | pending validation | EIC | raised | W8; text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled." | minor | 4 |
| SC-10 | bin validation | R1 | corroborated | W15.3; same anchor | minor | 3 |
| SC-11 | Figure 3 legend | EIC | raised | W9; figure: Figure 3, legend and overlapping markers at generations 0 and 3 | minor | 4 |
| SC-12 | abstract length | EIC | raised | W10; text: Abstract "Automated agent-design search must execute every candidate to score it." | minor | 3 |
| SC-13 | pooling pre-specification | R1 | raised | W3.2; text: §5 "pooling the Angle-2 games showed that the negative rank correlation is real" | major | 4 |
| SC-14 | held-out wording | R1 | raised | W5; text: Abstract "on 50 held-out games it was no better than a ReAct baseline" | minor | 4 |
| SC-15 | φ "no information" | R1 | raised | W6; text: §1 "its game-level win labels carry no information about real wins" | minor | 4 |
| SC-16 | run-to-run nondeterminism | R1 | raised | W7; table: Table 3, row tw-simple brief goal (used), column Real | minor | 4 |
| SC-17 | targeted-replay selection | R1 | raised | W8.1; text: §3.4 Angle 4 "the action sequences of up to 50 games that the sim arm won in simulation and lost in reality are replayed verbatim" | minor | 4 |
| SC-18 | conflicting win-marking result | R1 | raised | W9.2; Appendix A "rarely marks a win" vs Table 6's 55 false wins | minor | 3 |
| SC-18 | win-marking not reconciled | R2 | corroborated | W9; text: Appendix A "Fed real observations, it rarely marks a win" | minor | 3 |
| SC-18 | Qwen serving rival | DA | raised | M8; table: Table 9, win-steps row, Qwen-7B 32/171 vs Llama-8B 171/171 | major | 3 |
| SC-19 | Monte Carlo settings | R1 | raised | W10; text: §3.4 Angle 2 "Intervals come from 200 bootstrap replicates that resample search and fresh games separately." | minor | 4 |
| SC-20 | mixed sample sizes | R1 | raised | W13; text: Abstract "The simulator overestimates every design by 45 points on average" | minor | 4 |
| SC-21 | no-shift absence claim | R1 | raised | W14; text: §4.5 "Source (iii) is not what broke the evaluator here." | minor | 3 |
| SC-21 | absence-of-evidence | DA | raised | M6; text: §6 "The optimizer's curse and search-induced shift were secondary." | major | 4 |
| SC-22 | bins absorb paraphrase | R1 | raised | W15.1; text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled." | minor | 3 |
| SC-23 | drift bin by construction | R1 | raised | W15.2; same anchor | minor | 3 |
| SC-23 | drift bin terminology | R2 | corroborated | W7; text: §4.5 "No errors were binned as long-horizon drift" | minor | 4 |
| SC-24 | door is observable state | R2 | raised | W1; text: Abstract "the simulator fills them in with a world without the lock-and-key subtask" | major | 4 |
| SC-24 | rival explanation | DA | raised | M3; text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are" | major | 4 |
| SC-25 | goal-text shortcut rival | R2 | raised | W3.2; text: §4.5 "Without it, the simulator fills the gap from a prior, and the two worlds diverge immediately." | major | 3 |
| SC-26 | training-distribution claim | R2 | raised | W4; text: §5 "The released checkpoints were trained on a single TextWorld game." | minor | 3 |
| SC-27 | 3-shot labels | R2 | raised | W6; text: §4.7 "Both fine-tuned checkpoints are far more accurate than prompted frontier models" | minor | 5 |
| SC-28 | missing NAS predictor literature | R2 | raised | W8; absence: §2 Related Work, performance-predictor/surrogate-benchmark and LLM experience-model literature; checked §2, §3.4, §5, bibliography | minor | 4 |
| SC-29 | "state-of-the-art" | R2 | raised | W10; text: §6 "with a released state-of-the-art TWM" | minor | 4 |
| SC-30 | screen-then-confirm | R3 | raised | W1; text: §5 "Use the simulator to screen designs and confirm the finalists in the real environment" | major | 4 |
| SC-31 | best-of-N booking | R3 | raised | W2; table: Table 5, B column .53/.56/.57 rises with N while C stays .14 | major | 3 |
| SC-31 | decomposition logic | DA | raised | M2; text: §4.3 "An evaluator that is wrong on average cannot be rescued by more careful selection." | major | 4 |
| SC-32 | regime reconciliation | R3 | raised | W3; text: §4.7 "Ours is the regime a design search operates in, where designs differ and most attempts fail." | major | 3 |
| SC-32 | unexamined premise | DA | raised | M1 ("contradicts §4.7's claim that this is a regime 'where designs differ'") | major | 4 |
| SC-33 | prevalence dependence | R3 | raised | W4; text: §5 "The first is the precision of simulated wins on the agent's" | minor | 4 |
| SC-34 | stakeholder coverage | R3 | raised | W5; text: §1 "When the target environment is slow, expensive, or unsafe to explore, this cost limits what can be searched." | minor | 4 |
| SC-35 | transfer claim | R3 | raised | W6; text: §4.6 "and there the bias we measure would still apply" | minor | 4 |
| SC-35 | beneficiary premise | DA | raised | M9; same anchor | major | 3 |
| SC-36 | cost comparison unpaired | R3 | raised | W7; text: §4.6 "the two columns also mix different designs" | minor | 3 |
| SC-37 | adjacent literatures | R3 | raised | W8; absence: §2 Related Work and §5 Discussion, reality-gap/R&S/multi-fidelity links; checked §1, §2, §5, §6 and custom.bib | minor | 4 |

Surface-form parity (#216): R3's dissent on SC-3 and SC-4 is a brief strength statement, not an argued rebuttal. It was assessed on substance, against Table 8 and Appendix A, not discounted for its brevity. The opposite-style counterfactual does not change the outcome. Every sub-claim was evaluable.

### Required Revisions (Must Fix)

Transport refs `R<n>` follow immutable source order filtered to `must_fix`. They are not a work rank. In the Source column, EIC/R1/R2/R3/DA name review seats.

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Reword the RQ1 headline to match its intervals (REV-01) | SC-1 | major (EIC W1); major (R1 W3) | `text: Abstract "its design ranking is inversely related to the real one"` | 4 (EIC); 4 (R1) | EIC, R1 | must_fix | sentence: Abstract; §1 Findings (1); §5 "What we learned" (5) | claim_scope_unsupported → claim: RQ1 ranking result |
| R2 | Test whether the real design scores differ, and restate RQ1 accordingly (REV-02) | SC-2 | major (R1 W2); major (EIC W1) | `text: §4.2 "The simulator's favourite designs are the real engine's worst."` | 4 (R1); 4 (EIC) | R1, EIC; DA M1 (not counted) | must_fix | re_analysis: §4.2, Table 4, Abstract, §1 | evidence_gap_remains → claim: RQ1 interpretation |
| R3 | Rewrite the "more accurate checkpoint" claim around equal published accuracy (REV-03) | SC-3 | major (EIC W2); major (R1 W4); major (R2 W2) | `text: §4.2 "Better next-state accuracy on the training distribution did not make a better scorer."` | 4; 4; 4 | EIC, R1, R2 (R3 disputed; arbitrated); DA M7 (not counted) | must_fix | section: §1 Findings (5), §4.2 paragraph, §6, Abstract | claim_scope_unsupported → claim: checkpoint comparison |
| R4 | Say on which metrics Llama is worse, and report the paired optimism difference with its interval (REV-04) | SC-4 | major (EIC W2); major (R1 W4) | `text: §6 "A checkpoint with better next-state accuracy was worse as an evaluator."` | 4; 4 | EIC, R1 (R3 disputed; arbitrated); DA M7 (not counted) | must_fix | re_analysis: §4.2, Table 4, §6 | claim_scope_unsupported → claim: Llama evaluator comparison |
| R5 | Present the hidden-state mechanism as the most likely explanation, name the rivals, and run or state the isolating control (REV-05) | SC-5 | major (R2 W3); minor (EIC W3); minor (R1 W12); arbitrated: major | `text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are"` | 3; 3; 3 | EIC, R1, R2 (severity split; arbitrated); DA M3 (not counted) | must_fix | section: Abstract, §1 Findings (4), §4.5, §6 | interpretive_ambiguity_remains → claim: RQ4 mechanism |
| R6 | Give an interval for (B−C)−(A−B), or for the ratio, and reword "about twice" (REV-09) | SC-9 | major (R1 W1); minor (EIC W7); arbitrated: major | `text: §4.3 "Simulator error is 2.2--3 times as large"` | 4 (R1); 3 (EIC) | R1, EIC (severity split; arbitrated) | must_fix | re_analysis: §4.3, Table 5, Abstract, §5 | evidence_gap_remains → claim: RQ2 ordering of error sources |
| R7 | Disclose whether the pooling was planned, and report the two game sets as replications with a better interval (REV-13) | SC-13 | major (R1 W3) | `text: §5 "pooling the Angle-2 games showed that the negative rank correlation is real"` | 4 | R1 | must_fix | re_analysis: Table 4, §4.2, §5.1 | reporting_requirement_unmet → table: Table 4 |
| R8 | Separate observable-state dynamics errors from hidden-state errors in the mechanism (REV-24) | SC-24 | major (R2 W1) | `text: Abstract "the simulator fills them in with a world without the lock-and-key subtask"` | 4 | R2; DA M3 (not counted) | must_fix | re_analysis: §4.5, Figure 4, Appendix D, Abstract, §6 | claim_scope_unsupported → claim: lock-and-key mechanism |
| R9 | Address the goal-text shortcut reading (REV-25) | SC-25 | major (R2 W3) | `text: §4.5 "Without it, the simulator fills the gap from a prior, and the two worlds diverge immediately."` | 3 | R2 | must_fix | section: §4.5, §5.1 | interpretive_ambiguity_remains → claim: RQ4 mechanism |
| R10 | Make screen-then-confirm conditional and test it on the existing logs (REV-30) | SC-30 | major (R3 W1) | `text: §5 "Use the simulator to screen designs and confirm the finalists in the real environment"` | 4 | R3 | must_fix | re_analysis: §5 "What would make a TWM usable as a scorer?" direction (3) | claim_scope_unsupported → section: §5 direction (3) |
| R11 | Split B−C into pool-mean simulator bias and the excess at the selected design (REV-31) | SC-31 | major (R3 W2) | `table: Table 5, B column .53/.56/.57 rises with N while C stays .14` | 3 | R3; DA M2 (not counted) | must_fix | re_analysis: Table 5, §4.3, Abstract | interpretive_ambiguity_remains → table: Table 5 |
| R12 | Restate the regime reconciliation as a tested base-rate hypothesis (REV-32) | SC-32 | major (R3 W3) | `text: §4.7 "Ours is the regime a design search operates in, where designs differ and most attempts fail."` | 3 | R3; DA M1 (not counted) | must_fix | re_analysis: §4.7, §5 | claim_scope_unsupported → claim: regime reconciliation with Word2World |

### Required Item Details

**R1: Reword the RQ1 headline to match its intervals**
- **Problem**: The abstract says the simulated ranking "is inversely related to the real one" (τ_b = −0.55 at 30 games), and "What we learned" (5) says pooling "showed that the negative rank correlation is real". The 15-game interval [−0.62, +0.17] and the Llama interval both include zero, and the 30-game interval [−0.65, −0.03] "just excludes zero".
- **Source**: EIC W1 ("The supported claim is narrower"); R1 W3 ("presented as confirming the effect").
- **Requirement**: State that the point estimates are negative in all three settings and that the interval excludes zero only in the pooled 30-game analysis. Remove "is real". Use the body's wording as the model.
- **Acceptance criteria**: The Abstract, §1 Findings (1) and §5 item (5) report RQ1 with its sample size and interval status, and no sentence asserts the inversion as established.

**R2: Test whether the real design scores differ, and restate RQ1 accordingly**
- **Problem**: At 30 games, real wins per design range from 2 to 6. R1 computes chi-square(11) = 4.97, p = 0.93 for equal real success. The real "ranking" that τ_b and regret are measured against is statistically indistinguishable from a tie, yet §4.2 says "The simulator's favourite designs are the real engine's worst."
- **Source**: R1 W2; EIC W1 ("the real ranking is close to a set of ties"). DA M1 reports the same premise and, as DA input not required here, suggests a real-on-real best-of-N control and restating RQ2/RQ3 as optimism results.
- **Requirement**: Report a heterogeneity test or between-design variance component for the real scores, and a permutation null for τ_b that permutes design labels within games. Rephrase RQ1 as "does not track, and on these games anti-correlates with, realised real outcomes". Keep "the real engine's worst" only if real differences are shown.
- **Acceptance criteria**: The manuscript reports a real-score heterogeneity result and a within-game permutation result for τ_b, and the RQ1 wording in the Abstract, §1 and §4.2 is consistent with both.

**R3: Rewrite the "more accurate checkpoint" claim around equal published accuracy**
- **Problem**: Finding (5), the §4.2 heading, the Conclusion and the abstract's closing claim present Llama as the more accurate checkpoint. Word2World publishes equal accuracy (70.60 vs 70.45). The paper attributes most of the Qwen shortfall to paraphrase, and the Llama 71.8% comes from a run whose outputs were not kept.
- **Source**: EIC W2; R1 W4; R2 W2 (R3 dissent arbitrated in Disagreement 1).
- **Requirement**: Use the abstract's narrower wording ("reproduces its paper's accuracy ... even more optimistic") wherever the claim appears. Either report a paraphrase-tolerant accuracy for Qwen to support "more accurate", or drop that comparative. Keep the Llama accuracy run's outputs or drop the number. R2 suggests framing the difference around win-label leniency.
- **Acceptance criteria**: No sentence claims that higher next-state accuracy predicts a worse evaluator, and every comparative accuracy statement is backed by published numbers or a kept, paraphrase-tolerant measurement.

**R4: Say on which metrics Llama is worse, and report the paired optimism difference**
- **Problem**: Llama is worse on mean gap (+0.61 vs +0.45) and on disagreement, but slightly better on τ_b (−0.35 vs −0.41) and regret (0.09 vs 0.13). Its τ_b interval [−0.69, +0.36] spans zero, yet §4.2 calls it "again negatively related".
- **Source**: EIC W2; R1 W4 (R1's paired Llama-minus-Qwen simulated success is +0.16, 95% CI [0.07, 0.24]).
- **Requirement**: Say "more optimistic" or name the metrics on which Llama is worse. Report the paired optimism difference with its interval, and describe Llama's τ_b as inconclusive.
- **Acceptance criteria**: §4.2 and §6 state the metric-specific comparison with intervals, and the Llama τ_b is labelled inconclusive.

**R5: Present the hidden-state mechanism as the most likely explanation, and run or state the isolating control**
- **Problem**: The Conclusion and Findings (4) present the hidden-state cause as settled. No condition supplies the hidden state while keeping the exploration task, and the detailed-goal comparison mixes hidden-state information with a full walkthrough.
- **Source**: EIC W3; R1 W12; R2 W3 (severity arbitrated in Disagreement 3). DA M3 names a behavioural-coverage rival.
- **Requirement**: Call hidden state the most likely explanation. Name the rival readings the panel raised: a goal-text shortcut (R2 W3), an observable-state dynamics error (R2 W1) and behavioural coverage (DA M3, for acknowledgement). Then either run an isolating control or state it as the missing test. Suitable controls: the 12-design Angle-1 block with the initial facts in the simulator's system message and the brief goal kept for the agent (R1 W12); or the d01 first-step comparison under the detailed goal on the 20 dev seeds (R2 W3; EIC Q2).
- **Acceptance criteria**: The Abstract, §1 Findings (4), §4.5 and §6 describe the mechanism as the most likely explanation, name the rival readings, and either report the control's result or name it explicitly as untested.

**R6: Give an interval for (B−C)−(A−B), and reword "about twice"**
- **Problem**: "About twice", "outweighs", "2.2–3 times" and "a third to a half" rest on a ratio of two point estimates. R1's joint bootstrap of the contrast gives intervals that include zero at every N: [−0.15, 0.63], [−0.23, 0.63] and [−0.35, 0.66].
- **Source**: R1 W1; EIC W7 (severity arbitrated in Disagreement 4).
- **Requirement**: Report the paired-bootstrap interval of (B−C)−(A−B), or of the ratio, from the same replicates. Reword the ratio as a point-estimate comparison whose difference is not resolved at this sample size. Base "Evaluation error dominates" on the Angle-1 gap argument.
- **Acceptance criteria**: An interval for the contrast appears in §4.3 or Table 5, and the Abstract, §4.3 and §5 word the ordering consistently with it.

**R7: Disclose whether the pooling was planned, and report the game sets as replications**
- **Problem**: The paper does not say whether the 30-game pooling was planned before the 15-game result was seen. The percentile interval is skewed (replicate mean −0.37 against a point estimate of −0.545), and the verdict that it excludes zero rests on a few tail replicates at B = 1000.
- **Source**: R1 W3.
- **Requirement**: State whether the pooling was pre-specified. Report the search-only and fresh-only τ_b with intervals side by side. Use a BCa or permutation interval with more replicates, and describe the 30-game result as exploratory or as consistent across two disjoint game sets.
- **Acceptance criteria**: Table 4 or §4.2 reports the pre-specification status, both game sets' τ_b with intervals, and the interval method used for the pooled estimate.

**R8: Separate observable-state dynamics errors from hidden-state errors**
- **Problem**: The closed door appears in the simulator's own input ("There is a closed wooden door leading east"), and the reset admissible list contains neither "go east" nor "open wooden door". The simulated move through the door therefore contradicts visible state; it is not hidden-state imputation.
- **Source**: R2 W1 (checked against regenerated seed 2012 and the logged first steps). DA M3 reports the same finding on seeds 2000, 2005 and 2012.
- **Requirement**: Separate hidden-state errors (key location, food location) from observable-state dynamics errors (passing a closed door, accepting rejected commands). Report how often the simulator lets "go east" succeed while the door is closed in its own history. Rewrite the abstract, §4.5 and the conclusion, and revisit remedy (1), accordingly.
- **Acceptance criteria**: The mechanism text distinguishes the two error types, reports the closed-door traversal rate, and no longer attributes the door traversal to hidden state.

**R9: Address the goal-text shortcut reading**
- **Problem**: §3.1 says the key is always in a bedroom container, yet the simulator never mentions a key in 352 of 352 matched first steps and reveals "a note" in 319. This fits a learned shortcut from detailed goals better than a prior over the game family.
- **Source**: R2 W3.
- **Requirement**: Report key-reveal agreement under the detailed goal on the same seeds (d01, 20 dev seeds suffice). Alternatively, reframe the mechanism as "loss of goal-provided state information that the simulator relied on" and note the shortcut reading in §5.1.
- **Acceptance criteria**: §4.5 or §5.1 either reports the detailed-goal key-reveal result or adopts the reframed wording and names the shortcut reading.

**R10: Make screen-then-confirm conditional and test it on the existing logs**
- **Problem**: Discussion direction (3) recommends screening in the simulator and sizing the real budget by B−C. On Table 1's 30-game data, a top-4 simulator screen would discard both real-best designs (d02, d04). B−C is a bias magnitude, not a variance or indifference-zone quantity.
- **Source**: R3 W1 (and R3's minor issue: define "finalists").
- **Requirement**: Make direction (3) conditional on directions (1) and (2) having produced a positively rank-correlated simulator. Report the probability that a top-k simulator screen (k = 2, 4, 6) keeps the real-best design. Replace or drop "sized by B−C", and define "finalists".
- **Acceptance criteria**: §5 direction (3) is stated conditionally, reports the top-k retention result, defines "finalists", and contains no B−C sizing rule unless one is derived.

**R11: Split B−C into pool-mean simulator bias and the excess at the selected design**
- **Problem**: B rises with N (.53, .56, .57) while C stays at .14, so part of the "+0.44 simulator error" is selection acting on persistent, design-level simulator bias. R3's estimate, from rounded table values, is roughly 0.07–0.10 at N = 8.
- **Source**: R3 W2 (and R3's minor issue on qualifying "about twice"). DA M2 reports the same booking problem.
- **Requirement**: Split B−C into the pool-mean simulator bias (no selection) and B − mean(B over the pool). Report A−C as the total post-decision disappointment, and qualify the ratio accordingly.
- **Acceptance criteria**: Table 5 or §4.3 reports both B−C components and A−C, and the abstract's ratio reflects the split.

**R12: Restate the regime reconciliation as a tested base-rate hypothesis**
- **Problem**: §4.7 explains the disagreement with Word2World by a regime difference and asserts that design search operates "where designs differ and most attempts fail". The real scores here are compressed at the floor, and the claim is untested.
- **Source**: R3 W3. DA M1 notes the contradiction with the homogeneous real scores.
- **Requirement**: Restate the regime claim as a prevalence (base-rate) hypothesis. Report sensitivity (about 21/47) and the false-win rate (about 167/313) next to precision, and check their stability on conditions already in hand (dev pilot, detailed-goal configuration, per-design or per-seed strata). Soften "the regime a design search operates in" to the observed conditions.
- **Acceptance criteria**: §4.7 reports sensitivity and specificity beside precision, with the stability check, and words the regime claim as a hypothesis scoped to the observed conditions.

### Suggested Revisions (Should Fix / Consider)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Carry the brief-goal, off-training-format condition into the abstract and conclusion (REV-06) | SC-6 | minor (EIC W4); minor (R1 W11); DA M4 major shown beside, not counted | `text: Abstract "our goals omit where the key and the food are"` | 4; 3 | EIC, R1 | should_fix | sentence: Abstract; §6 | claim_scope_unsupported → claim: general "no" verdict |
| S2 | Fix Table 8's "TWM plans executed for real" row: rename or move it, or use an unconditional figure such as the 0.11 precision on all 360 pairs (REV-07) | SC-7 | minor (EIC W5); minor (R1 W8); minor (R2 W5) | `table: Table 8, row "TWM plans executed for real" (91.58 / 87.59 vs 2 of 50, dagger)` | 4; 4; 4 | EIC, R1, R2 | should_fix | sentence: Table 8 row and footnote | interpretive_ambiguity_remains → table: Table 8 |
| S3 | Limit the "rebuilt from logs" sentences to the study runs, and mark unkept diagnostic results in Tables 3, 8 and 9 (REV-08) | SC-8 | minor (EIC W6); minor (R1 W9) | `text: §3.5 "All tables and figures are rebuilt from these logs."` | 4; 3 | EIC, R1 | should_fix | sentence: §3.5; §8; Table 9 | method_reproducibility_unresolved → section: §3.5 and Appendix E |
| S4 | Label the 40-step hand-check and report per-bin agreement, or present the bins as unvalidated heuristics (REV-10) | SC-10 | minor (EIC W8); minor (R1 W15) | `text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled."` | 4; 3 | EIC, R1 | should_fix | new_data: 40-step hand labels for Table 6 | evidence_gap_remains → table: Table 6 |
| S5 | Enlarge the Figure 3 legend and separate overlapping markers (REV-11) | SC-11 | minor (EIC W9) | `figure: Figure 3, legend under the plot and overlapping light markers at generations 0 and 3` | 4 | EIC | should_fix | other (`figure_file`): Figure 3 | reader_traceability_reduced → figure: Figure 3 |
| S6 | Cut the abstract to at most 200 words (REV-12) | SC-12 | minor (EIC W10) | `text: Abstract "Automated agent-design search must execute every candidate to score it."` | 3 | EIC | consider | sentence: Abstract | editorial_conformance_unmet → section: Abstract |
| S7 | Use §4.4's "no detectable improvement" in the abstract, and report the smallest detectable gain (REV-14) | SC-14 | minor (R1 W5) | `text: Abstract "on 50 held-out games it was no better than a ReAct baseline"` | 4 | R1 | should_fix | sentence: Abstract; §4.4 | claim_scope_unsupported → claim: held-out result |
| S8 | Report game-clustered intervals for φ and precision, and say "no detectable association" (REV-15) | SC-15 | minor (R1 W6) | `text: §1 "its game-level win labels carry no information about real wins"` | 4 | R1 | should_fix | re_analysis: §4.2 game-level labels; §1 | reporting_requirement_unmet → claim: game-level label informativeness |
| S9 | Reconcile 7/20 and 8/20, and quantify run-to-run variance (REV-16) | SC-16 | minor (R1 W7) | `table: Table 3, row tw-simple brief goal (used), column Real` | 4 | R1 | should_fix | re_analysis: Table 3; §3.3; §5.1 | method_reproducibility_unresolved → table: Table 3 |
| S10 | State the 122-candidate total and the selection rule; replay all candidates or a random sample (REV-17) | SC-17 | minor (R1 W8) | `text: §3.4 Angle 4 "the action sequences of up to 50 games that the sim arm won in simulation and lost in reality are replayed verbatim"` | 4 | R1 | should_fix | re_analysis: §3.4 Angle 4; §4.5 | reporting_requirement_unmet → section: §3.4 Angle 4 |
| S11 | State Table 9's goal wording and reconcile Qwen's teacher-forced win marking with Table 6's 55 false wins (REV-18) | SC-18 | minor (R1 W9); minor (R2 W9); DA M8 major shown beside, not counted | `text: Appendix A "Fed real observations, it rarely marks a win"` | 3; 3 | R1, R2 | should_fix | sentence: Appendix A, Table 9 | interpretive_ambiguity_remains → table: Table 9 |
| S12 | Use 2,000 or more replicates, enumerate subsets exactly, and report Monte Carlo error (REV-19) | SC-19 | minor (R1 W10) | `text: §3.4 Angle 2 "Intervals come from 200 bootstrap replicates that resample search and fresh games separately."` | 4 | R1 | should_fix | re_analysis: Table 5; §3.4 Angle 2 | method_reproducibility_unresolved → table: Table 5 |
| S13 | Quote abstract statistics at one sample size, or label each (REV-20) | SC-20 | minor (R1 W13) | `text: Abstract "The simulator overestimates every design by 45 points on average"` | 4 | R1 | should_fix | sentence: Abstract | interpretive_ambiguity_remains → section: Abstract |
| S14 | Bootstrap the behaviour comparison over designs, or state an equivalence margin; keep the scoped wording (REV-21) | SC-21 | minor (R1 W14); DA M6 major shown beside, not counted | `text: §4.5 "Source (iii) is not what broke the evaluator here."` | 3 | R1 | should_fix | re_analysis: §4.5; §6 | claim_scope_unsupported → claim: adaptive shift (iii) |
| S15 | Check whether the object/inventory bin absorbs paraphrase (REV-22) | SC-22 | minor (R1 W15) | `text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled."` | 3 | R1 | should_fix | re_analysis: Table 6 | interpretive_ambiguity_remains → table: Table 6 |
| S16 | Rename or redefine the drift bin, and say that teacher forcing excludes compounding (REV-23) | SC-23 | minor (R1 W15); minor (R2 W7) | `text: §4.5 "No errors were binned as long-horizon drift"` | 3; 4 | R1, R2 | should_fix | sentence: §3.4 Angle 4; §4.5 | interpretive_ambiguity_remains → table: Table 6 |
| S17 | Check the released training split, and say "a single game family (tw-simple)" (REV-26) | SC-26 | minor (R2 W4) | `text: §5 "The released checkpoints were trained on a single TextWorld game."` | 3 | R2 | should_fix | sentence: §5 "What we learned" (2) | claim_scope_unsupported → claim: training distribution |
| S18 | Label the GPT-5 and Claude Sonnet 4.5 baselines "3-shot prompted" (REV-27) | SC-27 | minor (R2 W6) | `text: §4.7 "Both fine-tuned checkpoints are far more accurate than prompted frontier models"` | 5 | R2 | should_fix | sentence: §4.7; Table 8 | reader_traceability_reduced → table: Table 8 |
| S19 | Add the NAS performance-predictor and surrogate-benchmark literature and LLM experience-model environments (REV-28) | SC-28 | minor (R2 W8) | `absence: §2 Related Work, performance-predictor/surrogate-benchmark and LLM experience-model literature; checked §2, §3.4, §5, bibliography` | 4 | R2 | should_fix | section: §2 | reader_traceability_reduced → section: §2 |
| S20 | Replace "state-of-the-art" with "a recent publicly released TWM" (REV-29) | SC-29 | minor (R2 W10) | `text: §6 "with a released state-of-the-art TWM"` | 4 | R2 | should_fix | sentence: §6 | claim_scope_unsupported → claim: conclusion verdict |
| S21 | Recommend reporting sensitivity, specificity and base rate next to precision (REV-33) | SC-33 | minor (R3 W4) | `text: §5 "The first is the precision of simulated wins on the agent's"` | 4 | R3 | should_fix | sentence: §5 "Accuracy is not evaluator validity" | claim_scope_unsupported → claim: proposed diagnostic |
| S22 | Add a stakeholder paragraph: who benefits, costs beyond compute, guidance for practitioners with little real access (REV-34) | SC-34 | minor (R3 W5) | `text: §1 "When the target environment is slow, expensive, or unsafe to explore, this cost limits what can be searched."` | 4 | R3 | should_fix | section: §5 | claim_scope_unsupported → section: §5 implications |
| S23 | Rephrase the expensive-environment transfer as an untested hypothesis (REV-35) | SC-35 | minor (R3 W6); DA M9 major shown beside, not counted | `text: §4.6 "and there the bias we measure would still apply"` | 4 | R3 | should_fix | sentence: §4.6 | claim_scope_unsupported → claim: transfer to expensive environments |
| S24 | Add a paired Angle-1 cost row and a per-resource breakdown, including GPU hours (REV-36) | SC-36 | minor (R3 W7) | `text: §4.6 "the two columns also mix different designs"` | 3 | R3 | should_fix | re_analysis: Table 7; §4.6 | interpretive_ambiguity_remains → table: Table 7 |
| S25 | Add a Related Work paragraph on the reality gap, R&S, multi-fidelity and surrogate endpoints, and refer to it from §5 (REV-37) | SC-37 | minor (R3 W8) | `absence: §2 Related Work and §5 Discussion, reality-gap/R&S/multi-fidelity links; checked §1, §2, §5, §6 and custom.bib` | 4 | R3 | should_fix | section: §2; §5 | reader_traceability_reduced → section: §2 |

### Source-Traceability Checklist

This list is in immutable source order and is not a work order. Author triage (`will_address` / `wont_address` / `not_on_point`) is collected later in the separate author-adjudication sidecar.

- [ ] REV-01 / R1, obligation `must_fix`: Reword the RQ1 headline to match its intervals
- [ ] REV-02 / R2, obligation `must_fix`: Test real-score heterogeneity and a within-game permutation null; restate RQ1
- [ ] REV-03 / R3, obligation `must_fix`: Rewrite the checkpoint claim around equal published accuracy
- [ ] REV-04 / R4, obligation `must_fix`: Name the metrics on which Llama is worse; give the paired optimism interval; call Llama τ_b inconclusive
- [ ] REV-05 / R5, obligation `must_fix`: Hidden state as the most likely explanation; name the rivals; run or state the isolating control
- [ ] REV-06 / S1, obligation `should_fix`: Carry the brief-goal condition into the abstract and conclusion
- [ ] REV-07 / S2, obligation `should_fix`: Fix Table 8's "TWM plans executed for real" row
- [ ] REV-08 / S3, obligation `should_fix`: Scope the "rebuilt from logs" claim; mark unkept diagnostics
- [ ] REV-09 / R6, obligation `must_fix`: Interval for (B−C)−(A−B); reword "about twice"
- [ ] REV-10 / S4, obligation `should_fix`: Label the 40-step hand-check or present the bins as heuristics
- [ ] REV-11 / S5, obligation `should_fix`: Figure 3 legibility
- [ ] REV-12 / S6, obligation `consider`: Abstract at most 200 words
- [ ] REV-13 / R7, obligation `must_fix`: Pooling pre-specification; two game sets as replications; better interval
- [ ] REV-14 / S7, obligation `should_fix`: Held-out wording and smallest detectable gain
- [ ] REV-15 / S8, obligation `should_fix`: Clustered intervals for φ and precision
- [ ] REV-16 / S9, obligation `should_fix`: Reconcile 7/20 vs 8/20; quantify run-to-run variance
- [ ] REV-17 / S10, obligation `should_fix`: Targeted-replay denominator and selection rule
- [ ] REV-18 / S11, obligation `should_fix`: Table 9 goal wording; reconcile with Table 6
- [ ] REV-19 / S12, obligation `should_fix`: Angle-2 Monte Carlo settings
- [ ] REV-20 / S13, obligation `should_fix`: One sample size per abstract statistic
- [ ] REV-21 / S14, obligation `should_fix`: Test or bound the no-shift claim
- [ ] REV-22 / S15, obligation `should_fix`: Object/inventory bin and paraphrase
- [ ] REV-23 / S16, obligation `should_fix`: Drift bin definition and terminology
- [ ] REV-24 / R8, obligation `must_fix`: Separate observable-state from hidden-state errors; closed-door traversal rate
- [ ] REV-25 / R9, obligation `must_fix`: Address the goal-text shortcut reading
- [ ] REV-26 / S17, obligation `should_fix`: Training-split check; "single game family"
- [ ] REV-27 / S18, obligation `should_fix`: 3-shot labels
- [ ] REV-28 / S19, obligation `should_fix`: NAS predictor and surrogate literature
- [ ] REV-29 / S20, obligation `should_fix`: Drop "state-of-the-art"
- [ ] REV-30 / R10, obligation `must_fix`: Conditional screen-then-confirm; top-k retention check; define "finalists"
- [ ] REV-31 / R11, obligation `must_fix`: Split B−C; report A−C
- [ ] REV-32 / R12, obligation `must_fix`: Regime claim as a tested base-rate hypothesis
- [ ] REV-33 / S21, obligation `should_fix`: Sensitivity, specificity and base rate beside precision
- [ ] REV-34 / S22, obligation `should_fix`: Stakeholder paragraph
- [ ] REV-35 / S23, obligation `should_fix`: Transfer claim as a hypothesis
- [ ] REV-36 / S24, obligation `should_fix`: Paired cost row and resource breakdown
- [ ] REV-37 / S25, obligation `should_fix`: Adjacent-field Related Work paragraph

Counts: 37 items. must_fix 12, should_fix 24, consider 1. The roadmap's editorial decision is Major Revision.

**Machine roadmap core (`revision-roadmap/1.1`).** The rows above carry every field of the closed core except `proposed_targets[]` and `block_manifest_sha256`. No block manifest for `paper/main.tex` was bound in this run, and inventing block ids would fabricate write scope. They are therefore left for the dispatching layer to fill from a block manifest built over `base_draft_sha256 = 3ccc8dc0182f731d7a214f124a58d01fdfeab7fea410c1d4f8632859cf949c3e`. Until then, each item's Cost scope locator names its target sections, and those locators are not write authority. No author triage, display order or work order is emitted here.

- **Consensus summary**: One CONSENSUS-3 sub-claim (SC-7); 7 corroborated; 25 single-reviewer; 4 SPLITs arbitrated (SC-3 and SC-4 existence, against R3; SC-5 and SC-9 severity). No DA CRITICAL.
- **Dissenting opinions**: R3 holds that the Llama checkpoint result is a clean illustration that accuracy does not equal evaluator validity (SC-3, SC-4; arbitrated against it on evidence and expertise). EIC rated SC-9 minor because the dominance claim survives on the Angle-1 gap (arbitrated to major). EIC and R1 rated SC-5 minor (arbitrated to major). EIC's preliminary recommendation was Minor Revision; the contract action is Major Revision.

### Journal-Supplied Deadline (Optional Transport)

- **Exact deadline from source letter**: NOT PROVIDED

### Response Letter Instructions

Please respond to every item using `templates/revision_response_template.md`, point by point. Include:
1. a response and a description of the revision for each Required Revision (R1–R12);
2. a response for each Suggested Revision (S1–S25): adopted, or the reason for not adopting it;
3. an acknowledgement of the DA's M5 challenge (search failure not shown to be specific to simulator guidance), which has no roadmap item;
4. change markup in the revised manuscript, and a cross-reference table of new section, table and page locations.

### Closing

We encourage you to consider the reviewers' comments carefully and to submit a substantially revised manuscript. The revised manuscript will undergo another round of review. The panel is unanimous that the paired measurement design and the optimism finding are valuable. The revision should bring the interpretive claims into line with what those measurements support.

---

## Part 3: Reviewer Report Summary (Appendix)

### Journal-Fit Review Report Summary
- Recommendation: Minor Revision (preliminary signal) | Confidence: 4
- Key Point: All rubric components are present and the core finding is well evidenced. Several headline sentences (RQ1 wording, the checkpoint claim, the mechanism, the ratio) are worded more strongly than their intervals support. D5 warn, D6 warn.

### Reviewer 1 (Methodology) Summary
- Recommendation: not stated as a line; D1 block (repairable), D3 warn | Confidence: per-finding 3–4
- Key Point: The bookkeeping is reproducible from the logs and all 8 arithmetic receipts are consistent. The inference is not: the error-source contrast has no interval (its bootstrap interval includes zero), the real scores are homogeneous (p = 0.93), and the pooled τ_b is post hoc.

### Reviewer 2 (Domain) Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: The Word2World protocol and the cited numbers are faithful. The RQ4 mechanism mixes observable-state errors with hidden state and leaves a goal-text shortcut unaddressed, and the checkpoint finding contradicts the published equal accuracies. D2 warn.

### Reviewer 3 (Perspective) Summary
- Recommendation: Major Revision | Confidence: 3
- Key Point: The design reads as sound simulation optimization. The guidance built on it (screen-then-confirm, the "about twice" split, the regime reconciliation, transfer to expensive environments) does not yet follow, and the links to adjacent fields are thin. D4 warn.

### Devil's Advocate Summary
- Recommendation: N/A, findings only
- Key Challenge: No CRITICAL challenge. The strongest MAJOR challenge (M1) is that the real engine cannot rank these 12 designs reproducibly, so the guidance failures cannot be charged to the simulator alone. D3 block (repairable).
