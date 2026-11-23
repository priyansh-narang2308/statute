> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/02_ADAPTION_PLATFORM_ARCHITECTURE.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Responses API web_search/code_execution are live, not upcoming (#25).

---

# 02 — Adaption Platform Architecture

Sources: adaptionlabs.ai/llms.txt, docs.adaptionlabs.ai/llms-full.txt (full docs dump, 14k+ lines), product pages, blog. Accessed 2026-11-20.

## Company context
- Adaption (legal entity referenced as **Numi Labs Inc.** in challenge terms; SDK repo `Numi-Labs/adaption-python`, private/404). Co-founders include **Sara Hooker** and **Sudip Roy** (VERIFIED from blog bylines). Research focus: adaptive compute, on-the-fly alignment, efficiency, small models, multilingual (VERIFIED, research page).
- Three product pillars (VERIFIED, llms.txt):
  1. **Adaptive Data** — data platform + Invent a Dataset (features: Forge, Blueprint, Expand).
  2. **Adaptive Intelligence** — AutoScientist (incl. Tiny AutoScientist, multimodal).
  3. **Adaptive Interfaces** — Visualize (launched 2026-10-15).
- Plus an **inference** product: Responses API / Chat Completions / Inference Stacks with hosted open models (VERIFIED, docs).
- Training compute partner: **Together AI** fine-tuning integrated (VERIFIED, blog 2026-04-30).

## Architecture map

```mermaid
flowchart LR
  subgraph Ingest
    U[Local upload<br/>csv/json/jsonl/parquet] --> DS[(Dataset)]
    HF[Hugging Face URL] --> DS
    KG[Kaggle URL<br/>needs creds in settings] --> DS
    GS[Google Sheets / public S3/GCS] --> DS
    DOC[PDF/DOCX/PPTX/XLSX/HTML/TXT/ZIP] -->|Forge: get_preprocessing_credits → launch_preprocessing<br/>per_document / per_page| DS
    INV[Invent a Dataset<br/>datasets.invent] --> DS
  end
  subgraph AdaptiveData[Adaptive Data]
    DS --> MAP[column_mapping<br/>prompt/completion/context/chat/image/universal_prompt]
    MAP --> ADAPT[datasets.adapt<br/>recipes + brand_controls/Blueprint<br/>translate/localize/expand<br/>instruction or preference_pairs]
    ADAPT --> EVAL[Evaluation<br/>score_before/after 0-10, grade, percentile]
    ADAPT --> CEVAL[Custom Evals<br/>judge_prompt rubric]
    DS --> AUG[augment: domain/general/similar rows]
    DS --> TR[translate / localize]
    DS --> EXT[extend_trajectories<br/>API only]
    AUG & TR & EXT & ADAPT --> COMB[combine.validate / create]
  end
  subgraph Interfaces
    VIS[Visualize<br/>app-only, NL questions → charts → rows]
  end
  DS -.-> VIS
  subgraph AdaptiveIntelligence[AutoScientist]
    COMB --> REC[recommend_hyperparams]
    REC --> AS[autoscientist.create<br/>SFT or SFT→DPO, LoRA/full<br/>max_iterations ≤5, target_win_rate]
    AS --> LOOP{{augment → train → eval win-rate → adjust recipe}}
    LOOP --> BEST[best iteration checkpoint]
    BEST --> DL[download .tgz<br/>LoRA adapter + tokenizer]
  end
  DL --> REL[Manual release<br/>HF + Kaggle]
  subgraph Inference
    RESP[Responses / Chat API<br/>hosted open models, stacks, file_search over datasets]
  end
```

## Capability availability matrix

| Capability | App UI | REST/Python SDK | MCP (Claude plugin) | Notes / label |
|---|---|---|---|---|
| Upload / HF / Kaggle import | ✅ | ✅ `datasets.create`, `upload_file` | ✅ `import_dataset` (HF/Kaggle/Sheets) | VERIFIED |
| Forge document extraction | ✅ | ✅ `get_preprocessing_credits`, `launch_preprocessing` | not listed | VERIFIED |
| Adapt (recipes, Blueprint, length, safety, hallucination mitigation) | ✅ | ✅ `datasets.adapt(estimate=)` | ✅ `run_dataset_adaptation` | VERIFIED |
| Preference-pair generation | ✅ | ✅ `training_type="preference_pairs"` | ✅ | VERIFIED |
| Expand: augment (domain/general/similar) | ✅ | ✅ `datasets.augment` | ✅ `augment_dataset` | VERIFIED; Expand may be org-gated ("400 when not enabled for your organization") |
| Translate / Localize (242 langs) | ✅ | ✅ | ✅ | VERIFIED; "dedicated multilingual SDK configuration is coming soon" (docs guide) |
| Extend trajectories | ❌ | ✅ | not listed | VERIFIED "available through the API, not the web app" |
| Invent a Dataset | ✅ | ✅ `datasets.invent`, `invent_domains` | ✅ `generate_dataset` | VERIFIED; pricing "provisional" |
| Dataset quality evaluation | ✅ | ✅ `get_evaluation` | ✅ | VERIFIED |
| Custom-rubric evals | ? | ✅ `custom_evals.create/list/get` | not listed | VERIFIED API; UI UNKNOWN |
| Combine datasets | ✅ (consolidate) | ✅ | ✅ | VERIFIED |
| Visualize | ✅ | ❌ (not in docs) | ❌ | VERIFIED absence from docs; app-only |
| AutoScientist | ✅ (shows exact cost) | ✅ (no estimate) | ✅ (no estimate) | VERIFIED |
| Download checkpoint | ✅ "Weights export" | ✅ streaming `.tgz` | ❌ | VERIFIED |
| Publish dataset to HF/Kaggle | ? export links exist | ❌ `publish` returns **501** | `get_dataset_export_links` | VERIFIED |
| Publish model to HF/Kaggle | ❌ | ❌ | ❌ | VERIFIED: manual |
| Serve the trained model on Adaption | UNKNOWN | ❌ not documented | ❌ | No documented way to call our fine-tune via Responses API → **local/Kaggle/Colab inference needed** |
| Hosted open-model inference | ✅ stacks | ✅ Responses / Chat Completions | — | VERIFIED; billed per 1M tokens in credits |
| AutoScientist leaderboard | public page | — | — | VERIFIED: https://adaptionlabs.ai/auto-scientist-leaderboard |

## Key technical foundations
- Data model: prompt/completion (+context list, image, chat, universal_prompt); outputs columns such as `original_prompt`, `enhanced_prompt`, `original_completion`, `enhanced_completion` (VERIFIED from runbook code).
- Run processing order for `adapt` is fixed: map → limit rows → dedupe → translate/localize → rephrase → generate completions (Blueprint as system instruction, hallucination mitigation via web search) → reasoning traces → safety review (VERIFIED).
- AutoScientist: Together AI–backed training; LoRA r ≤ 64; SFT and SFT→DPO; default 3 iterations; default target win rate 0.7 (small) / 0.8 (large) (VERIFIED).
- Async everywhere: poll `get_status` / `get` / `wait_for_completion` (datasets: 1h default timeout; AutoScientist: 4h). Idempotency keys on most mutating calls. `429` on too many launches (VERIFIED).
- SDK: `pip install adaption`, latest **0.19.0** (2026-11-05), Python ≥3.9; `AsyncAdaption` available. Download shape requires ≥0.9.0; Responses API ≥0.16.0 (VERIFIED, PyPI + docs).

## Platform limitations (VERIFIED unless noted)
- Non-text tabular data (e.g., financial time series) not supported by Adaptive Data.
- Multimodal datasets cannot be augmented; need ≥1,000 rows already.
- Training context shorter than serving context; long rows truncated.
- Only one valid batch size per model ("max"); other integers fail after acceptance.
- No per-iteration metrics through API (only best) — plugin skill doc.
- Large imports can queue for hours; queue time not in estimates.
- AutoScientist `column_mapping` silently drops unknown keys (context/chat/image ignored).
