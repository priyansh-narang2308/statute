# 11 — Red-Team Analysis (shortlist)

## C01 GST invoice auditor

| Attack | Severity | Response / mitigation | Residual risk |
|---|---|---|---|
| "A rule engine solves this; why a model?" | **High** | The input is unstructured. We include the **hybrid baseline** (LLM extraction + our rule engine) and report it honestly. The model's value is end-to-end robustness plus explanations plus on-device privacy. If the hybrid wins, we reframe: the fine-tuned model is a better *extractor* in that pipeline, and we report that. | Medium |
| "All-synthetic data won't transfer to real invoices" | **High** | Reserved templates; OCR noise; ~60 hand-built realistic invoices in the test set; report the slice separately | Medium |
| "Small model already good" | High | **E1 gate G1** before any spend | Low once measured |
| Label errors from wrong rate tables | High | Rates come from official notifications only; curated subset with citations; double-entry check | Medium (secondary sources so far) |
| Legal liability / "tax advice" | Medium | Positioned as a pre-check assistant with a `NEEDS_REVIEW` path; disclaimer; no real taxpayer data | Low |
| GSTIN checksum is a pure algorithm; models can't learn it reliably | Medium | Report it separately; exclude it from the headline metric; or let the model flag "check digit not verified" | Low |
| Judges unfamiliar with GST | Medium | The demo shows concrete money errors (₹ amounts); a one-paragraph explainer | Low |
| Platform augmentation injects unverified rows | Medium | Augmentation 0 as the main run; augmentation as an ablation | Low |
| Platform auto-assigns the domain "General" (143 entries) → weak normalised score | Low–medium | It is only one of the judging signals; our own evaluation is primary | Medium |
| Rates change again before Dec | Low | Date-aware design handles it; freeze the rule version and note it in the card | Low |
| Copycat / overlap with GST Q&A sets | Low | Our dataset is audit-structured with verified labels; differentiation is clear | Low |

## C02 Claim-vs-table checker

| Attack | Severity | Response |
|---|---|---|
| Prior art (TabFact, SciTab) → low novelty | High | Domain focus (Indian public statistics) + numeric traces; still derivative |
| Looks like PolyChart (previous winner) | Medium | Different modality (tables + text); risk of the "imitation" perception |
| Big models already strong | Medium | Needs E1-style headroom check |

## C03 Scheme eligibility reasoner

| Attack | Severity | Response |
|---|---|---|
| Rule encoding errors = label errors | **High** | Double encoding + official PDF citations; limit to ~25 schemes |
| Evaluating Hindi explanations | High | Primary metric is the set of scheme IDs (programmatic); explanations secondary |
| Scheme rules change; state variation | Medium | Version-stamp; central schemes only |
| Data-protection optics (citizen profiles) | Low | Fully synthetic profiles |
| Time: 3+ days just to encode rules | High | Fits poorly in the window alongside evaluation work |

## Verdict of the red team
- **C01 survives,** conditional on two gates:
  - G1 (headroom)
  - honest reporting against the hybrid baseline
- Its biggest weakness, synthetic-to-real transfer, is measurable rather than hidden.
- **C02** is the safe fallback.
- **C03** is too label-risky for the time available, unless scoped to ≤10 schemes.
