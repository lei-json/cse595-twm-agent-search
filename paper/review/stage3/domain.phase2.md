contract_role: domain
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: warn
trigger: "Localised inaccuracies that leave the core findings intact"

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Reviewer Identity
Peer Reviewer 2 (Configuration Card #3): NLP researcher working on LLM agents in interactive text environments (TextWorld, ALFWorld, ScienceWorld) and on LLMs as world models and environment simulators, familiar with the Word2World line of work and with ADAS, AFlow and AgentSquare.

### Overall Recommendation
Major Revision (domain view). The measured facts behind RQ1 to RQ3 are described accurately and the core finding (the simulator is a biased evaluator before any selection) survives my checks. Two interpretive headline claims do not: the hidden-state account of the RQ4 mechanism, and the "more accurate checkpoint is a worse evaluator" finding. Both need rewriting, and the first needs one control run or an explicit reframing.

### Confidence Score
4

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper scores 12 typed agent designs on one Gemma backbone in real TextWorld (tw-simple, brief goal) and in the released Word2World Qwen2.5-7B text world model, and splits the optimism of simulator-guided selection into evaluation error, selection bias and adaptive shift. From the domain side the work is careful. I checked the Word2World protocol reproduction against the repository (`env/twm_env.py`). I checked the cited Word2World numbers against the paper (Table 1 TextWorld exact match: 70.60 Qwen, 70.45 Llama) and its statement that exact match is a conservative lower bound for TextWorld; I also checked the Wang et al. (2024) figure of at most 59.9% on non-trivial transitions. All are faithful. The paired design with a hidden real log is the right way to answer the question.

The main domain problems are in interpretation. (1) The mechanism section says the simulator "fills in" a world without the lock-and-key subtask because hidden state is missing. But the door's closed, non-openable state is visible in the simulator's own input, so walking through the door is a dynamics error on observable state, not hidden-state imputation (W1). The "prior" reading also fits poorly with a game family where the key is always in a bedroom container (W3). (2) The two checkpoints have essentially identical published accuracy, and the authors put most of Qwen's reproduction gap down to paraphrase. That leaves "a more accurate checkpoint is a worse evaluator" unsupported; the data instead point to win-marking leniency (W2). Smaller issues: the training-distribution claim, a non-like-for-like comparison row, unlabelled 3-shot baselines, the drift-bin terminology, and a missing literature stream (NAS performance predictors and surrogate benchmarks). I recommend major revision of the RQ4 and checkpoint framing; the RQ1 to RQ3 measurements can stand.

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D2 domain_accuracy: description of the simulator and protocol | Contract D2; Phase 1 scoring plan | MEETS | text: §3.2 "We reproduced Word2World's interaction protocol from its code and released data." | Matches `env/twm_env.py` and Word2World's published protocol | Training-split contents not verified (W4) | no |
| D2: representation of prior work | Contract D2 | PARTLY_MEETS | table: Table 8 rows (published numbers) | Numbers are correct; 3-shot setting unlabelled, one row not comparable (W5, W6) | none identified | no, localised |
| D2: mechanism claims (RQ4) | Contract D2; Card #3 focus 3 | PARTLY_MEETS | figure: Figure 4 subgoal bars; Appendix D | Door traversal contradicts observable state in the simulator input (W1, W3) | Based on my regeneration of seed 2012 and the logged first steps | yes, headline mechanism must be reworded |
| D2: checkpoint comparison (finding 5) | Contract D2; Card #3 focus 2 | DOES_NOT_MEET | text: §4.2 heading and conclusion | Published accuracies equal; own explanation calls the gap paraphrase (W2) | n = 2 checkpoints | yes, headline finding must be reworded |
| D2: literature coverage | Contract D2; Card #3 focus 4 | PARTLY_MEETS | absence (W8) | Core TWM and agent-design work cited; surrogate-predictor stream missing | Coverage date = review date | no |

Do not total, weight, average, or mechanically map these judgements to the recommendation.

### S1: Faithful, verified reproduction of the Word2World protocol
The system message, verbatim user turns, the `[SUCCESS]` marker, no loss marker, full history re-sent and greedy decoding all match `env/twm_env.py`, and the authors validated the wrapper end to end with an engine-backed oracle. Reproducing the Llama checkpoint's published accuracy (71.8 vs 70.45) is strong evidence that the simulator is served correctly. This matters because the whole study rests on the simulator being the published artifact, used as published.
**Evidence Anchor**: text: §3.2 "an oracle that answers from the real engine in this exact format reproduced every real outcome on 48 design--game pairs"

### S2: A paired design with a hidden real log fits the domain question
Logging every sim-arm design in the real engine, in a log the search never reads, gives the field a direct measure of what a simulator-guided search would have shipped. That is more informative than the next-state accuracy and agent-utility metrics Word2World reports. The game-level precision of simulated wins (0.11) is a useful, transferable diagnostic.
**Evidence Anchor**: text: §3.4 Angle 3 "every one of its designs is also played in the real engine into a log the search never reads"

### S3: Prior work is cited accurately
I checked the cited claims. Wang et al. (2024) do report at most 59.9% accuracy on non-trivial transitions in ByteSized32-State-Prediction. Word2World's Table 1 does give 70.60 and 70.45 for TextWorld and states that exact match is a conservative lower bound there. AgentSquare does use an LLM-based performance predictor, and AFlow does use MCTS over workflows. The related-work characterisations are faithful.
**Evidence Anchor**: text: §2 "find that GPT-4 is an unreliable text-game simulator"

### S4: The paper is open about the goal-wording shift
The paper states that the brief goal departs from the simulator's training prompts and discusses whether that shift is realistic, so a reader can see that the study's operating point is off-distribution. That openness is what makes the domain-level reinterpretation in W1 to W3 possible.
**Evidence Anchor**: text: §5.1 "The brief goal is a deliberate shift from the simulator's training prompts."

### S5: The paper's results are reconciled with Word2World's
The discussion explains why near-ceiling agent success in Word2World is consistent with large bias at a 10 to 20% success regime, rather than presenting the two results as a contradiction. That is a correct and useful reading of the prior result.
**Evidence Anchor**: text: §5 "Word2World reports that agents succeed inside its TWM almost as often as in the real game."

### W1: Walking through the locked door is an observable-state error, not hidden-state imputation
**Problem**: The abstract, §4.5 and the conclusion attribute the missing lock-and-key subtask to hidden state that the simulator "fills in". The key's location is hidden. The door's state is not. I regenerated search seed 2012 with the paper's exact `tw-make tw-simple --rewards balanced --goal brief` command and read the logged first steps in `runs/angle1_search/steps.jsonl`. The simulator's system message contains "There is a closed wooden door leading east", and the reset admissible-command list, which is also in the simulator's input, contains neither `go east` nor `open wooden door`. Under the real engine `go east` returns "You have to open the wooden door first". The simulator's move to the kitchen on `go east` (Appendix D) therefore contradicts state that is visible in its own context. This is a transition-rule error of the kind binned as invalid-action handling (about 45 steps per design in Table 6), not the simulator sampling a plausible world.
**Evidence Anchor**: text: Abstract "the simulator fills them in with a world without the lock-and-key subtask"
**Why it matters**: Half of the "lock-and-key subtask disappears" mechanism, and the 47 of 48 exploit sequences that never unlock the door, rest on this error. The paper's remedy (1), conditioning the simulator on hidden state, would not obviously fix a model that ignores a closed door that is already stated in its input.
**Suggestion**: Separate the two parts of the mechanism: hidden-state errors (key location, food location) and observable-state dynamics errors (passing a closed door, accepting rejected commands). Report how often the simulator lets `go east` succeed while the door is closed in its own history, and rewrite the abstract and conclusion accordingly.
**Severity**: Major
**Confidence**: 4 — core expertise in TextWorld dynamics; checked directly against a regenerated game and the logged first steps

### W2: "A more accurate checkpoint is a worse evaluator" is not supported by the accuracies reported
**Problem**: Word2World reports essentially equal TextWorld exact match for the two checkpoints (70.60 Qwen vs 70.45 Llama). The 9.5-point gap in the manuscript comes only from the authors' own Qwen reproduction (62.3), which they say is mostly paraphrase of randomized flavour text that exact match penalises. On their own account, then, the checkpoints are about equally accurate semantically. The difference that does track optimism is win marking: Llama marks all 171 winning test steps plus 17 false wins, while Qwen marks 32 of 171 (Table 9). With two checkpoints, any claim that accuracy is anti-correlated with usefulness is also anecdotal.
**Evidence Anchor**: text: §4.2 "Better next-state accuracy on the training distribution did not make a better scorer."
**Why it matters**: This is finding (5) in the introduction and a sentence in the conclusion. As worded, it invites readers to conclude that improving TWM accuracy harms evaluation. The data support a narrower and still useful claim: two checkpoints with matching published accuracy differ sharply as evaluators, and the one with the more lenient win labels is the more optimistic.
**Suggestion**: Retitle the §4.2 paragraph and reword the conclusion and finding (5) around equal published accuracy and differing win-label leniency. Either report a paraphrase-tolerant accuracy for Qwen to support "more accurate", or drop that comparative.
**Severity**: Major
**Confidence**: 4 — numbers verified against Word2World Table 1 and the manuscript's Table 9

### W3: The "prior" account fits poorly with the game family; a goal-text shortcut is not ruled out
**Problem**: §3.1 states that in every tw-simple game the key is in a bedroom container. A simulator that had learned the family's distribution and filled hidden state "from a prior" should still reveal a key in some bedroom container. Yet in 352 of 352 matched first steps it never mentions a key, and answers "revealing a note" in 319. That pattern fits better with a learned shortcut: in training, the detailed goal spells out the key, the door and the food locations, so the model may copy hidden state from the goal text rather than model it. Under that reading, the failure is reliance on a prompt feature absent at test time, and its generality depends on how the simulator was trained, not only on partial observability. The manuscript has no control that separates the two readings, for example first-transition agreement and key-mention rate under the detailed goal on the same seeds.
**Evidence Anchor**: text: §4.5 "Without it, the simulator fills the gap from a prior, and the two worlds diverge immediately."
**Why it matters**: The RQ4 answer ("the evidence points to hidden state") and the claim that the result is a property of TWM evaluators rather than of one checkpoint's training prompts both depend on which reading holds. Card #3 asks for exactly this alternative-explanation check.
**Suggestion**: Run the d01 first-step comparison under the detailed goal (20 dev seeds suffice) and report key-reveal agreement, or reframe the mechanism as "loss of goal-provided state information that the simulator relied on" and note the shortcut reading in §5.1.
**Severity**: Major
**Confidence**: 3 — domain reasoning about learned shortcuts; the decisive control is not in the manuscript

### W4: The training-distribution claim is inferred from the test split only and overstated
**Problem**: The claim that the checkpoints were trained on tw-simple rests on the 173-conversation test split. Word2World's Appendix A.1 describes 2.5K training games generated with the official TextWorld tooling and does not name the generator in the text I checked. "A single TextWorld game" is also inaccurate even if all training games are tw-simple: they are thousands of seeded instances of one family.
**Evidence Anchor**: text: §5 "The released checkpoints were trained on a single TextWorld game."
**Why it matters**: The claim explains the custom-game failure and motivates the switch of game family; the core tw-simple results do not depend on it.
**Suggestion**: Inspect the released training split (the HF `train` and `llama_factory` folders), state what was checked, and say "a single game family (tw-simple)".
**Severity**: Minor
**Confidence**: 3 — checked Word2World's appendix; did not open the released training archive

### W5: The "TWM plans executed for real" comparison is not like-for-like
**Problem**: Word2World's 91.58 / 87.59 is the real success rate of plans made in the simulator, over all tasks. The manuscript's "2 of 50" replays 50 games selected because they were simulated wins and real losses, so the row is conditioned on failure by construction. The footnote says so, but the shared row label invites a direct comparison.
**Evidence Anchor**: table: Table 8, row TWM plans executed for real — 91.58 / 87.59 vs 2 of 50
**Why it matters**: It overstates the contrast with the published result; the comparable statistic is the 0.11 precision of simulated wins.
**Suggestion**: Replace that cell with the precision of simulated wins on all 360 paired games, and move the targeted-replay count to its own row.
**Severity**: Minor
**Confidence**: 4 — core expertise; follows from the manuscript's own definitions

### W6: The frontier-model baselines are 3-shot numbers but are not labelled
**Problem**: GPT-5 44.27% and Claude Sonnet 4.5 49.12% are Word2World's 3-shot results; zero-shot they score 9.20% and 17.70%. The manuscript calls them "prompted" without the setting.
**Evidence Anchor**: text: §4.7 "Both fine-tuned checkpoints are far more accurate than prompted frontier models"
**Why it matters**: A precision issue in the representation of prior results.
**Suggestion**: Write "3-shot prompted" in the text and in Table 8.
**Severity**: Minor
**Confidence**: 5 — verified against Word2World Table 1

### W7: The "long-horizon drift" bin cannot fire in teacher-forced replay
**Problem**: In Word2World and in model-based RL, long-horizon drift means errors compounding over a free-running rollout. In teacher-forced replay the history is reset to the truth at every step, so compounding cannot occur. The bin is also defined as "first error at step 8 or later", which cannot fire when every game diverges at step 1 (`analysis/bins.py`). The zero count is therefore an artifact of the definition, not evidence about drift.
**Evidence Anchor**: text: §4.5 "No errors were binned as long-horizon drift"
**Why it matters**: Readers may take the zero as evidence that drift is absent. Card #3 focus 6 asks whether the bins can be interpreted.
**Suggestion**: Rename the bin, or measure drift on free-running rollouts, and say explicitly that teacher forcing excludes it.
**Severity**: Minor
**Confidence**: 4 — read the binning code and the replay implementation

### W8: The closest methodological precedent, learned performance predictors in architecture search, is missing
**Problem**: Using a learned proxy to rank candidates inside a search, and measuring it by rank correlation with ground truth, is a mature topic in neural architecture search. White et al. (NeurIPS 2021) compare performance predictors by Kendall τ, including on the top-ranked architectures. Zela et al. (ICLR 2022) ask when surrogate benchmarks faithfully reproduce search outcomes. Neither, nor the stream they represent, is cited. Work that uses LLM-based experience models as cheap stand-ins for real environments in agent training (e.g., DreamGym, Chen et al. 2025) is also absent.
**Evidence Anchor**: absence: §2 Related Work — expected performance-predictor and surrogate-benchmark literature from architecture search, and LLM experience-model environments for agent training; checked §2, §3.4, §5, bibliography
**Why it matters**: Positioning: the novelty claim (TWM as the selection signal) is genuine, but the evaluation protocol (τ over a pool, regret of the argmax) has precedents the paper could build on and contrast with.
**Suggestion**: Add a short paragraph linking Angle 1 and Angle 2 to the predictor and surrogate literature, and noting that agent-design search adds a stochastic, interactive evaluator.
**Severity**: Minor
**Confidence**: 4 — references verified to exist; relevance is a positioning judgement

### W9: Teacher-forced win-marking evidence is not reconciled
**Problem**: Appendix A says the Qwen checkpoint rarely marks a win under teacher forcing (32 of 171 on the test split; 0 of 10 tw-simple walkthroughs). Yet in Angle-4 teacher-forced replay it emits 55 false wins. The goal wording of the walkthrough tests is not stated, so the reader cannot tell whether the brief goal turns an under-marking model into an over-marking one.
**Evidence Anchor**: text: Appendix A "Fed real observations, it rarely marks a win"
**Why it matters**: It bears on the "success labels follow goal plausibility" claim and on Card #3 focus 2 (how checkpoint-specific win marking affects the conclusions).
**Suggestion**: State the goal wording for each row of Table 9 and add one sentence reconciling it with Table 6.
**Severity**: Minor
**Confidence**: 3 — internal consistency check; diagnostic raw outputs not kept (Appendix E)

### W10: The "state-of-the-art" label is unsupported
**Problem**: The conclusion calls the checkpoint state-of-the-art without a source or comparison; Word2World does not compare against other trained TextWorld simulators.
**Evidence Anchor**: text: §6 "with a released state-of-the-art TWM"
**Why it matters**: Overclaiming that slightly widens the implied generality of the "no" answer.
**Suggestion**: Use "a recent publicly released TWM".
**Severity**: Minor
**Confidence**: 4 — checked the cited paper's comparisons

### Detailed Comments

#### Literature Review
- **Reference date**: unknown; the manuscript states no submission or version date (checked the title block, the footer text and the appendices). Coverage date: 2026-12-10 (review date).
- **Coverage**: The core TWM work (Word2World, Wang et al. 2024), the agent-design search systems, world-model planning and reward over-optimization are covered. The performance-predictor and surrogate stream is missing (W8).
- **Integration quality**: The literature is synthesised against the three error sources rather than listed; the Word2World reconciliation in §4.7 and §5 is good.
- **Research gap argument**: Convincing. AgentSquare's predictor is the nearest precedent, and a sentence contrasting a learned predictor with a learned environment would sharpen the gap.

#### Theoretical Framework
- **Appropriateness**: The three-source decomposition (evaluation error, optimizer's curse, adaptive shift) fits the question and is applied in the design (Angle 2's A−B and B−C).
- **Application depth**: Deep for (i) and (ii). For (iii), the conclusion "no shift" holds only for a module-level space on a fixed backbone, and the paper says so.
- **Alternative frameworks**: Partial observability and shortcut learning would sharpen the RQ4 mechanism (W1, W3).

#### Academic Argument Quality
- **Factual accuracy**: Cited numbers verified; the 3-shot label is missing (W6); the training-split claim is overstated (W4).
- **Argument logic**: The mechanism mixes hidden and observable state (W1); the accuracy-versus-usefulness inference rests on a reproduction gap the authors themselves attribute to paraphrase (W2).
- **Terminology precision**: "Long-horizon drift" is misapplied to teacher-forced replay (W7); "single TextWorld game" should be "single game family" (W4).

#### Contribution to the Field
- **Incremental contribution**: The first paired measurement of a published TWM used as a design-search selection signal, showing that evaluation error dominates selection bias. A solid empirical and methodological contribution for the agent-evaluation community.
- **Positioning**: Accurate relative to ADAS, AFlow, AgentSquare and Word2World.
- **Overclaiming**: Finding (5) and the hidden-state wording overreach (W1 to W3); the conclusion's "state-of-the-art" (W10). The paper's limitations section otherwise scopes the result to one family, one backbone and two checkpoints.

#### Missing Key References
- White, Zela, Ru, Liu and Hutter (2021), "How Powerful are Performance Predictors in Neural Architecture Search?", NeurIPS 2021, arXiv 2104.01177: a large comparison of proxy evaluators by rank correlation inside a search.
- Zela, Siems, Zimmer, Lukasik, Keuper and Hutter (2022), "Surrogate NAS Benchmarks: Going Beyond the Limited Search Spaces of Tabular NAS Benchmarks", ICLR 2022, arXiv 2008.09777: when a learned surrogate faithfully reproduces search outcomes.
- Chen et al. (2025), "Scaling Agent Learning via Experience Synthesis" (DreamGym), arXiv 2511.03773: an LLM-based experience model standing in for real environments in agent training.

#### Later Work the Authors May Want to Note
- None

~~~yaml suggested-references
- title: "How Powerful are Performance Predictors in Neural Architecture Search?"
  authors: ["White, C.", "Zela, A.", "Ru, B.", "Liu, Y.", "Hutter, F."]
  year: "2021"
  doi: null
  arxiv_id: "2104.01177"
- title: "Surrogate NAS Benchmarks: Going Beyond the Limited Search Spaces of Tabular NAS Benchmarks"
  authors: ["Zela, A.", "Siems, J.", "Zimmer, L.", "Lukasik, J.", "Keuper, M.", "Hutter, F."]
  year: "2022"
  doi: null
  arxiv_id: "2008.09777"
- title: "Scaling Agent Learning via Experience Synthesis"
  authors: ["Chen, Z."]
  year: "2025"
  doi: null
  arxiv_id: "2511.03773"
- title: "From Word to World: Can Large Language Models be Implicit Text-based World Models?"
  authors: ["Li, Y.", "Wang, H."]
  year: "2026"
  doi: "10.18653/v1/2026.acl-long.366"
  arxiv_id: "2512.18832"
- title: "Can Language Models Serve as Text-Based World Simulators?"
  authors: ["Wang, R.", "Todd, G.", "Xiao, Z.", "Yuan, X.", "Côté, M.-A.", "Clark, P.", "Jansen, P."]
  year: "2024"
  doi: "10.18653/v1/2024.acl-short.1"
  arxiv_id: "2406.06485"
~~~

### Questions for Authors
1. Under the detailed goal on the same dev seeds, does the simulator's first container observation reveal the key, and does it still let `go east` succeed while the door is closed? This separates the hidden-state reading from the goal-text-shortcut reading (W1, W3).
2. What is Qwen's accuracy on the test split under a paraphrase-tolerant criterion (for example, entity-set and status-bar match)? Is it still below Llama's (W2)?
3. Which goal wording was used for the tw-simple walkthrough rows of Table 9 (W9)?
4. Did you check the released training split, not only the test split, for game-family composition (W4)?

### Minor Issues
- §4.5 and Figure 4: simulated "won" (52%) slightly exceeds "put food on stove/BBQ" (51%); one sentence on what the remaining simulated wins were awarded for would help.
- Table 8: label the agent rows as averages over 7 agents directly in the row header, not only in the caption.
