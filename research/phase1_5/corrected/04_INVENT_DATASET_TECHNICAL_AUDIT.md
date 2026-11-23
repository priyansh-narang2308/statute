> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/04_INVENT_DATASET_TECHNICAL_AUDIT.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Primary source is arXiv:2610.01674 (v2 2026-10-18), now read in full (#6).
> - 54% win is Llama-3.3-70B only; Qwen3.5-9B base 44% > Invent FT 38% (#7).
> - Paper DCScore uses Qwen-3-4B embeddings (#8).
> - Invent weakest on relevance 7.47 vs 8.86 (#10).

---

# 04 — Invent a Dataset: Technical Audit (PRIORITY)

Sources: docs `/adaptive-data/invent-a-dataset/`, `/runbooks/invent-a-dataset/`, API `POST /api/v1/datasets/invent` + `GET .../invent/domains`, Claude plugin skill `adaption-invent/SKILL.md` (GitHub adaptionlabs/adaption-claude-plugin), blog posts "Introducing Invent a Dataset" (2026-09-03) and "Measuring Dataset Generation Abilities with Zero Seed Data" (2026-10-01), paper link `alphaxiv.org/abs/2609.invent-a-dataset-zero-seed` (not opened — see 13). Accessed 2026-11-20.

## 1. How it works (documented)
1. Describe the dataset: `dataset_prompt` (≤10,000 chars) and/or `domains` / `subdomains` (qualified `domain.subdomain`).
2. Optional `estimate=True` → `estimated_credits`, `available_credits`; nothing created or charged.
3. `datasets.invent(...)` → returns immediately with `status="running"` and dataset `id`.
4. Poll `datasets.get(id)` (or `wait_for_completion`) until `succeeded`/`failed`.
5. Download as jsonl/json/csv/parquet (parquet = tar.gz of shards).
6. Pass `id` directly to `autoscientist.create`. Plugin skill: "an invented dataset is already a type of adaptive dataset, so it does not need adaptation" (VERIFIED, plugin doc).

**Important mechanism detail (VERIFIED, API reference):** `dataset_prompt` "**drives the semantic search that selects rows**, so a specific prompt yields more relevant data, and it is woven into the generation instructions." ⇒ Invent is a **retrieval + generation** pipeline over Adaption's curated pool, not pure free-form generation (INFERRED from that wording). When taxonomy is omitted, domains/subdomains are *inferred* from the prompt; when supplied they are authoritative and inference is skipped. A request where nothing can be inferred is rejected.

## 2. Parameters

| Parameter | Req. | Semantics |
|---|---|---|
| `rows` | ✅ | Target count; "delivered count can land slightly either side"; subject to plan per-launch cap (value UNKNOWN) |
| `dataset_prompt` | one of | Free text ≤10k chars; also carries format/tone/structure constraints |
| `domains` | one of | e.g., `medical`, `legal`, `code`, `technology`, `corporate_business`, `academic_education`, `personal_finance` (full list via `invent_domains`) |
| `subdomains` | one of | e.g., `medical.symptoms_diagnosis`; must belong to a listed domain or 400 |
| `training_type` | – | `instruction_dataset` (default) or `preference_pairs` |
| `translate` | – | `{languages:[ISO639-1], sample_rate 0.01–1}` |
| `localize` | – | `{pairs:[{country ISO3166-1, language}], sample_rate}`; e.g., `zh-Hant`, `yue` allowed |
| `language_expansion` | – | deprecated |
| `name` | – | ≤255 chars |
| `estimate` | – | price only |
| `idempotency_key` | – | ≤255 chars; replay returns original dataset |
| `prompt` | – | deprecated alias |

Response: `estimate, id, name, training_type, domains, subdomains, rows, status, created_at, estimated_credits, available_credits`.

## 3. The five operations — do not conflate

| Operation | API | Input | Output | Purpose |
|---|---|---|---|---|
| **Invention** | `datasets.invent` | Description/taxonomy, no data | New dataset (instruction or preference) | Zero-data regime |
| **Adaptation** | `datasets.adapt` | Existing dataset + mapping | Same dataset, enhanced columns | Improve/reshape existing rows (rephrase, regenerate completions, Blueprint, reasoning traces, preference pairs) |
| **Expansion** | `augment` / `translate` / `localize` / `adapt(expand=…)` | Existing dataset | New dataset with added rows | Grow size, diversity, languages |
| **Improvement (QC)** | adapt recipes (dedupe, hallucination mitigation, safety review) + internal agentic checklist (research) | Existing rows | Filtered/enhanced rows | Quality |
| **Evaluation** | `get_evaluation`, `custom_evals` | Adapted dataset | Scores before/after | Measure data quality (not model quality) |

Open question: can `datasets.adapt` / `custom_evals` / `get_evaluation` be run on an invented dataset? Invented datasets have no "before" state; whether evaluation runs on them is **UNKNOWN** (needs a zero-cost check: `get_evaluation` on a small invented dataset, or AMA question).

## 4. Sophisticated-requirement support matrix

| Requirement | Support | How / evidence |
|---|---|---|
| Explicit behavioral contract | **Partial (prompt-level)** | Encode in `dataset_prompt` (10k chars). Plugin examples pin output to "A, B, C, or D with no additional text" and to JSON objects with named keys. No schema enforcement. |
| Multiple task categories | Partial | Multiple domains/subdomains in one run; or **multiple runs + `combine`** (gives exact per-category counts) |
| Difficulty tiers | Not native | Separate runs per tier with tier described in prompt, then combine (external control) |
| Controlled distributions | Not native | Per-run counts + combine; verify with Visualize / own stats |
| Rare edge cases | Prompt-level | Dedicated small runs describing edge cases |
| Adversarial cases | Prompt-level | Same; quality UNVERIFIED |
| Conflicting instructions | Prompt-level / Extend Trajectories | `extend_trajectories` purpose-built for context-dependent turns (system-prompt rule conflicts, re-asked declined requests) |
| Boundary conditions | Prompt-level | — |
| Structured output validation | **Not native** | We must validate (JSON schema / regex) post-download and filter |
| Preference comparisons | ✅ native | `training_type="preference_pairs"`; but DPO training needs ≥12,000 effective pairs |
| Safety constraints | Partial | Not on invent; apply via `adapt(brand_controls.safety_categories)` afterwards (cost) |
| Multilingual | ✅ native | translate/localize on invent |
| Reasoning traces | Not on invent | Via `adapt(recipes.reasoning_traces)` afterwards |
| Negative examples / refusals | Prompt-level | Must be explicitly described |
| Reproducibility | Partial | Idempotency key replays same dataset; **no seed parameter** → regeneration is not deterministic (INFERRED) |

## 5. Published evidence on quality (Adaption's own research — treat as vendor claims)
- vs Anthropic, Google, OpenAI, DeepSeek, Zai APIs; 200–20,000 samples; Invent 19–55% more diverse, ~17% higher quality than strongest baselines (Claude Opus 5, GLM-5.3); under constrained requests (length/format/structure/persona) diversity ~58% above next best; models trained on 20k Invent rows won 54% of head-to-head questions (VERIFIED as claims; methodology details in paper — not reviewed, see 13).
- Licensing: "commercial use of Invent API datasets for downstream model training is permitted" (VERIFIED, llms.txt). Pricing "**still provisional**, treat the figure as indicative" (VERIFIED, API ref).

## 6. How to prove the dataset is genuinely excellent (methods)

| Dimension | Objective metric | Manual procedure |
|---|---|---|
| Coverage | Category/intent histogram vs spec; Visualize charts | Spot-check each cell of the taxonomy |
| Diversity | DCScore (runbook uses `all-mpnet-base-v2`, τ=0.1; normalized score/N), distinct-n, embedding cluster entropy | Read 50 random pairs side-by-side |
| Duplicates | Exact + near-dup (MinHash/embedding cosine > 0.9) rate | Inspect top-similarity pairs |
| Correctness | For verifiable tasks: programmatic re-check of every label; else custom-eval rubric + human audit sample (n≈100–200, report error rate with Wilson CI) | Blind audit by us |
| Consistency | Same input-type → same format; schema-validity rate | — |
| Relevance | Rubric score "is this on-spec?" | — |
| Imbalance | Per-class proportions, Gini | — |
| Difficulty calibration | Base-model accuracy per tier (harder tiers should score lower) | — |
| OOD robustness | Eval on a test set built from a *different source* (hand-written / real-world / other generator) | — |
| Contamination | n-gram overlap of train vs test and vs public benchmarks | — |
| Train/test separation | Split before any expansion; group by `translation_join_id` / template id | — |

**Proving the dataset caused the improvement** requires an ablation: same base model + same AutoScientist budget (or fixed recipe via `hyperparams`) trained on (a) a naive/unadapted dataset of equal size vs (b) our curated dataset, both scored on the same independent test set. Without this, C2 claims are assertions.

## 7. Synthetic-data failure modes to anticipate
Diversity collapse at scale (Adaption itself names it); templated prompts; generator-specific style leaking into "ground truth"; confidently wrong completions in specialist domains; format drift from requested schema; English-centric content even when translated; test sets drawn from the same generator inflating scores (in-distribution bias); retrieval from the curated pool overlapping public benchmarks (contamination risk — INFERRED from "semantic search that selects rows").

## 8. Zero/low-cost checks to run before implementation
1. `invent_domains` (free read) — get taxonomy.
2. `invent(..., estimate=True)` for 100 / 1,000 / 5,000 rows, with and without translate — learn the price curve (free).
3. One small pilot (100–200 rows) only after Phase 2 decides the task — inspect schema adherence and correctness.
