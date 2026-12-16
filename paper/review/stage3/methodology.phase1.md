## Contract Paraphrase

D1 (methodology_rigor), mandatory, owned by methodology: I read this as asking whether the evidence-generating machinery would survive a statistician's audit. That covers how units of analysis are defined and paired, how many independent units there are, whether resampling or test procedures respect the dependence structure, whether uncertainty is reported for every headline quantity, and whether another group could regenerate the numbers from what is released.

D2 (domain_accuracy), mandatory, owned by domain: this asks whether statements about the field and earlier work are correct and current. From a methods seat I only note that a mischaracterised baseline or prior result can distort what counts as a meaningful effect size; I will not score this dimension.

D3 (argumentative_coherence), mandatory, owned by the devil's advocate with methodology also eligible: I take this as requiring that each conclusion is licensed by the inferential evidence actually shown, that the logic does not hide an unsupported premise, and that the reach of each claim matches the strength and scope of the estimates behind it, including premises about which settings or users the findings generalise to.

D4 (cross_disciplinary_relevance), high priority, owned by perspective: this concerns whether definitions and implications are legible to readers from neighbouring fields and whether any cross-field claim is backed. Methodologically, clear operational definitions of metrics help here, but I will not score it.

D5 (writing_and_structure), normal priority, owned by the editor: this covers organisation, exposition, and the quality of figures and tables. Where a figure omits error bars or a table omits sample sizes I will raise it under D1 rather than here, and I will not score this dimension.

D6 (venue_fit_and_contribution), mandatory, owned by the editor: this asks whether the work suits its intended outlet and adds something original and significant. I have no venue authority in this call and make no fit claim; I will not score it.

## Scoring Plan

### D1: methodology_rigor
dimension_id: D1
what_to_look_for: explicit unit of analysis and count of independent units per comparison; paired design with shared instances across conditions; resampling that draws whole independent units rather than correlated sub-observations; confidence intervals or equivalent on rank correlations, success rates, selection gaps and differences; tie handling for rank statistics; correction or honest framing for best-of-N or argmax selection; any multiple-comparison control; pre-specified versus post hoc choices; frozen seeds, configs, decoding settings and released logs sufficient to recompute every reported figure
what_triggers_block: a headline conclusion rests on a point estimate with no interval or test, or the resampling unit is clearly wrong so the stated uncertainty is too narrow, or the selection step is evaluated on the same data used to pick the winner with no held-out or debiasing check
what_triggers_warn: uncertainty is present but under-explained, sample sizes are small enough that intervals are wide and this is not acknowledged, tie handling or bootstrap details are missing, a design change mid-study is disclosed but its effect on comparability is not analysed, or reproduction artifacts are partial
what_triggers_fatal: reported numbers cannot follow from the described procedure, a comparison mixes unpaired or non-comparable conditions while being presented as paired, or information leakage between the scoring signal and the evaluated outcome invalidates the core measurement

### D3: argumentative_coherence
dimension_id: D3
what_to_look_for: each stated finding mapped to a specific estimate with its uncertainty; language about reliability, failure or success that is calibrated to interval width and number of units; non-significant or wide-interval results described as inconclusive rather than as evidence of absence; generalisation limited to the populations, models and task families actually sampled; mechanisms offered as explanation backed by a targeted analysis rather than asserted
what_triggers_block: a central claim is stated as established when the supporting interval comfortably includes the null or the opposite sign, or a causal or mechanistic explanation for a core result is asserted with no analysis that isolates it
what_triggers_warn: wording overreaches the evidence in secondary claims, absence of an effect is read off an underpowered comparison, or limitations that bear on the main conclusion are stated but not carried into the conclusion's scope
what_triggers_fatal: the main thesis contradicts the paper's own reported estimates, or the conclusion depends on a premise that the presented evidence directly refutes

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
