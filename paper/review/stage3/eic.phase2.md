contract_role: eic
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: warn
trigger: "Structure and format are compliant but clarity suffers in places"

### D6: venue_fit_and_contribution
score: warn
trigger: "a contribution statement that needs tighter hedging"

## Review Body

criteria_binding_unavailable

### Reviewer Identity
Course instructor-style editor for the CSE 595 (NLP) final project report (ACL final-version format, main text at most 11 pages). I am a senior NLP researcher who has chaired empirical-evaluation tracks. I read student reports for scope, honesty of claims and completeness against the stated rubric. Per Card #1, the statistical validity of the intervals and the domain accuracy of the Word2World reproduction are outside my remit. I do not score them.

### Overall Recommendation
Minor Revision. This is a preliminary signal for the synthesizer, not a decision.

### Confidence Score
4. Confidence describes my uncertainty and scope only.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The report asks whether a frozen text world model (the released Word2World TextWorld checkpoint) can stand in for the real engine when an automated agent-design search selects on its scores. Twelve hand-written designs, a best-of-N decomposition, a three-arm archive search with a hidden real score, and replay-based error analysis are each paired game by game with the real engine. The headline result is clear and well evidenced: before any selection, the simulator overestimates every design by about 45 points, and only 11% of simulated wins are real wins. The search therefore optimizes a signal that is already wrong. As a course final report it is unusually complete. All nine rubric components are present and substantive. Deviations from the proposal (game family, goal wording, smaller sizes) are disclosed with their reasons and timing. The comparison with published results uses the same test split and the same checkpoints.

The weaknesses are mostly about how strongly some headline sentences are worded compared with the intervals and comparisons behind them:
- the ranking result is called "inversely related" in the abstract, and the "What we learned" section calls the negative rank correlation "real", although the interval only just excludes zero;
- "a more accurate checkpoint is a worse evaluator" rests on an accuracy gap that exists only in the authors' own reproduction, and on metrics that do not all point the same way.

There are also smaller presentation and consistency issues. None of these threatens the core contribution. All of them can be fixed by rewording, so I signal Minor Revision.

### Strengths

### S1: Every rubric component is present and substantive
The report has every rubric section: Introduction, Related Work, a detailed Approach (§3), Evaluation with configuration and approach comparisons (§4.1–§4.6), a comparison with published results (§4.7, Table 8), Discussion with "What we learned", Limitations, Conclusion, Division of Work, Code, and References. None of them is only a heading. The codebase URL appears twice, in §1 and §8.
**Evidence Anchor**: text: §8 "The codebase, with frozen configurations, all run logs, analysis scripts"

### S2: Clear research question and a structure that follows it
One research question splits into four RQs, and each RQ maps onto one of the three named error sources. Each RQ gets its own Evaluation subsection. The Discussion answers "which error source dominates" in the same terms. Title, abstract, findings and conclusion tell one consistent story.
**Evidence Anchor**: text: §1 "How does the reliability of a TWM evaluator change when a search repeatedly selects and generates agent designs using its scores?"

### S3: Deviations from the plan are disclosed with their reasons and timing
The switch from general TextWorld games to `tw-simple`, the choice of the brief goal, and every reduction in study size are stated where they first matter, with the reason for each. The report also says the game-family switch happened before any study result was collected. This answers the Card's main concern about whether a reader of the proposal can follow why the study changed.
**Evidence Anchor**: text: §4.1 "before collecting any study result"; §3.5 "The study is smaller than proposed"

### S4: The comparison with published results meets the rubric, with a fair like-for-like part
Table 8 compares next-state accuracy for both checkpoints on Word2World's own test split, which is a true like-for-like reproduction. It is honest about the 8-point Qwen shortfall. The agent-level rows label their setting differences (agents, goal wording) in the table itself, and Table 3 connects the two regimes: with the detailed goal, both engines win 20/20 games.
**Evidence Anchor**: table: Table 8, next-state exact-match rows (Qwen 70.60 vs 62.3; Llama 70.45 vs 71.8)

### S5: "What we learned" reports lessons from doing the project
Card focus item 3 asks whether this section reports process lessons rather than restating results. Most items do. Lesson (2) is about checking the simulator's training distribution before building the pipeline. Lesson (4) is about offline oracle tests missing failures that only live runs exposed. Lesson (3) is about logging a hidden real score. These are lessons a reader can transfer to other projects.
**Evidence Anchor**: text: §5 "Offline tests with oracles are not enough."; "Check the simulator's training distribution before designing the study."

### S6: An actionable recommendation for the field
The Discussion turns the findings into two cheap checks that a TWM-based evaluation could report before any search: the precision of simulated wins on the agent's own free-running trajectories, and agreement on the first transition that reveals hidden state. This gives the measurement study practical value beyond this one setting.
**Evidence Anchor**: text: §5 "We recommend that TWM-based evaluation report both, alongside exact-match accuracy."

### S7: Clear Division of Work and AI-use disclosure
Each member's angle and shared component is named specifically enough to attribute effort, and one member's extra GPU-execution role is stated. The AI-assistance statement says what was assisted and what the authors were responsible for.
**Evidence Anchor**: text: Use of AI Assistants "The authors designed the study, made every methodological decision, ran the experiments and checked the reported numbers against the logs."

### S8: The mechanism figure carries the argument at a glance
Figure 4 shows in five bar pairs that the lock-and-key subtask disappears in the simulator: took the key 98 vs 0, unlocked the door 89 vs 1, while win rates go the other way. Figure 1's two panels do the same for the ranking result. Both are readable without the text.
**Evidence Anchor**: figure: Figure 4, subgoal bars "took the key" and "unlocked the door" by engine

### Weaknesses

### W1: The ranking result is worded more strongly than its intervals support
**Problem**: The abstract states without qualification that the simulator's ranking "is inversely related to the real one", citing τ_b = −0.55 at 30 games. In §5, "What we learned" item (5) says pooling "showed that the negative rank correlation is real". The body is more careful. The 15-game estimate (−0.41) has an interval that includes zero, and the Llama replicate (−0.35) does too. The 30-game interval, [−0.65, −0.03], "just excludes zero". It reuses the Angle-2 games for a second purpose, as §5.1 admits. All 12 real scores also lie between 0.00 and 0.20, so the real ranking is close to a set of ties.
**Evidence Anchor**: text: Abstract "its design ranking is inversely related to the real one"; §5 "pooling the Angle-2 games showed that the negative rank correlation is real"
**Why it matters**: RQ1 is the first headline answer, and the abstract is what most readers will cite. The supported claim is narrower: the ranking is not positively related, the point estimate is negative in all three settings, and it is significant only in the pooled 30-game analysis.
**Suggestion**: Change the abstract and "What we learned" (5) to say that the point estimates are negative in all three settings and that the interval excludes zero only at 30 pooled games. Remove "is real". The body's wording already does this and can serve as the model.
**Severity**: Major
**Confidence**: 4 — core expertise: reading empirical NLP evaluation claims against reported intervals; the bootstrap itself is the methodology seat's remit

### W2: "A more accurate checkpoint is a worse evaluator" is not supported as worded
**Problem**: Finding (5), the §4.2 paragraph heading and the Conclusion all say that the checkpoint with better next-state accuracy is a worse evaluator. The accuracy gap (71.8% vs 62.3%) exists only in the authors' own measurement. In the published numbers the two checkpoints are tied (70.45% vs 70.60%), and the report attributes its Qwen shortfall mainly to paraphrased flavour text. "Worse" also holds only for some metrics. Llama is worse on mean gap (+0.61 vs +0.45) and on disagreement. Its τ_b (−0.35 vs −0.41) and regret (0.09 vs 0.13) are slightly better, and all of these intervals overlap widely at 15 games. The abstract's wording ("A second checkpoint that reproduces its paper's accuracy is even more optimistic") is accurate. The other three places are not.
**Evidence Anchor**: text: §1 "A second released checkpoint with better next-state accuracy is an even more optimistic evaluator."; §6 "A checkpoint with better next-state accuracy was worse as an evaluator."
**Why it matters**: This is one of five numbered findings and the Conclusion's second-to-last sentence. A reader will take away a general claim, that higher next-state accuracy predicts a worse evaluator, which a comparison of two checkpoints (that are equal by published accuracy) cannot carry. The narrower claim is well supported and still interesting: a checkpoint that reproduces its published accuracy is also strongly optimistic, so accuracy does not certify a checkpoint as an evaluator.
**Suggestion**: Use the abstract's wording in Finding (5), the §4.2 heading and the Conclusion. Say "more optimistic" rather than "worse evaluator", or name the metrics on which it is worse.
**Severity**: Major
**Confidence**: 4 — core expertise: claim-to-evidence alignment; numbers read directly from Tables 4 and 8

### W3: The hidden-state mechanism is inferred from observations, not tested by an intervention
**Problem**: The report attributes the optimism to the brief goal removing hidden-state information. The evidence for this is strong but observational. Every first observation differs, the simulator never mentions a key, and 48 of 50 replays confirm the gap. No condition supplies the hidden state while keeping the exploration task, such as the brief goal plus the game's initial facts. The one comparison point, the detailed goal, mixes hidden-state information with a full walkthrough, so it cannot separate the two. The text says "gives evidence", which is appropriately hedged. The Conclusion, however, presents the cause as settled ("the reason is not the one we expected"), and recommendation (1) is untested.
**Evidence Anchor**: text: §4.1 "gives evidence that this shift removes information the simulator relied on"
**Why it matters**: RQ4's answer is part of the contribution. With the current evidence it is a well-supported hypothesis, not a demonstrated cause.
**Suggestion**: In the Conclusion and Findings (4), call it the most likely explanation, and name the missing ablation (brief goal plus initial facts) as future work or as a small added run.
**Severity**: Minor
**Confidence**: 3 — editorial judgement on causal wording; whether the explanation is correct in the domain belongs to the domain seat

### W4: The abstract does not say that the brief goal is outside the simulator's training format
**Problem**: The abstract says "our goals omit where the key and the food are". It does not say that the simulator was trained on detailed, walkthrough-style goals, or that the study left general TextWorld games because the simulator never reported a win on them. Both facts are stated in the body, and §5.1 calls the brief goal "a deliberate shift". A reader of the abstract alone could take the result as a property of TWM evaluators under selection, rather than of one checkpoint family under a prompt shift.
**Evidence Anchor**: text: Abstract "our goals omit where the key and the food are"; §5.1 "The brief goal is a deliberate shift from the simulator's training prompts."
**Why it matters**: The Card asks whether deviations are disclosed where they matter. This one shapes how the headline should be read, and the general title makes this more pressing.
**Suggestion**: Add one clause to the abstract saying that the brief goal differs from the walkthrough-style goals the simulator was trained on.
**Severity**: Minor
**Confidence**: 4 — core editorial remit: whether the abstract and body are consistent

### W5: One row of Table 8 sets a selected-subset count against an unconditional published rate
**Problem**: The row "TWM plans executed for real" sets Word2World's 91.58% / 87.59% next to "2 of 50". The 50 games were chosen because they were simulated wins and real losses, so a low real success rate on them follows from how they were chosen. The dagger footnote explains this, but the row's layout invites reading it as a like-for-like rate.
**Evidence Anchor**: table: Table 8, row "TWM plans executed for real" (91.58 / 87.59 vs 2 of 50, dagger)
**Why it matters**: The comparison with published results is a rubric item. The rest of Table 8 is careful, and this row is the one place where a reader could draw a wrong comparison.
**Suggestion**: Move the replay result out of the comparison column into a footnote or the text. Alternatively, rename the row so it is clearly a different measurement, such as "replay of sim-only wins".
**Severity**: Minor
**Confidence**: 4 — direct reading of the table and its footnote

### W6: The claim that every table and figure is rebuilt from logs conflicts with Appendix E
**Problem**: §3.5 says all tables and figures are rebuilt from the logs, and §8 says the scripts rebuild every table and figure. Appendix E says that the raw outputs of the diagnostic runs behind §4.1 and Appendix A were not kept, except for the Qwen validation run. Those runs include the goal-wording check (Table 3), the walkthrough and `custom`-game win-marking tests (Table 9), and the Llama accuracy figure used in Table 8.
**Evidence Anchor**: text: §3.5 "All tables and figures are rebuilt from these logs."; Appendix E "their raw outputs were not kept, except the Qwen validation run"
**Why it matters**: Table 3 supports the study's main configuration decision, and the Llama row of Table 8 is part of the rubric's comparison with published results. Readers should know which numbers they can regenerate.
**Suggestion**: Limit the §3.5 and §8 sentences to the study runs, and state there that the Table 3, Table 9 and Llama-accuracy numbers come from diagnostic runs whose raw outputs were not kept.
**Severity**: Minor
**Confidence**: 4 — the two statements contradict each other in the text itself

### W7: The "about twice" ratio of simulator error to selection bias is stated more firmly than its intervals allow
**Problem**: The abstract says simulator error is "about twice" the selection bias, and §4.3 gives "2.2–3 times as large". At N = 8 the intervals are A−B [−.00, +.54] and B−C [+.07, +.66], which overlap almost completely. No interval is reported for their difference or ratio. The Discussion is more careful ("intervals that reach zero").
**Evidence Anchor**: text: Abstract "is about twice the selection bias (+0.20)"
**Why it matters**: The claim that evaluation error dominates does not depend on this ratio, since Angle 1 already shows a +0.45 bias before any selection. But the ratio is quoted as a result in its own right.
**Suggestion**: Present the ratio as a point-estimate comparison and add that the intervals overlap. Alternatively, report a bootstrap interval for the difference between B−C and A−B.
**Severity**: Minor
**Confidence**: 3 — editorial reading of the reported intervals; whether this test is the right one is the methodology seat's remit

### W8: The final report says a planned validation has not been done
**Problem**: §5.1 says a 40-step hand-validation sample of the error bins "has not yet been labelled". Table 6's bins and the "mostly about objects" paragraph depend on these rule-based labels.
**Evidence Anchor**: text: §5.1 "A 40-step sample was drawn for hand validation but has not yet been labelled."
**Why it matters**: A final report should not contain pending work. At 40 steps the labelling is small enough to finish, and leaving it undone weakens the one Angle-4 table built on heuristic labels.
**Suggestion**: Label the sample and report agreement with the rules. If that is not possible, present the bins as unvalidated heuristics and remove the "has not yet" wording.
**Severity**: Minor
**Confidence**: 4 — disclosed in the text

### W9: Figure 3's legend is very hard to read at printed size
**Problem**: The five-entry legend under Figure 3 is set in very small type, roughly 5 pt at column width. The light jittered markers overlap at generations 0 and 3, so individual designs are hard to tell apart.
**Evidence Anchor**: figure: Figure 3, legend under the plot and overlapping light markers at generations 0 and 3
**Why it matters**: Figure 3 is the only visual for RQ3. Readers who print the report will struggle to decode it.
**Suggestion**: Enlarge the legend font to match the axis labels, or move the explanation of the series into the caption. Increase the jitter, or use separate marker shapes for the simulated and hidden-real points.
**Severity**: Minor
**Confidence**: 4 — inspected the compiled PDF page

### W10: The abstract is longer than the ACL guideline
**Problem**: The abstract is about 230 words. The ACL style guidance asks for no more than 200.
**Evidence Anchor**: text: Abstract "Automated agent-design search must execute every candidate to score it."
**Why it matters**: The rubric names the ACL final-version format. Cutting the abstract would also make room for the hedges suggested in W1 and W4.
**Suggestion**: Cut about 30 words, for example by merging the two sentences on the second checkpoint and the closing sentence.
**Severity**: Minor
**Confidence**: 3 — word count from the source; I do not know whether the course enforces the 200-word guidance

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D5 writing_and_structure | contract D5; Card #1 focus item 4 | PARTLY_MEETS | see S2, S8, W5, W9, W10 | Organisation, page limit (main text ends p. 10) and ACL format are compliant. Clarity suffers in Figure 3, in one row of Table 8, and in the abstract's length. | Legibility judged at printed size | yes: these are fixable clarity issues, which meets the D5 warn trigger |
| D6 rubric completeness | Card #1 focus item 1; instructor rubric (9 components) | MEETS | see S1, S4, S7 | All nine components are present and substantive | criteria_binding_unavailable; rubric as supplied by the user | no |
| D6 contribution scoped to evidence | contract D6; Card #1 focus item 2 | PARTLY_MEETS | see W1, W2, W3, W4, W7 | The core contribution is well supported. Several headline sentences overstate it. | Interval validity belongs to the methodology seat | yes: the D6 warn trigger on hedging |
| D6 "What we learned" | Card #1 focus item 3 | MEETS | see S5 | Mostly process lessons. Item (5) restates results and overclaims (W1). | none identified | no |

These judgements are not totalled, weighted or mapped mechanically to the recommendation.

### Detailed Comments

#### Journal Fit
The report fits the venue: an empirical NLP question about LLM agents and learned simulators, in ACL final format, with main text ending on page 10 of the 11 allowed. The rubric's two demanding items are both met. Comparisons between approaches and configurations come from the game-family and goal-wording comparison, the three search arms and the two checkpoints. The comparison with published baseline results is in §4.7.

#### Originality
Using a TWM as the selection signal inside a design search, rather than measuring its next-state accuracy or its help to one agent, is a clear and correctly positioned gap (§2). The paired design and the hidden real log for the sim arm are what make the three error sources separable. This is the report's main methodological idea.

#### Significance
The cost table (Table 7) and the published-results comparison together make an argument that matters beyond the course: in the regime where agents mostly fail, which is the regime a design search works in, a simulator that looks accurate can be a badly biased scorer. One study of one environment and one simulator family limits how far this generalizes, and the Limitations say so.

#### Structural Coherence
The argument runs from motivation through RQs, setup, configuration, the four angles, cost, the published comparison, discussion and conclusion without gaps. The Conclusion answers the research question directly. Where coherence slips, it is in wording strength: W1, W2 and W3.

#### Title & Abstract
The title is a question the report answers, but it is broader than the single-environment, single-paper evidence. The abstract partly makes up for this with "a frozen, publicly released TWM", but omits the training-format shift (W4) and is over length (W10).

#### Conclusion
It is concise and answers the question. It should match the abstract's narrower checkpoint wording (W2) and call the mechanism the most likely explanation (W3).

### Questions for Authors
1. All 12 real scores fall between 0/15 and 3/15. How many tied pairs does the real score vector have at 15 and at 30 games, and does τ_b stay negative if designs with tied real scores are collapsed?
2. Can you run, even on the 20 dev seeds, a brief-goal condition that also gives the simulator the game's initial facts? That would test the hidden-state explanation directly.
3. Which numbers in Tables 3, 8 and 9 can a reader regenerate from the committed logs, and which only from the project log's notes?

### Minor Issues
- Table 1's 30-game columns use Angle-2 data before Angle 2 is described in §3.4. A short pointer in the caption already exists, and one in the text would help.
- The running text of §4.2 gives the Llama τ_b without its interval, which appears only in Table 4, while the Qwen interval is given in the text. Add it for parity.
- Table 2's caption says "plus 30 pilot games", while Table 7 counts games over "all runs". One sentence saying whether pilot games are inside Table 7's counts would remove the ambiguity.
- Main.tex contains no text aimed at reviewers or graders. I checked for instruction-like content and found none.
