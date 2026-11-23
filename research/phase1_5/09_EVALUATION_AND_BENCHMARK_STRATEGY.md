# 09 — Evaluation & Benchmark Strategy

**Goal:** produce improvement evidence that survives skeptical review, with explicit defences against each of these:
- contamination
- leakage
- judge overfitting
- selective reporting
- unfair baselines

## 1. Evaluation layers

| Layer | What | Who controls | Purpose |
|---|---|---|---|
| L0 | Platform displayed win rate (on-dataset) | Adaption | Report it, but never optimize it alone (Carson finding) |
| L1 | Platform held-out domain eval (`domain_eval`) | Adaption | Report it if visible. Fires on about 1/3 of jobs, sd 3–5 (Carson). |
| L2 | **Our external frozen test set**: exact-match or programmatic scoring | Us | Primary metric |
| L3 | LLM-judge pairwise on L2 prompts (open-ended aspects) | Us | Secondary. Uses a judge model from a different family from the generator. |
| L4 | Public benchmark slice relevant to the domain (if one exists) | Third party | Shows no general regression (catastrophic forgetting check) |

## 2. Threats and defences

| Threat | Defence | Verification artifact |
|---|---|---|
| **Contamination** (test items in training data, or in base pretraining) | Test built from material dated after base cutoffs where possible; n-gram (13-gram) and embedding near-dup scan train↔test; a contamination probe (completion of test prefixes by the base) | Decontam report: thresholds, counts removed |
| **Leakage** (generator saw the test; same templates) | The test set is never passed to Invent, Adapt or any prompt. Different authoring path. Test frozen and hashed before data generation. | Git commit timestamps and SHA-256 of the test file |
| **Judge overfitting** (tuning to the judge's taste) | Primary metric is programmatic. Judge model ≠ generator family. Position-swapped pairwise. A judge-agreement check on a human-labelled subset (≥50 items). Rubric frozen before seeing outputs. | Agreement κ; rubric hash |
| **Selective reporting** (best-of-N, cherry-picking) | Pre-registration document (hypotheses, primary metric, analysis) committed before training. Report **all** runs, including failures. Note that one launch = several jobs (best-of-N). | Pre-reg file; full run ledger |
| **Unfair baselines** | Same decoding settings and prompt template for every model. Include (a) untuned base, (b) base + best prompt / few-shot, (c) base + retrieval if relevant, (d) a fine-tune on random/unfiltered data of equal N. | Baseline table with identical configs |
| **Noise** | Paired design (same items); bootstrap 95% CI; McNemar or sign test for paired binary outcomes; ≥3 seeds where affordable | Stats appendix |
| **Domain misassignment** | Report which domain the platform assigned. Do not rely on cross-domain normalized scores. | Screenshot or job metadata |

## 3. Power (planning numbers, INFERRED from standard binomial maths)
- For a paired accuracy difference with n = 300 items, the 95% CI half-width on a single accuracy ≈ ±5.5 pp at p = 0.5.
- Paired designs narrow the difference CI depending on discordance.
- **Target n ≥ 300 for the primary test.** Use n ≥ 500 if the expected effect is under 8 pp.

## 4. Inference cost for evaluation
Responses API prices for the cheapest model:
- 0.045 credits / 1M input tokens
- 0.14 credits / 1M output tokens

Phase 1 recorded these as VERIFIED from docs.

**Example:** 3 models × 500 items × 1.5K tokens in plus 300 tokens out ≈ 2.25M in + 0.45M out ≈ **0.16 credits** with the cheapest model.
- Stronger judge models cost more: per-model prices in docs, not re-verified today.
- **Evaluation is cheap relative to training.**

Local evaluation of the fine-tuned adapter needs:
- the adapter plus base weights
- a GPU for 70B-class bases (unavailable locally, INFERRED)
- or hosting

**UNKNOWN:** whether Adaption serves our fine-tuned model via `/responses`. Phase 2 must resolve this, because it determines how we run L2/L3 on the tuned model.

## 5. Reporting template (required sections)
1. Pre-registration link.
2. Test-set provenance and hash.
3. Decontamination results.
4. Baseline table.
5. Primary metric with CI and test.
6. Secondary metrics.
7. Platform L0/L1 numbers.
8. All runs ledger.
9. Negative results.
10. Cost per point.
11. Limitations.
