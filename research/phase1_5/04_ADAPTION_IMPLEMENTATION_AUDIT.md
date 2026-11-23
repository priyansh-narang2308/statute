# 04 — Adaption Implementation Audit

**Primary contract:** `github.com/adaptionlabs/adaption-api-docs/spec/openapi.json`
- v0.1.28; repo updated 2026-11-22; retrieved 2026-11-23.

**Secondary sources:**
- docs `llms-full.txt` (re-fetched 2026-11-23)
- `adaption` on PyPI, 0.19.0
- runbooks repo (notebooks)
- Claude plugin v0.2.0
- third-party client `rodriguescarson/adaption-autoscientist-api` (MIT, 2026-08-18; reverse-engineered, **unofficial**)

**No API call was made.**

## 1. API by workflow

| Workflow | Endpoint(s) (spec) | Key parameters / limits | Cost signal | Class |
|---|---|---|---|---|
| Upload | `POST /datasets/upload/initiate` → PUT → `/complete`; `create_from_huggingface` (SDK) | — | Free (INFERRED) | VERIFIED (paths) |
| Forge / preprocessing | `POST /datasets/{id}/launch-preprocessing` | — | UNKNOWN | VERIFIED. Phase 1 path was wrong. |
| Adapt / Expand / translate | `POST /datasets/{id}/run` with recipes; `estimate: true` | Expand costs 1 credit per 100 rows (docs) | Estimate returns `estimated_credits`, `available_credits` | VERIFIED |
| Invent | `POST /datasets/invent` | `dataset_prompt`, `rows` ≥1 up to plan cap, `training_type`, `estimate` | Billed on post-expansion rows; "pricing provisional" | VERIFIED |
| AutoScientist | `POST /autoscientist` | dataset_id; `augmentation_domain_rows` ≤40,000; `augmentation_general_rows` ≤50,000; `max_iterations` 1–5; `target_win_rate` 0.5–1; `voucher`; `data_format` chat\|instruction; hyperparams | **No estimate field** | VERIFIED |
| AutoScientist responses | 202, 400 (too few rows), 402 (insufficient credits), **403 "Fine-tuning is not available on your current plan"**, 404, 422 (not ready), 429 (too many jobs), 503 | — | — | VERIFIED |
| Best config | `GET .../best-launch-config` | — | Free (INFERRED) | VERIFIED (path) |
| Evaluation | `get_evaluation` (SDK): succeeded/failed/skipped; `quality.score_before`, `score_after`, `improvement_percent` | Data-quality eval, **not a model eval** | UNKNOWN | VERIFIED |
| Custom evals | `POST /custom-evals` | `judge_prompt` 20–20,000 chars, validated (`invalid_judge_prompt`) | UNKNOWN | VERIFIED |
| Inference | `/responses` (OpenAI-style) + `/models` | Hosted tools `web_search`, `code_execution` (new since 20 Nov) | Token prices per model; tool prices UNKNOWN | VERIFIED |
| Export | `export-links`, `download(file_format=jsonl)` | — | Free (INFERRED) | VERIFIED |
| Publish dataset | `POST .../publish` (target huggingface\|kaggle) | — | Returns **501** | VERIFIED |
| Leaderboard | `GET /api/v1/leaderboard/overview`, `/api/v1/leaderboard` | — | Read-only | VERIFIED (exists); not called |

## 2. Hyperparameters (authoritative, from the spec)

| Param | Range | Note |
|---|---|---|
| n_epochs | 1–20 | The docs page's "1–5" is guidance |
| learning_rate | 1e-8 – 1e-2 | |
| batch_size | "max" or int ≥1 (model-dependent) | Docs say only "max" works. Use "max". |
| lora_r | 1–64 | |
| lora_alpha | 1× or 2× r | |
| lr_scheduler_type | linear \| cosine | Plugin skill's `constant` is **invalid** |
| scheduler_num_cycles | 0–4 (default 0.5) | |
| dpo_beta | 0.05–0.9 | Alignment |
| rpo_alpha / simpo_gamma | Mutually exclusive | |

## 3. Discrepancies

| # | Topic | Source A | Source B | Resolution |
|---|---|---|---|---|
| D1 | Epoch range | Docs 1–5 | Spec 1–20 | Spec authoritative |
| D2 | Scheduler | Plugin skill: constant | Spec: linear/cosine | Plugin stale |
| D3 | Batch size | Docs: "max" only | Spec: int allowed | Use "max" |
| D4 | Preprocessing path | Phase 1: /preprocessing | Spec: /launch-preprocessing | Spec |
| D5 | Spec availability | docs-site /openapi.json 404 | GitHub repo has it | Repo |
| D6 | Minimum rows | Spec: 400 "too few rows" (no number) | Carson: 1,000-row min | Treat 1,000 as the floor (CORROBORATED-third-party) |
| D7 | Concurrency | Spec: 429 | Carson: 5 concurrent | Plan for ≤5 |
| D8 | Displayed win rate | SDK `best_win_rate` | Carson: on-dataset; held-out `domain_eval` hidden from SDK | **Do not optimize the displayed number alone** |
| D9 | Responses tools | Phase 1: "upcoming" | Docs now: live | Live |

## 4. Runbook code trace (what the official notebooks actually do)
- **invent:**
  1. `datasets.invent(dataset_prompt, rows=100, estimate=True)`
  2. real call with training_type
  3. `wait_for_completion`
  4. `download(jsonl)`
- **autoscientist:**
  1. `create_from_huggingface`
  2. poll `get_status`
  3. `autoscientist.create(dataset_id, augmentation_domain_rows, augmentation_general_rows)`
  4. `wait_for_completion`
  5. stream-download tgz (the adapter)
- **alignment:**
  - adapt with `training_type="preference_pairs"` (estimate first)
  - domain augmentation = 12,000 − rows; general = base·0.4/0.6
  - assert `training_method == "alignment"`
- **evaluate:** `get_evaluation`, which reports a dataset-quality score before/after.
- **Gap (VERIFIED from code):** No runbook evaluates the trained model on an independent test set. The pipeline ends at the platform's `best_win_rate` and download. **This is the open space we fill.**

## 5. Claude plugin (v0.2.0)
- `.mcp.json` points to the hosted MCP `https://api.prod.adaptionlabs.ai/api/v1/mcp?source=claude-plugin`.
- `server/index.js` is a placeholder.
- Skills: dataset (140 lines), invent (171), training (182).
- Invent and dataset say to estimate first. Training says only "Training runs consume credits", with no estimate (none exists).
- **Not installed** (constraint). **Recommendation for Phase 2:**
  - Prefer the Python SDK directly with our own spend-guard wrapper. It requires an explicit `CONFIRM_SPEND` with the estimated credits printed.
  - Use the plugin only if the user wants MCP-driven work, and then enforce the same guard.

## 6. Open implementation unknowns
1. Credit price of AutoScientist per run. There is no API estimate; the app's order summary may show it.
2. Whether this account's plan allows fine-tuning (403 risk).
3. Whether `domain_eval` is visible in the app UI.
4. Whether integer batch sizes work.
5. Billing for custom evals, `web_search` and `code_execution`.
6. Adapter format and base-model merge path for HF/Kaggle upload. The tgz content is known from competitor cards: LoRA adapter, training-metrics.png, win-rates.png.
