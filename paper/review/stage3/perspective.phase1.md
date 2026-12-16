## Contract Paraphrase

D1 (methodology_rigor, mandatory, owned by the methodology seat): the study design, data handling, statistical reporting and reproducibility support must reach the bar a careful referee in this field expects. From a cross-disciplinary vantage this matters because readers from simulation-based optimization will ask whether the comparison of cheap and expensive evaluations is set up so that its error estimates can be replicated and transferred; I do not score this dimension.

D2 (domain_accuracy, mandatory, owned by the domain seat): claims must match current evidence in the home field, prior work must be described faithfully, and technical terms and reported results must be free of factual errors. Adjacent-field readers depend on this accuracy to map the work onto their own vocabulary without importing mistakes; I do not score this dimension.

D3 (argumentative_coherence, mandatory, owned by the devil's advocate and shared with methodology): the central thesis must hold together, the evidence must carry the claims, no fallacy may undercut the main argument, and no premise a core claim rests on may go unsupported, including premises about which parties gain, which parties pay, and which parties are excluded. As the panel's stakeholder-coverage seat I will flag such premises for the owning seats, but I do not score this dimension.

D4 (cross_disciplinary_relevance, high priority, owned by my seat): the framing, definitions and implications should be readable by people in neighbouring fields, and any claim that reaches across disciplinary lines should be backed by evidence or by a correct link to that other field. For my seat this means checking whether a reader from ranking-and-selection, surrogate-assisted optimization or simulator-to-reality transfer could recognise the problem, reuse the findings, and see who would adopt, pay for, or be left out of the proposed practice. This is the only dimension I score.

D5 (writing_and_structure, normal priority, owned by the editor-in-chief): organisation, clarity of exposition, the quality of figures and tables, and conformance to venue conventions. Clear definitions and well-labelled figures also lower the entry cost for adjacent-field readers, but I do not score this dimension.

D6 (venue_fit_and_contribution, mandatory, owned by the editor-in-chief): the work must suit the configured venue and offer an original, significant contribution for that readership. Whether the contribution also travels beyond the venue's core audience is something I may comment on, but I do not score this dimension.

## Scoring Plan

### D4: cross_disciplinary_relevance
dimension_id: D4
what_to_look_for: Whether the cheap-evaluator selection problem is explicitly connected to adjacent literatures (ranking and selection, optimizer's curse and winner's-curse corrections, surrogate-assisted and multi-fidelity optimization, sim-to-real transfer and reality-gap studies) with correct terminology; whether core terms such as evaluator error, selection bias, distribution shift and regret are defined so a non-NLP reader can follow them; whether implications are stated as transferable guidance (for example how much real confirmation budget to reserve and when a surrogate ranking can be trusted); and whether the stakeholders who would adopt, pay for, or be excluded from the recommended practice are named with support.
what_triggers_block: The work presents a cross-field claim (for example that its findings generalise to surrogate-guided design or selection beyond its own setting, or that a known statistical phenomenon from another field explains its results) with no supporting evidence and no correct connection to that field, or defines its central concepts in a way that contradicts their established meaning in the adjacent field, so that an adjacent-field reader would be misled about what was shown.
what_triggers_warn: The core concepts are usable but adjacent-field links are thin or missing, key terms are left undefined or field-internal, transferable implications for confirmation-budget allocation or surrogate trust are left implicit, or the parties who benefit, bear the evaluation and compute cost, or are left out are not identified even though the recommendations depend on them.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
