# 09 — Experiment & Evaluation Plan

No experiment has been run. **No results exist.**

## 1. Experiment ladder (cheapest and most informative first)

| ID | Experiment | Cost | Needs approval for | Decision it informs |
|---|---|---|---|---|
| E0 | Write the spec, generator, verifier and 200-item dev slice locally | 0 | — (implementation) | Feasibility of programmatic truth |
| **E1** | **Headroom:** Qwen3.5-4B, Gemma-3-4B, Llama-3.2-3B via local Ollama; zero-shot and 3-shot on the 200 dev items | 0 credits; ~3 GB download per model | Model downloads | Choose the base; **go/no-go for C01** |
| E2 | Hosted baselines through the Responses API on the **dev set (1,000)**: deepseek-v4-flash, gemma-4-31b, qwen3.5-397b, glm-5.3-flash. Gives strong-model ceilings; a prompt-only "big model" comparator. | ≈3 credits for 4 models (ESTIMATED: 1.5M input + 0.4M output tokens per model → deepseek 0.12, gemma-4-31b 0.27, glm-5.3-flash 0.43, qwen3.5-397b 2.2). Up to ~8 if reasoning output is long. | Credits | Shows the task is not trivial for large models; token-heavy, Week-1 relevant |
| E3 | Invent spec-adherence probe: `estimate=true` first, then N rows of business scenarios; verifier pass rate | Quote first; cap 60 credits | Credits | Use Invent in the pipeline or not; publishable finding |
| E4 | AutoScientist SFT on the final base, ≈10k rows, augmentation 0 | UNKNOWN (no estimate); cap per approval | Credits | Main result |
| E5 | Ablations: (a) +domain augmentation; (b) +rationale layer; (c) random-unfiltered vs verifier-filtered at equal N | 1–3 extra runs | Credits | Attribution |
| E6 | DPO on failure-weighted pairs (if ≥12k rows) | 1 run | Credits | Preference-tuning pillar |
| E7 | Seed-variance rerun of the final config | 1 run | Credits | Robustness |

## 2. Baselines (identical decoding, temperature 0, same JSON instruction)

1. **Untuned base** (zero-shot).
2. **Prompt-only:** base + full rule sheet in the prompt (Rule 46 subset, rate table, tax-type rule) + 3 worked examples. **This is the critical "is a prompt enough?" baseline.**
3. **Hybrid program baseline:** base extracts fields to JSON, then *our verifier* computes findings. This tests whether the fine-tuned model beats "LLM extraction + rules". If it doesn't, we report that honestly.
4. **Large hosted models,** prompt-only (E2): the ceiling reference.
5. **Fine-tuned on random-unfiltered data** at equal N (ablation).
6. **Fine-tuned model** (ours).

## 3. Metrics (all programmatic, on the local hidden test)
- **Primary (pre-registered):** micro-F1 over (invoice, finding code) pairs.
- **Secondary:**
  - verdict accuracy
  - false-alarm rate on clean invoices
  - supply-type accuracy
  - expected-tax exact match (±₹1)
  - JSON validity rate
  - per-code F1
  - per-tier F1
- **Generalisation slices:** unseen templates, unseen HSN codes, unseen state pairs, hand-built realistic invoices.
- **Explanation quality (secondary, LLM-judge):**
  - judge model from a different family than any generator
  - position-swapped
  - **human agreement check on 50 items**
  - also reported via Adaption custom rubric eval, on dev only

## 4. Statistics
- Paired bootstrap (10,000 resamples) 95% CI on ΔF1.
- McNemar on per-invoice exact verdicts.
- Report all runs, including failures, plus the platform's displayed and held-out metrics.
- n = 660 test invoices gives a CI half-width ≈ ±3–4 pp on proportions near 0.5 (standard binomial).

## 5. Robustness and regression
- **Robustness:**
  - OCR-noise severity sweep
  - field-order shuffles
  - bilingual labels
  - adversarial near-misses
- **Regression (catastrophic forgetting):** a 200-item slice of a public general benchmark run locally before and after (e.g. an MMLU-style subset or IFEval subset; licence to verify), plus the generic JSON-following check.

## 6. Leakage and contamination controls
- The test is generated with **reserved templates, HSN codes and state pairs**, hashed and committed before E4.
- **Never uploaded to Adaption or hosted models.**
- Near-dup scan train↔test (MinHash).
- Generator and verifier are separate code.
- Labels are never produced by an LLM.
- Invent is used only for surface vocabulary, and its rows are verified.

## 7. Error analysis
- Confusion matrix by finding code and tier.
- Visualize over the **dev-set results** (CSV import): error rate × layout × date-regime × tier, with drill-down to rows.
- The hidden test is analysed locally with matplotlib only.

## 8. Go / no-go gates
- **G1 (after E1):** if the best small base already reaches F1 ≥ 0.85 prompt-only, then C01 lacks headroom. Switch to the harder v2 scope or to fallback C02.
- **G2 (after E4):** if the fine-tuned model doesn't beat the prompt-only baseline by a CI-separated margin, don't claim improvement. Iterate on data (failure-weighting), or report the negative result.
