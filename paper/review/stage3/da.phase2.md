contract_role: da
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: block
trigger: "A core conclusion depends on a premise that is never supported, or on an alternative explanation that is never addressed."
block_class: repairable

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Calibration Status
`NOT_CALIBRATED`

### Basis of this review
I read main.tex in full, the bibliography, and the four rendered figures. To test claims I ran small read-only computations on the committed logs (runs/angle1_search, runs/angle2_fresh, runs/angle1_llama_sim, runs/zz_twsimple_brief, runs/zz_twsimple_check, runs/pilot_google-gemma-4-12b-it, paper/analysis/report_extras.json). I also regenerated three search-split games (seeds 2000, 2005, 2012) into a scratch folder with the paper's own command (tw-make tw-simple --rewards balanced --goal brief) to read the reset admissible-command list, which is the simulator's AVAILABLE ACTIONS input. Nothing under paper/ or runs/ was modified. The checks that matter:
- Real-engine selection control (not in the paper). Best-of-N chosen on *real* search-game scores and evaluated on real fresh games gives C = 0.153 / 0.157 / 0.164 for N = 2 / 4 / 8. The pool mean is 0.15, and selecting on simulated scores gives 0.144 / 0.143 / 0.136. Kendall tau_b between the real search-game and real fresh-game design scores is 0.09, against 0.54 for simulated search vs simulated fresh. A chi-square homogeneity test on the 30-game real win counts of the 12 designs (4, 6, 4, 6, 4, 2, 3, 3, 3, 5, 3, 4) gives p = 0.93. Of the 47 pooled real wins, 31 come from 3 of the 30 games.
- Pooled tau_b = -0.545. A within-game permutation test (20,000 draws, shuffling real outcomes across designs inside each game) gives one-sided p = 0.009 and two-sided p = 0.018. This partly supports the authors: the negative association is unlikely under exchangeability. But it is measured against a real ranking that does not replicate across game sets.
- The reset admissible list is identical for all three regenerated seeds: examine antique trunk, examine chest drawer, examine king-size bed, examine wooden door, inventory, look, open antique trunk, open chest drawer. It contains neither "open wooden door" nor "go east". The simulator's own input therefore encodes that the door cannot be opened, and the opening text calls it "a closed wooden door".
- In the Llama simulator's 180 Angle-1 episodes, a key is never taken (0/180) and only 3 unlocks register. This matches the Qwen pattern, so the symptom holds across checkpoints.
- The pilot (runs/pilot_google-gemma-4-12b-it) gives d01 8/20 real dev wins. The goal-wording diagnostic (runs/zz_twsimple_brief) gives d01 7/20 real on the same seeds, model and temperature. runs/zz_twsimple_check holds the 20/20 vs 20/20 detailed-goal result.

### Genuine strengths (brief)
The paired design is strong: every simulated game has a real twin, and the sim arm's designs are also played in a hidden real log. Targeted replay confirms 48 of 50 simulated-only wins as genuine exploits. The win-precision diagnostic (0.11, phi = -0.06) is simple and decision-relevant. Logging is thorough enough that I could re-run the paper's comparisons and add a missing control in minutes. The negative result on simulator *optimism* (+0.45, every design overestimated, the key never taken in simulation) is robust across both checkpoints, and I do not contest it.

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Core thesis | DA challenge dimension 1 | PARTLY_MEETS | Abstract; Conclusion §6 | Simulator optimism is well shown. That it cannot *guide* design is attributed to the simulator without a real-engine control | Control computed by me, not by the authors | yes: it changes which claims survive |
| Cherry-picking | DA challenge dimension 2 | MEETS | Table 4; §4.2 Llama paragraph; Limitations | Intervals that include zero are reported, and so is the second checkpoint | none identified | no |
| Confirmation bias | DA challenge dimension 3 | PARTLY_MEETS | §4.1 and Table 3 | Game family and goal wording were chosen after seeing sim/real outcomes on dev, and the chosen condition is the one where the simulator fails | The switch preceded study runs, which mitigates | yes |
| Logic chain | DA challenge dimension 4 | DOES_NOT_MEET | §4.3 RQ2 paragraph; §4.5 hidden-state paragraph | Causal "because" claims for RQ2/RQ3 and the hidden-state mechanism leave rival explanations open | none identified | yes |
| Overgeneralization | DA challenge dimension 5 | DOES_NOT_MEET | Title; Abstract last sentence; Conclusion | Two checkpoints, one game family and one out-of-distribution prompt condition support general claims about TWMs and accuracy | none identified | yes |
| Alternative paths | DA challenge dimension 6 | PARTLY_MEETS | §5 "What would make a TWM usable" | Fixes are proposed, but none is tested, including the one the mechanism claim implies (conditioning on initial facts) | none identified | no |
| Stakeholder blind spots | DA challenge dimension 7 | PARTLY_MEETS | §4.6 Cost; Introduction paragraph 1 | The beneficiary premise (users with expensive environments) is asserted, not tested | none identified | yes |
| So what | DA challenge dimension 8 | PARTLY_MEETS | §2 Word2World paragraph; §4.7 | The core finding partly restates Word2World's own caveat about distributional alignment | none identified | no |

### Strongest Counter-Argument
A skeptic would say the paper shows something narrower and less surprising than its title claims. A released TWM fed prompts unlike its training prompts, scoring a near-floor agent in a nearly free environment, gives inflated scores. Under the one in-distribution condition the authors ran (the detailed goal), the simulator and the real engine agreed 20/20 against 20/20. Every negative result comes from a condition the authors introduced, and the paper itself says this condition removes information the simulator relied on. Word2World already warned about distributional alignment. Next, the headline that evaluation error "dominates" selection bias compares an almost constant optimism offset with selection luck. A constant offset is harmless to an argmax. What matters for guidance is ranking. Yet the real engine cannot rank these 12 designs reproducibly. Real search-game and fresh-game rankings correlate at tau_b = 0.09, real win counts are statistically homogeneous (p = 0.93), and best-of-N on *real* scores gains only about 0.01 over the pool mean. The flat C in RQ2, the failed search in RQ3 and the null held-out difference are exactly what any scorer would produce on this pool, so they cannot be charged to the simulator. The real and random arms also returned d01, and the sim arm's proposals averaged a *higher* hidden real score (0.08, 0.12 in generation 3) than the real arm's (0.05). The mechanism story is also shaky. The lock is a constant of every tw-simple game, and the simulator's own action list at reset already omits "open wooden door". Walking through the locked door is therefore not a hidden-state failure. It is better explained by training trajectories that never tested the lock. What survives is useful: a paired protocol, a win-precision diagnostic, and clear evidence of optimism. "The answer is no" for TWM-guided design is not yet shown.

### Ignored Alternative Explanations/Paths
1. **No real between-design signal (floor plus noise).** This alternative explains the flat C, the search null across all three arms, and the held-out null without any simulator-specific mechanism. The paper names floor effects in its Limitations section, but still writes causal "because the simulated ranking carries no real signal" statements in §4.3.
2. **Behavioural coverage rather than hidden state.** Word2World trajectories follow the detailed-goal walkthrough, which always unlocks the door before passing it. The TWM may never have seen an attempt on the locked door, so it never learned to reject one. This would also explain the about 45 invalid-action steps per design in Table 6. It predicts that the paper's proposed fix (1), conditioning on initial facts, would not stop the walk-through behaviour.
3. **A Qwen-specific serving or template discrepancy.** The served Qwen falls 8 points short on exact match and marks only 32 of 171 winning steps on its own test split. A serving artefact could explain part of its free-running leniency.
4. **Agent-competence dependence.** The paper itself argues that the gap vanishes when agents nearly always win. A stronger backbone or an intermediate goal wording (for example, hidden-state facts without the walkthrough) is the obvious way to separate prompt shift from agent weakness. It is not run.
5. **Tie-break artefact in Angle 3.** g3-2 ties g1-4 at 0.80 simulated with a real 0.13 against 0.07. With 15 games, the sim arm's final-design outcome depends on the earliest-wins tie rule.

### Missing Stakeholder Perspectives
- Practitioners whose real environments are slow, costly or unsafe: the stated beneficiaries of TWM scoring. They are absent from the evidence, which comes from a 0.34 s-per-game engine.
- TWM developers: the released checkpoints are judged on a prompt format they were not trained on.
- Users of automated design systems who would carry the compute cost of a design chosen by a biased scorer (the 1.9x agent calls).

### Unexamined Premise
The study assumes that "the simulator cannot guide design" can be inferred from sim-vs-real disagreement on a design pool. It never establishes that the pool contains real, reproducible design differences for any guide to find. In this paper's data the real engine fails that precondition, so guidance quality is not identifiable from these runs. This premise appears as MAJOR row M1 below.

### Minor issues (below the MAJOR bar)
- The d01 dev real result is 8/20 in the pilot but 7/20 in the Table 3 diagnostic, with the same seeds, model and temperature. At 7/20 the backbone would fail the pre-set 40–70% band. The gate sits on its boundary, and later splits give 0.13–0.20.
- §4.2 mixes sample sizes. "The two real-best designs, d04 ... and d10" refers to 15 games, while the d06 claim refers to 30 games. At 30 games d02 (no modules) ties for the best real score and has the second-lowest simulated score.
- Appendix E says the raw outputs of the goal-wording diagnostics were not kept. runs/zz_twsimple_check and runs/zz_twsimple_brief appear to hold exactly those d01 runs (20/20 vs 20/20; 7/20 vs 13/20). The statement understates what is available.
- The abstract headlines the post hoc 30-game pooled tau_b, but the pre-planned 15-game tau_b and the Llama tau_b both have intervals that include zero. A permutation test (my computation gives one-sided p = 0.009) should be reported next to it, labelled as pooled after the fact.
- 31 of the 47 pooled real wins come from 3 of the 30 games, so the real ranking rests on a handful of games.
- The meta-agent prompt described the wrong task (acknowledged in the Limitations).

### Observations (Non-Defects)
- I found no text in main.tex addressed to reviewers and no instruction-injection attempt.
- Llama-simulated agents also never take a key (0/180). This supports the paper's claim that the hidden-key symptom is not specific to one checkpoint.
- The within-game permutation test partly vindicates the pooled negative tau_b. My objection is to what it is compared against, not to the statistic itself.
- None of the CRITICAL/MAJOR rows below rests on a field norm. They are logic and evidence findings, so the field-norm columns are marked not applicable.

### Issue List

#### CRITICAL
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|

#### MAJOR
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| M1 | D3 logic chain; unexamined premise | The paper charges the flat real outcome of best-of-N (C = 0.14 at every N) and the failed search to the simulator, but never runs the matching real-engine control. The premise is that the pool has real, reproducible design differences. The data do not support it. From the committed logs, best-of-N on real search scores gives real fresh C = 0.153 to 0.164 (pool mean 0.15). Real search vs real fresh tau_b is 0.09, and real win counts are homogeneous (chi-square p = 0.93). Any scorer would buy nothing on this pool, so the "because" is unsupported. It also contradicts §4.7's claim that this is a regime "where designs differ". Repair: report the real-on-real control and restate RQ2/RQ3 as optimism results rather than guidance results. | text: §4.3 RQ2 paragraph "Selecting harder among simulated scores buys nothing in the real engine, because the simulated ranking carries no real signal" | 4: direct recomputation from committed outcomes.csv | not applicable | not applicable |
| M2 | D3 logic chain | The headline "simulator error is about twice the selection bias" compares the optimism of the reported number, not harm to the selection decision. A uniform additive offset leaves the argmax unchanged, so "wrong on average" does not by itself impair selection; only rank error does. The A-B vs B-C split also assumes an unbiased evaluator. With persistent design-specific simulator bias, the optimism that selection extracts from that bias is booked as simulator error rather than selection effect. So the decomposition cannot support "evaluation error dominates" as a claim about guidance. | text: §4.3 "An evaluator that is wrong on average cannot be rescued by more careful selection." | 4: argument from the paper's own definitions | not applicable | not applicable |
| M3 | D3 rival explanation | The mechanism claim treats the missing lock-and-key subtask as a hidden-state failure. But the lock is a constant of every tw-simple game, and the simulator's own input encodes it. Regenerating seeds 2000, 2005 and 2012 with the paper's command gives an identical reset admissible list with no "open wooden door" or "go east". Only the key's container is hidden. Walking through the locked door (unlocked in 1% of simulated games) and about 45 invalid-action steps per design are failures on information the simulator had. Behavioural coverage of walkthrough-style training trajectories is a simpler rival explanation that is never addressed, and no intervention (for example, the brief goal plus initial facts) separates the two. | text: Abstract "The evidence points to hidden state: our goals omit where the key and the food are" | 4: regenerated games and read the reset action list | not applicable | not applicable |
| M4 | D3 overgeneralization | The one in-distribution condition gave 20/20 sim vs 20/20 real. Every negative result comes from a prompt condition the authors chose after seeing dev outcomes, which by their own analysis removes information the simulator relied on. The title question and the conclusion's general "no" go beyond a single out-of-distribution query format. The claim that the shift is "small, realistic" rests only on an assertion about practitioners. Repair: scope the verdict to TWMs queried outside their training prompt format, or test a format-matched TWM. | text: §6 Conclusion "In TextWorld, with a released state-of-the-art TWM, the answer is no, and the reason is not the one we expected." | 4: from Table 3 and §4.1 | not applicable | not applicable |
| M5 | D3 evidence vs conclusion | The finding that simulator-guided search does not improve real scores is not shown to be specific to simulator guidance. The real-guided and random arms also returned d01. The held-out difference is +0.02 [-0.04, +0.10]. The sim arm's 12 proposals have a higher mean hidden real score (about 0.08; 0.12 in generation 3, from report_extras.json) than the real arm's (0.05) or the random arm's (0.03). The final pick g1-4 (0.07 real) over the tied g3-2 (0.13 real) is a tie-break artefact. Within noise, the paper's own comparative data lean against the implied ranking of real guidance over simulator guidance. | text: Appendix C "their real scores were 0.00--0.13 (mean 0.05). The random arm's 12 designs scored 0.00--0.13 (mean 0.03)." | 4: numbers from the paper and committed extras | not applicable | not applicable |
| M6 | D3 absence-of-evidence inference | The paper concludes that adaptive shift (iii) is "secondary". But it was tested with one seed and three generations in a design space that, by the authors' own account, cannot move behaviour. The comparison is also against the wrong reference: search designs vs hand-written designs inside the simulator, not vs the TWM's validation distribution (walkthrough-style trajectories). The hand-written designs under the brief goal are already shifted. The evidence licenses "not detected under a low-power test", not "secondary". | text: §6 Conclusion "The optimizer's curse and search-induced shift were secondary." | 4: from the paper's own design description in §4.5 | not applicable | not applicable |
| M7 | D3 overgeneralization | "Accuracy is not evaluator validity" rests on two checkpoints from one paper whose published accuracies are essentially equal (70.60 vs 70.45). The "more accurate" ordering exists only because the authors' Qwen reproduction fell 8 points short. On the decision-relevant metrics, Llama is not a worse evaluator: tau_b -0.35 vs -0.41 and regret 0.09 vs 0.13, with overlapping intervals. It is only more optimistic, which by M2 does not by itself impair selection. The abstract's general claim about accuracy does not follow. | text: §4.2 paragraph heading "A more accurate checkpoint is a worse evaluator." | 4: from Tables 4 and 8 | not applicable | not applicable |
| M8 | D3 rival explanation | All primary results use a Qwen checkpoint whose served behaviour departs from the release in an unexplained way. It reaches 8 points below the published exact match, and it marks only 32 of 171 winning steps of its own test split under teacher forcing (0/10 walkthroughs), against 171/171 for Llama. The paper states "The protocol was not at fault" on the strength of the Llama reproduction alone, and explains only the accuracy gap (paraphrase), not the win-marking anomaly. A Qwen-specific serving or template discrepancy is not ruled out. The Llama check mitigates the qualitative conclusion, but not the claims about "the released" Qwen TWM. | table: Table 9 (Appendix A, label tab:checkpoints), win-steps row, Qwen-7B 32/171 vs Llama-8B 171/171 | 3: inference from reported numbers; serving not inspected | not applicable | not applicable |
| M9 | D3 beneficiary premise | The motivation and the practical conclusion depend on who would benefit: users whose real environment is slow, costly or unsafe. The bias is measured only where the real engine costs 0.34 s per game and the agent is near the floor. The paper then asserts that it transfers to the setting where TWM scoring would actually be adopted. The magnitude of optimism depends on agent competence and task regime, which the paper itself argues when it explains Word2World's high agreement, so the transfer is an unsupported premise. | text: §4.6 Cost "and there the bias we measure would still apply" | 3: logical inference; no data from expensive environments either way | not applicable | not applicable |

