> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/06_API_AND_DOCUMENTATION_CATALOG.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - openapi.json exists in github adaptionlabs/adaption-api-docs/spec (#11).
> - Forge path is /datasets/{id}/launch-preprocessing (#14).
> - Responses tools now live (#25).

---

# 06 — API & Documentation Catalog

Method: the docs site publishes `https://docs.adaptionlabs.ai/llms.txt` (index) and `/llms-full.txt` (full text of every page, ~495 KB). All 46 guide pages and the full API reference were obtained from that dump; critical pages were read in full, the rest by section. No sitemap.xml or openapi.json is published (404). Accessed 2026-11-20. Base URL: `https://api.prod.adaptionlabs.ai/api/v1`. Auth: `Authorization: Bearer <key>` (keys `pt_live_…`), or OAuth 2.1 for MCP.

All code below is **documentation-derived schematic** unless marked otherwise. No mutating calls were executed.

## A. Guide inventory

| Page | URL path | Category | Key content | Relevance |
|---|---|---|---|---|
| Adaptive Data quickstart | /adaptive-data-quickstart/ | Guide | install, key, HF import, estimate→adapt, download formats (parquet = tar.gz) | High |
| Combine datasets | /adaptive-data/combine-datasets/ | Guide | validate/create, idempotency, type reconciliation | Med |
| Configure Adaptive Data | /adaptive-data/configure-adaptive-data/ | Guide | processing order, recipes, preference pairs, translate/localize/expand (1 cr/100 rows), brand controls | **Critical** |
| Create a dataset | /adaptive-data/create-a-dataset/ | Guide | upload, HF, Kaggle, documents/Forge flow + errors 402/409/503, raw mode local only | High |
| Evaluate dataset quality | /adaptive-data/evaluate-dataset-quality/ | Guide | get_evaluation, statuses, evaluation_summary | High |
| Expand your data | /adaptive-data/expand-data/ | Guide | augment domain/general/similar, translate, localize, join ids | High |
| Extend trajectories | /adaptive-data/extend-trajectories/ | Guide | next-user-turn generation, mappings, billing | Med–High |
| Invent a dataset | /adaptive-data/invent-a-dataset/ | Guide | full invent flow | **Critical** |
| Overview | /adaptive-data/overview/ | Concept | 6 stages, inputs | Med |
| Select columns | /adaptive-data/select-columns/ | Guide | prompt/completion/context/universal_prompt/image/chat | High |
| AutoScientist quickstart | /autoscientist-quickstart/ | Guide | raw upload → augmentation math → create → download | **Critical** |
| Data augmentation | /autoscientist/data-augmentation/ | Guide | 20k target, DPO 12k | High |
| Download the model | /autoscientist/download-the-model/ | Guide | streaming tgz, LoRA files, manual HF publish | **Critical** |
| Interpreting results | /autoscientist/interpreting-results/ | Guide | win rate semantics, loss/LR/grad-norm, DPO transitions | **Critical** |
| Overview | /autoscientist/overview/ | Concept | 4-stage loop | High |
| Hyperparameters | /autoscientist/recommended-hyperparameters/ | Reference | full HP table, override guidance | High |
| Run on non-adapted data | /autoscientist/run-on-non-adapted-data/ | Guide | `processing_mode="raw"` | High |
| Running AutoScientist | /autoscientist/running-autoscientist/ | Guide | params table, alignment, statuses, cancel, Tiny | **Critical** |
| Supported models | /autoscientist/supported-models/ | Reference | model table, min rows, context, LoRA rank | **Critical** |
| Multilingual datasets | /guides/multilingual-datasets/ | Guide | "dedicated SDK configuration coming soon" | Med |
| Generate a model response | /inference-stacks/generate-a-model-response/ | Guide | Responses API, streaming, tools, MCP tools, images | Med (eval judge) |
| Key concepts | /inference-stacks/key-concepts/ | Concept | stacks, connectors, file_search, memory | Low–Med |
| Models (inference) | /inference-stacks/models/ | Reference | hosted models + **credit price per 1M tokens** | High (budget) |
| Inference quickstart | /inference-stacks/quickstart/ | Guide | SDK ≥0.16.0 | Med |
| Create API keys / Getting started | /introduction/* | Guide | keys, env var | High |
| OAuth | /oauth/ | Reference | OAuth 2.1 PKCE, scopes read/write, token lifetimes | Med |
| FAQ | /resources/faq/ | Reference | credits never expire, monthly additions | High |
| Support | /resources/support/ | Reference | Discord, support@adaptionlabs.ai | Med |
| Runbooks (8) | /runbooks/* | Tutorials | app walkthroughs, expand (GSM8K), extend trajectories (WildChat), invent + DCScore, documents, train with AutoScientist (Alpaca) | High |
| Claude / Codex / Cursor / Hermes plugins, MCP, OpenCode | /tools/* | Integration | plugin install, MCP tool catalog | High |

Colab notebooks: github.com/adaptionlabs/adaption-runbooks (`adaptive-data/*.ipynb`, `autoscientist/autoscientist.ipynb`, `autoscientist/alignment_training.ipynb`, `inference-stacks/inference_quickstart.ipynb`), updated 2026-11-17.

## B. Endpoint catalog

### Datasets
| Method | Path | Purpose | Notes |
|---|---|---|---|
| POST | /datasets | Create (file upload, HF, Kaggle, Google Sheets, public S3/GCS) | returns `dataset_id`; `processing_mode="raw"` local only |
| GET | /datasets/{id} | Get | includes `evaluation_summary`, `status`, `row_count`, `error_data` |
| GET | /datasets | List | paginated (query params) |
| GET | /datasets/{id}/status | Status | ingestion/adaptation progress, not evaluation |
| GET | /datasets/{id}/download | Download | `file_format` csv/json/jsonl/parquet; 422 if no run started; failed runs return partial rows |
| POST | /datasets/{id}/publish | Publish to HF/Kaggle | **returns 501 — not implemented** |
| POST | /datasets/{id}/run | Adapt (deprecated) | |
| POST | /datasets/{id}/adapt | Adapt or estimate | `estimate` → `estimated_credits_consumed`, minutes |
| POST | /datasets/{id}/augment | domain/general/similar rows | estimate, idempotency |
| POST | /datasets/{id}/translate | translated rows | estimate, idempotency |
| POST | /datasets/{id}/localize | localized rows | estimate, idempotency |
| POST | /datasets/{id}/extend-trajectories | next user turn | estimate, idempotency in job_specification |
| GET | /datasets/{id}/evaluation | quality results | status pending/running/succeeded/failed/skipped |
| POST | /datasets/invent | invent / estimate | see 04 |
| GET | /datasets/invent/domains (SDK `invent_domains`) | taxonomy | |
| DELETE | /datasets/{id} | delete | |
| GET | /datasets/{id}/export-links | saved HF/Kaggle/Sheets export URLs | implies app-side exports exist |
| GET | /datasets/{id}/finetune/best-launch-config | launch-parity snapshot | |
| GET | /datasets/{id}/preprocessing-credits | Forge quote | `is_final`, pages, cost |
| POST | /datasets/{id}/preprocessing | Forge launch | 402/409/503 |
| — | upload: initiate / complete / complete_by_id / initiate_batch / complete_batch | multipart upload flow | SDK `upload_file` wraps |
| POST | /datasets/combine/validate, /datasets/combine | merge | sync; idempotency |
| POST/GET | /datasets/{id}/custom-evals[/{eval_id}] | rubric LLM-judge eval | `judge_prompt`, `scored_rows` sample |

### AutoScientist
| Method | Path | Purpose |
|---|---|---|
| POST | /autoscientist | create run (no estimate; `voucher` optional) |
| POST | /autoscientist/recommend-hyperparams | derive model + HPs, nothing launched |
| GET | /autoscientist/{experiment_id} | retrieve run |
| GET | /autoscientist | list runs |
| POST | /autoscientist/{id}/cancel | cancel (409 during DPO handoff) |
| GET | /autoscientist/{id}/download | stream best checkpoint tgz |
| GET | /autoscientist/models | base models (`id, display_name, model_size, context_length, methods, training_types, train_with_reasoning`) |
| GET | /training_models (deprecated) | |

### Inference
| POST /responses, GET/DELETE /responses/{id}, GET /responses/{id}/input_items, POST /chat/completions, GET /tools, GET /models |

## C. Cross-cutting behavior
- **Async**: imports, adapt, expand, invent, AutoScientist all async; SDK `wait_for_completion` (datasets: backoff 2→30s, 1h default; training: 10→60s, 4h default). Timeouts stop waiting, not jobs.
- **Idempotency**: invent/augment/translate/localize/combine/extend/AutoScientist (AutoScientist key only matches while run non-terminal).
- **Errors**: 400 validation (unsupported language, expand not enabled, plan caps), 402 insufficient credits, 409 conflicts, 422 download before run, 429 too many launches, 501 publish, 503 page count pending.
- **Pagination**: list endpoints take query params (cursor/limit — exact fields in reference; not needed yet).
- **Rate limits**: no numeric limits published (UNKNOWN); 429 documented.
- **Retry**: use idempotency keys; retry failed adapt once (app guidance).

## D. Official example (verbatim structure from docs — Official example)
```python
from adaption import Adaption
client = Adaption()  # reads ADAPTION_API_KEY
est = client.datasets.invent(dataset_prompt="...", rows=1000, estimate=True)
print(est.estimated_credits, est.available_credits)
```

## E. Documentation inconsistencies found
| Item | Doc A | Doc B |
|---|---|---|
| HP ranges | Hyperparameters page: n_epochs 1–5, LR [1e-6,5e-4], scheduler linear/cosine | Plugin skill: n_epochs 1–20, LR 1e-8–1e-2, + `constant` |
| Invent result → next step | API ref: "pass to `finetune_jobs.create` or `autoscientist.create`" | `finetune_jobs` not in public reference (legacy/internal?) |
| AutoScientist blog code | uses `datasets.run` | docs: `run` deprecated → `adapt` |
| Dataset publish | Challenge page: publish to HF/Kaggle | API: 501 |
| FAQ "prompt is required for a real run" | | Select-columns: prompt *or* completion suffices |
| Visualize | Challenge & marketing: core tool | Docs: zero mentions |
