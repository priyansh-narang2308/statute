# 03 — Adaptive Data Deep Dive (Forge, Blueprint, Expand, Adapt, Evaluate)

Sources: docs pages under `/adaptive-data/*`, `/runbooks/*`, API reference `/api/resources/datasets/*`; blog posts forge (2026-04-23), blueprint (2026-03-17), expand-your-world (2026-04-14), agentic checklists (2026-10-08). Accessed 2026-11-20.

## Marketing vs documentation
| Claim | Source | Status |
|---|---|---|
| "82% average quality gains" | adaptive-data page | Adaption's own metric; llms.txt adds "an average, not a guarantee". Not independently verifiable. |
| Blueprint "automatically learns penalties when output violates one of your rules" | product page | **Not reflected in API.** API Blueprint = freeform system instruction (`brand_controls.blueprint`) + structured `length`, `safety_categories`, `hallucination_mitigation`. Penalty learning UNKNOWN. |
| Expand "from as few as 10 examples to up to 2,420 examples across 242 languages" | llms.txt | Marketing framing; API has translate/localize sample_rate and augment counts up to 100,000 per block. |

## Component-by-component

### Forge (document → rows)
- **Purpose**: turn PDFs (incl. scans/OCR), DOCX, PPTX, XLSX (merged cells), HTML, TXT, ZIP, email exports into rows.
- **Flow (API)**: `upload_file(...)` → status `awaiting_input` (no row_count) → `get_preprocessing_credits` (poll until `is_final`; returns `total_pages`, `extraction_cost`, `available_credits`, `insufficient_credits`) → `launch_preprocessing(preprocessing_mode="per_document"|"per_page", pages_to_process|documents_to_process)` → returns `credits_escrowed` → wait → `awaiting_input` with `row_count`.
- **Errors**: 409 second launch / launch before upload done; 503 page count not ready; 402 insufficient credits (reserves nothing).
- **Mapping patterns**: per-page content as *completion* (platform generates prompts) or per-document content as *context* + *universal prompt* (e.g., "Extract … Return valid JSON with keys …").
- **Credits**: per-page pricing, quoted exactly before launch (amount UNKNOWN until quoted).
- Label: VERIFIED.

### Blueprint (specification layer)
- API surface: `brand_controls = {length: minimal|concise|detailed|extensive, safety_categories: [...], hallucination_mitigation: bool, blueprint: "<freeform system prompt>"}`.
- App safety categories: Sexual, Self-harm, Hate, Harassment, Violence (VERIFIED, app walkthrough).
- `blueprint` is injected as a system instruction at completion-generation time; `length` only acts when `prompt_rephrase` is on; safety review runs *after* generation; hallucination mitigation = web search grounding, text only.
- App can ingest uploaded brand guidelines/policies as Blueprint (VERIFIED app walkthrough).
- Implication: Blueprint can encode a **behavioral contract** for completions — but compliance must be *measured by us* (custom evals or our own checker).

### Expand
Three mechanisms (all return a **new dataset**, source unchanged):
| Operation | Source of rows | Billing (documented) |
|---|---|---|
| `augment(domain_rows=)` | Curated pool, topics matching your data | "billed on rows retrieved" — rate UNKNOWN |
| `augment(general_rows=)` | Curated pool, other topics (anti-forgetting; ~40% recipe) | same |
| `augment(similar_rows=)` | **Generated** in your style/format | "same rate as pool rows", only delivered rows charged; plan cap per request |
| `translate(languages, sample_rate)` | MT of sampled rows | billed on output rows |
| `localize(pairs[{country,language}], sample_rate)` | locale-adapted rewrite | billed on output rows |
| `adapt(..., expand={similar_rows, domain_rows, general_rows})` | inside adapt run | **1 credit per 100 rows**, rounded up, per block (VERIFIED — the only explicit unit price in docs) |
- Output columns for translations: `target_language`, `target_language_code`, `translation_join_id` → enables **leak-free splits** (keep a row and all its translations on the same side).
- Augmented rows are **not tagged** in downloads; identify by prompt set difference (runbook).

### Adapt (core transformation)
- Inputs: `column_mapping` (≥ prompt or completion; the other can be generated), `recipe_specification.recipes {deduplication, prompt_rephrase, reasoning_traces}`, `brand_controls`, `training_type`, `translate/localize/expand`, `job_specification {max_rows, idempotency_key}`, `estimate`.
- Fixed processing order (see 02). Exact-duplicate removal only (no documented near-dup removal).
- Output: instruction rows or preference pairs (chosen/rejected).
- App also mentions "Metadata Injection" (disable for prompt fidelity) — not in API docs (UNKNOWN semantics).
- `datasets.run` is deprecated alias of `adapt`.

### Extend Trajectories (underexplored, API-only)
- Generates a *next user turn* per conversation that can only be answered using earlier context (targets MultiChallenge/τ-bench failure modes). No completion generated for it. Skips rows without a final assistant reply. Billed like adapt; supports estimate + idempotency.

### Combine
- `combine.validate` → issues with level/code/message; `combine.create` synchronous; instruction+preference → instruction; `translation_join_id` preserved.

### Evaluation
| Tool | Output | What it really measures |
|---|---|---|
| `get_evaluation` | `score_before/after` (0–10), `grade_before/after` (A–E), `percentile_after`, `improvement_percent`, `raw_results` | Platform's internal quality judgment of source vs adapted data. Methodology UNKNOWN. Useful as a signal, **not** as model-improvement proof. |
| `custom_evals.create(judge_prompt, name)` | `score_before/after`, `improvement_percent`, `scored_rows` (a sample) | LLM-judge with **our rubric**, over original vs adapted pairs. Strong evidence tool for C2 if rubric is well-designed. Cost UNKNOWN. |
| App Data Evaluation | grade, 0–10 score, domain percentile, detected domain/language/tone | same as above |
| Agentic checklist (research) | 164 requirements, domain-tagged; filter rows missing any applicable requirement | Described as running "as part of Adaptive Data"; whether it's user-controllable is UNKNOWN. |

## How raw documents become training data (traced)
1. Upload documents → page count → quote → extraction (Forge).
2. Rows = pages or documents.
3. Map: content → completion (generate prompts) or content → context + universal prompt.
4. Adapt: rephrase/dedupe, Blueprint system instruction, length/safety/grounding, optional reasoning traces, optional language expansion.
5. Evaluate quality; optional custom rubric eval.
6. Expand/augment; combine.
7. Feed to AutoScientist.

## Quality-control gaps we must cover ourselves
Near-duplicate detection, label correctness for verifiable fields, train/test isolation, contamination with public benchmarks, distribution balance per category, difficulty calibration — none documented as user-controllable features.
