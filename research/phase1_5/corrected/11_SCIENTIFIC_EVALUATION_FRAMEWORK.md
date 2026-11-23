> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/11_SCIENTIFIC_EVALUATION_FRAMEWORK.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Held-out test: platform has internal held-out domain eval; our external test still required (#20).

---

# 11 — Scientific Evaluation Framework

**Purpose:** give whatever project is chosen in Phase 2 evidence of improvement that a judge cannot dismiss. Evaluation design is entirely our responsibility. No held-out test set from Adaption is stated for this challenge (VERIFIED absence on the event page).

## 1. Evidence ladder (weakest → strongest)

| Level | Evidence | Credibility to judges |
|---|---|---|
| 0 | Anecdotal example outputs | Low |
| 1 | AutoScientist `best_win_rate` (self-referential, judge-based) | Low–Med |
| 2 | Platform dataset score before/after | Low (measures data, not model) |
| 3 | Our own LLM-judge win rate on a held-out set | Medium |
| 4 | **Exact-match / programmatic metric on a frozen held-out test set, base vs tuned, with CI** | High |
| 5 | Level 4 + **ablation** (naive vs curated data, same budget) + **out-of-distribution / real-world set** + **regression probe** | Very high |

Target for a winning entry: **Level 5**.

## 2. Protocol

```mermaid
flowchart TD
  S[Define task + metric] --> T[Build test set FIRST<br/>hand-written / real-world / different generator]
  T --> H[Hash + freeze test set; commit to git]
  H --> B[Baseline: base model, fixed prompt and decoding]
  B --> R[Reference: strong hosted model via Responses API]
  H --> D[Build training data; dedupe vs test]
  D --> A[AutoScientist run]
  A --> E[Evaluate tuned LoRA on frozen test]
  E --> X[Ablation run: naive data, same N and recipe]
  E --> O[OOD/real-world set]
  E --> G[General regression probe]
  X & O & G --> REP[Report with CIs + error analysis]
```

## 3. Components

| Component | Specification |
|---|---|
| Baselines | (a) untuned base model, same chat template; (b) base model with a strong system prompt (prompt-engineering baseline, so we show fine-tuning beats prompting); (c) a large hosted model for context (cost per 1M tokens known) |
| Splits | Test set built before training and never uploaded to Adaption as training data. Group-aware splitting by template, source document, and `translation_join_id`. |
| Leakage checks | Exact match, 13-gram overlap, embedding cosine above 0.9 between train and test; report the counts |
| Metrics | Task-appropriate: exact match / F1 / schema-validity rate / calibration (ECE, Brier) / refusal precision-recall; plus LLM-judge only as a secondary signal with order-swap and ties |
| Statistics | Paired bootstrap 95% CI (10k resamples) on the metric delta; McNemar's exact test for paired binary outcomes; report n, effect size, p |
| Sample size guide | To detect +10 points in accuracy around 50–70% with power 0.8 (paired), about 200–400 items are enough (INFERRED standard power calculation). Aim for at least 300 test items. |
| Decoding | temperature 0 (greedy), fixed max tokens, same prompt template for base and tuned. Record the seed. |
| Ablation | Naive dataset (e.g., Invent with a short generic prompt, or unfiltered) vs curated dataset at **equal row count**, with the recipe held fixed via explicit `hyperparams` copied from `best_hyperparams` |
| OOD | Distinct source: real-world examples or hand-written by us. Report separately. |
| Regression probe | About 100–200 items from a public general benchmark (e.g., MMLU subset or IFEval subset) to detect forgetting |
| Error analysis | Taxonomy of failure types; before/after confusion matrix; 10 annotated examples |
| Human audit | Blind audit of about 100 training rows; error rate with Wilson 95% CI |
| Cost reporting | Credits per operation, tokens, latency, and quality per credit vs the large reference model |

## 4. Local evaluation feasibility (INFERRED, high confidence)

| Model size | Free GPU fit | Tooling |
|---|---|---|
| ≤4B (Qwen3.5-0.8B/4B, Llama-3.2-3B, gemma-3-4b) | Kaggle T4×2 / P100 in fp16 | transformers + peft, or vLLM with LoRA |
| 7–9B (Mistral-7B, Qwen3.5-9B) | Kaggle T4 in 4-bit, or one 24GB GPU | bitsandbytes 4-bit + peft |
| ≥20B | Needs a paid A100/H100 | Not free |

Kaggle gives about 30 GPU-hours per week (INFERRED from prior knowledge, not checked this session; re-check in Phase 2). The eval notebook can double as the required Kaggle artifact.

## 5. Report template (for model card and README)

```
## Results
| Model | Test metric (n=…) | 95% CI | OOD metric | Regression probe |
| Base | … | … | … | … |
| Base + prompt | … | … | … | … |
| Tuned (naive data) | … | … | … | … |
| Tuned (our data) | … | … | … | … |
| Large reference | … | … | … | … |
Δ (ours − base) = … (paired bootstrap CI …; McNemar p = …)
Leakage: exact 0, 13-gram …, near-dup …
Cost: dataset … credits, training … credits, total …
```

## 6. Threats to validity (to state openly)
- Synthetic-to-synthetic bias when the test set comes from the same generator.
- LLM-judge bias, including self-preference and length bias.
- Single-run variance: there is no budget for many seeds, so say so.
- Rows retrieved by Invent's search may overlap public benchmarks.
- Base model license and template differences.
