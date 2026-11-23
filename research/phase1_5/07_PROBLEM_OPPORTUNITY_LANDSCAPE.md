# 07 — Problem & Opportunity Landscape

**Purpose:** map candidate problem spaces with their evidence. **No selection is made here** (per instruction). Scoring is in [11](11_OPPORTUNITY_SCORING.md).

## 1. What the evidence says judges and platform reward
1. **Measured, verified improvement over the base.**
   - Sources: C1–C5 rubric; "evaluation metrics" used for the top 3; held-out domain eval exists.
2. **Data quality as a first-class artifact.**
   - Sources: "Why fine-tuning fails"; agentic checklists; Invent paper.
3. **Use of the Adaption stack:** Invent, Adapt/Expand, AutoScientist, Visualize, Evaluate. Source: rubric C3/C4 (Phase 1, VERIFIED wording).
4. **Open, reproducible release:** HF + Kaggle, model card, reproducibility. Source: Rules §3.
5. **Real-world usefulness.** Source: rubric; the PolyChart winner.

## 2. Structural gaps found in Phase 1.5 evidence

| Gap | Evidence | Why it is an opening |
|---|---|---|
| G1. Invent is weakest on **relevance / spec adherence** | Paper Fig 6b: 7.47 vs 8.86 (Claude Opus 5) | A spec-adherence verifier and filter around Invent is a direct, measurable improvement on Adaption's own product |
| G2. Synthetic-data fine-tunes can **lose to strong bases** | Paper: Qwen3.5-9B base 44% > Invent FT 38%; other generators' fine-tunes < base on Gemma and Llama | Choosing a base with measured headroom and proving it is a differentiator |
| G3. **No tool or agentic traces** in Invent | Paper limitations | Agentic and trajectory data is under-served. The Extend feature exists (Phase 1). |
| G4. Displayed win rate ≠ held-out | Carson's README | Reporting both, plus an external test, separates us |
| G5. Alignment almost unused | 1/50 top entries | Preference / alignment runs are uncrowded (runbook exists) |
| G6. Few public releases | 4/50 with links | C5 (open release quality) is cheap to dominate |
| G7. Runbooks never evaluate the model independently | Code trace | An independent evaluation harness is a contribution in itself |
| G8. Multilingual / Indic | Art of Asking; Invent Hindi drift only 0.15%; 24/50 top entrants from India but few Indic datasets (one Hindi entry, rank 37) | Culturally adapted, non-translated data is research-backed and uncrowded |

## 3. Candidate opportunity areas (not ranked here)

| ID | Area | Core idea | Ground-truth source | Key risk |
|---|---|---|---|---|
| O1 | **Programmatically verifiable domain task** | A task whose answers can be computed or checked by code (calculations, rule application, structured extraction with schema) | Code verifier, independent of the generator | Domain may already be saturated or general-domain |
| O2 | **Spec-adherent Invent pipeline** | Invent → requirement checklist → verifier filter → AutoScientist. Report filtered vs unfiltered vs random at equal N. | Requirement checks plus external test | Methodology-heavy. Must still deliver a useful model. |
| O3 | **Indic / code-mixed domain assistant** | Natively authored, culturally adapted prompts in a high-value Indian domain | External human or authoritative references | Evaluation reliability; LLM judges weaker in Indic languages |
| O4 | **Agentic / tool-use trajectories** | Fine-tune on verified tool-call traces (Extend) | Executable tool environment | Platform support for multi-turn tool formats UNKNOWN; harder to evaluate |
| O5 | **Preference / alignment model for a domain-specific failure mode** | DPO/RPO on pairs where the "rejected" answer is a verified failure of the base | Verifier marks base failures | Pair quality; alignment metrics less familiar to judges |
| O6 | **Small on-device specialist** | Qwen3-4B-base (or similar) with proven headroom, released with quantized weights | External test | Small-model ceiling; G2 risk |
| O7 | **Failure-weighted data for an existing strong base** | PolyChart method generalized: score the base per cell, weight data to failures | Per-cell verifier | Looks derivative of PolyChart unless the domain is new |

## 4. Shared requirements regardless of area
These are non-negotiable for a first-place attempt (INFERRED from all evidence):
1. An external held-out test set, built before training and frozen, with a decontamination proof.
2. Base, prompt-only and fine-tuned comparisons, with a paired significance test.
3. Platform displayed + held-out metrics reported side by side.
4. Published data, datasheet, model card, and reproducible config, on HF and Kaggle.
5. A Visualize-based data diagnosis and error analysis, with screenshots.
6. A cost ledger (credits per gain).

## 5. Unknowns that could change the landscape
- The judging "evaluation metrics" (Q2 in file 01).
- Plan permission for fine-tuning (403).
- AutoScientist per-run cost.
- Whether the platform assigns our dataset to a crowded domain (e.g. "General", 143 entries).
