> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/05_AUTOSCIENTIST_DEEP_DIVE.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Hyperparameter ranges authoritative from OpenAPI: n_epochs 1–20, LR 1e-8–1e-2, scheduler linear|cosine (#12).
> - batch_size: spec allows integers; docs say 'max' only -> CONFLICTING, use 'max' (#13).
> - 403 plan gate on AutoScientist (#15); augmentation caps 40k/50k (#16); 5-concurrent cap, 1,000-row min (third-party) (#17).
> - Displayed win rate is on-dataset; held-out domain_eval differs (#19).
> - Small-model default plan needs headroom test (#27).

---

# 05 — AutoScientist Deep Dive

Sources: docs `/autoscientist/*`, `/autoscientist-quickstart/`, `/runbooks/autoscientist-app-walkthrough/`, `/runbooks/train-with-autoscientist/`; API `POST /api/v1/autoscientist`, `GET /api/v1/autoscientist/{id}`, `.../download`, `.../models`, `POST .../recommend-hyperparams`, `GET /datasets/{id}/finetune/best-launch-config`; plugin skill `adaption-training`; blogs autoscientist (2026-05-13), autoscientist-api (2026-07-28), tiny-autoscientist (2026-06-10), multimodal-autoscientist (2026-07-16), together-ai; leaderboard page. Accessed 2026-11-20.

## 1. Lifecycle (documented)

```mermaid
sequenceDiagram
  participant U as Us
  participant API as Adaption API
  participant LOOP as AutoScientist loop
  U->>API: recommend_hyperparams(dataset_id, model?, aug rows?)  [free read, nothing launched]
  API-->>U: resolved model + derived hyperparams
  U->>API: autoscientist.create(dataset_id, model?, training_method, max_iterations≤5, target_win_rate, hyperparams?, augmentation_*_rows, column_mapping?, idempotency_key, voucher?)
  API-->>U: run {id, status: pending, resolved model, max_iterations, target_win_rate}
  loop up to max_iterations (default 3)
    LOOP->>LOOP: data optimization (augmentation rows, once before training)
    LOOP->>LOOP: train (SFT, or SFT→DPO) with LoRA/full + recipe
    LOOP->>LOOP: evaluate: head-to-head win rate vs base on evals derived from the dataset
    LOOP->>LOOP: adjust hyperparameters
  end
  U->>API: get(id) → status, iterations_completed, best_win_rate, best_hyperparams, download_available, error
  U->>API: download(id) → .tgz of BEST iteration (adapter_config.json, adapter_model.safetensors, tokenizer.json, trainer_state.json…)
```

| # | Question | Documented answer | Label |
|---|---|---|---|
| 1 | How a run begins | `autoscientist.create` on a dataset that "has finished processing" (adapted, invented, or raw) | VERIFIED |
| 2 | Outcome specification | **Only** `target_win_rate` (0.5–1] + `max_iterations` (1–5) + `training_method`. There is no free-text objective or custom metric in the API. "Set the outcome" in marketing ≈ the dataset itself + target win rate. | VERIFIED (API); marketing implication INFERRED |
| 3 | Data selection | Uses the given dataset; optional `augmentation_domain_rows` / `augmentation_general_rows` appended before training; `column_mapping` chooses columns (original vs enhanced) | VERIFIED |
| 4 | Initial data evaluation | App: offers "Domain dataset expansion" if <20,000 rows and "Diversity dataset expansion" if "not diverse enough" | VERIFIED (app) |
| 5 | Recipe selection | Derived from resolved model + effective dataset size; inspect via `recommend_hyperparams` | VERIFIED |
| 6 | Optimizable hyperparams | `training_type` (lora/full), `n_epochs`, `learning_rate`, `batch_size` ("max"), `lr_scheduler_type`, `min_lr_ratio`, `scheduler_num_cycles`, `warmup_ratio`, `max_grad_norm`, `weight_decay`, `lora_r` (≤64), `lora_alpha` (=r or 2r), `lora_dropout`, `lora_trainable_modules`, `train_on_inputs`, `dpo_beta`, `dpo_normalize_logratios_by_length`, `rpo_alpha`, `simpo_gamma` | VERIFIED |
| 7 | What the optimizer controls | Hyperparameters between iterations ("Hyperparameter adjustment analyzes the evaluation and revises the recipe"). "Co-optimizes data" in practice = augmentation added before training (no documented per-iteration data reshaping). | VERIFIED + INFERRED |
| 8 | Iterations | Default 3 ("currently 3"), max 5 | VERIFIED |
| 9 | Failed experiments | Run `status=failed` with `error`; per-iteration failure handling UNKNOWN | UNKNOWN |
| 10 | Candidate comparison | Each iteration scored by win rate vs base model | VERIFIED |
| 11 | Best selection | Best `best_win_rate` across iterations; download = best iteration "not necessarily the last" | VERIFIED |
| 12 | Stopping | `target_win_rate` reached **or** `max_iterations` exhausted; or cancel | VERIFIED |
| 13 | Metrics returned | API: `best_win_rate`, `iterations_completed`, `best_hyperparams`; app adds Training Winrates chart, loss (train/val), LR, grad-norm charts. **No per-iteration metrics via API.** | VERIFIED |
| 14 | Persistence | Run object; `best-launch-config` snapshot for re-launch parity (`finetune_job_id`, `original_model_name`, `trained_model_name`, `training_method` sft/dpo, `training_type`, `data_format`, `hyperparams`) | VERIFIED |
| 15 | Validation of success | Docs: compare `best_win_rate` with target; read loss curves together; "judge the result against your own baseline" (AutoScientist API blog) | VERIFIED |

## 2. Status semantics — these are NOT equivalent

| State | Meaning | How to detect |
|---|---|---|
| Run created | Accepted, `pending` | create response |
| Run completed | Terminal: `succeeded` / `failed` / `cancelled` | `completed_at` non-null |
| Run succeeded | Loop ended normally — **either** target hit **or** iterations exhausted | `status=="succeeded"` |
| Target achieved | `best_win_rate >= target_win_rate` | compare fields |
| Best model selected | `best_hyperparams` set, `download_available==true` | get |
| Model actually improved | **Not knowable from the run object.** Win rate is measured "on evaluations derived from your dataset" (in-distribution, judge-based). Must be established on an independent held-out set. | our eval |

Alignment runs: one public ID, SFT stage then DPO; during handoff status stays `running`, best fields may be null, `download_available=false`, cancel may 409. Requesting `alignment` on non-preference data silently resolves to `instruction` — always read back `training_method`.

## 3. Hard constraints (VERIFIED)
- Min effective rows: SFT **1,000**; DPO **12,000**; Gemma ≥26B, Qwen ≥35B, NVIDIA models **10,000**. Recommended quality target **20,000** (not required). Multimodal: no augmentation, >1,000 rows.
- Batch size must be "max" (model-specific); other integers fail *after* acceptance.
- Reasoning-trace training only on models with `train_with_reasoning: true`.
- Training context per model (e.g., Qwen3.5-0.8B 131k; Llama-3.2-3B 131k SFT; Mistral-7B 32k). Over-length rows truncated.
- **No estimate mode for `create`** (MCP docs explicit). The **app's order summary shows the exact cost** of domain expansion, diversity expansion, and training before confirming (VERIFIED app walkthrough) → zero-spend way to learn cost.
- Docs vs plugin skill hyperparameter ranges differ (n_epochs 1–5 vs 1–20; LR [1e-6,5e-4] vs 1e-8–1e-2; scheduler adds `constant` in skill) — CONFLICTING; trust live 400 errors.

## 4. Supported base models (docs table; runtime `list_models` authoritative)
Small / Tiny-eligible (<10B): `Qwen/Qwen3.5-0.8B` (LoRA), `meta-llama/Llama-3.2-3B-Instruct` (LoRA/full), `google/gemma-3-4b-it` (LoRA/full), `Qwen/Qwen3.5-4B` (LoRA, reasoning=true, listed under multimodal), `mistralai/Mistral-7B-Instruct-v0.2` (LoRA), `Qwen/Qwen3.5-9B` (LoRA), `google/gemma-3-4b-it-VLM`.
Large: gpt-oss-20B/120B, Llama-3.3-70B, Llama-4-Scout, Mixtral-8x7B, Gemma-4-31B (+VLM), Gemma-3-27B-VLM, Nemotron-3 Nano Omni 30B / Super 120B, Qwen3.5-122B-A10B, Qwen3.6-35B-A3B.

**Practical implication (INFERRED, high confidence):** we cannot serve our fine-tune through Adaption (undocumented). Independent evaluation requires running base + LoRA ourselves. Models ≤~9B are evaluable on free Kaggle/Colab GPUs (T4/P100 16GB, 4-bit or fp16 for ≤4B); 20B+ need paid GPUs. Model choice is therefore coupled to evaluation feasibility.

## 5. Vendor-reported results (claims, not verified)
- vs human-configured training by in-house researchers: +35% relative; win rates 48%→64%; 8 verticals; 5k–100k samples; Together AI models; evaluated on "in-house domain-specialized evaluations".
- MLCR (Wisedocs) correctness 58.1%→75.2% (stack auto-configuration, not only fine-tuning).
- Harvey LAB: harness 67.10%→85.92%, post-training →88.03% on 140 held-out tasks (illustrates Adaption values held-out evaluation and decomposition of gains).
- Leaderboard (public): metrics **Domain Win Rate, Task Win Rate, Normalised Score, Percentile**; ~479 runs across ~39+ domains; top runs use large models (Mixtral-8x7B, Nemotron Super 120B, Llama-3.3-70B) with 10k–60k rows, normalised score ≈ +1.7 to +2.4. Definitions of these metrics are not published (UNKNOWN).

## 6. Scientifically meaningful experiment design around AutoScientist

| Element | Design |
|---|---|
| Baseline | Untuned base model (same chat template, same decoding, temperature 0 / fixed seed) on the frozen test set. Also a strong reference (e.g., larger hosted model via Responses API) to contextualize. |
| Initial dataset eval | Platform quality score + custom rubric + our stats before training. |
| Optimization | Default AutoScientist (recipe chosen by system). Record `best_hyperparams`, `best-launch-config`. |
| Held-out testing | Test set built **before** training, isolated by source/template/`translation_join_id`, never uploaded as training data. Ideally partly human-written or real-world. |
| Ablations | (a) data: naive vs curated at equal N; (b) augmentation on/off; (c) model size small vs medium. Budget-limited — prioritize (a). Option: pin `hyperparams` from `best_hyperparams` to hold recipe constant across data ablations. |
| Error analysis | Categorize failures by taxonomy cell; before/after confusion. |
| Regression testing | Small general-capability probe set (e.g., 100 items from a public benchmark) to detect catastrophic forgetting — Adaption explicitly worries about it. |
| Reproducibility | Run IDs, dataset IDs, SDK version, config JSON, eval code, seeds, test-set hash. |
| Statistics | Bootstrap 95% CI on accuracy deltas; McNemar test for paired correctness; for win-rates report ties and judge-order swap. |
| Leakage control | Dedup train vs test (exact + near-dup), check augmentation pool rows vs test. |

Evidence that AutoScientist *genuinely improved* the model = significant positive delta on the independent test set **plus** no meaningful regression on the general probe, ideally replicated across 2 seeds/runs (budget permitting).

## 7. Key limitations & failure scenarios
- Self-referential success metric; opaque judge; only 3 default iterations; no per-iteration API metrics.
- Cost unknown via API; augmentation toward 20k can dominate cost.
- Queue/runtime of hours (4h default wait timeout) → schedule runs well before Dec 17.
- Small models: "Flat or negative win rate: use at least a 7–8B model" (app troubleshooting) — tension with Tiny/evaluability.
- DPO 12k-pair minimum likely infeasible within ~1,250 credits (cost UNKNOWN; INFERRED risk).
- Artifact is a LoRA adapter; "open weights" release must explain base-model loading or provide merged weights (license permitting).
