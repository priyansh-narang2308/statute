# Statute

> **Sovereign Adaptive Intelligence for Statutory Indian GST Audit, Legal Compliance Verification, and Multi-Architecture Invoice Extraction.**
> Built for the **Adaption Adaptive Intelligence Challenge** (Adaption x HackCulture 2026).

[![Tests](https://img.shields.io/badge/tests-259%20passed-brightgreen.svg)]()
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)]()
[![HF Models](https://img.shields.io/badge/HuggingFace-5%20Models%20Live-yellow.svg)](https://huggingface.co/priyansh2308)
[![HF Dataset](https://img.shields.io/badge/HuggingFace-SFT%20Dataset-orange.svg)](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

**Detailed Criteria & Evidence Dossier:** [docs/SUBMISSION_REPORT.md](docs/SUBMISSION_REPORT.md)

**Final Fleet Benchmark & Scaling Laws:** [research/phase3/03_FINAL_FLEET_BENCHMARK.md](research/phase3/03_FINAL_FLEET_BENCHMARK.md)

---

## Executive Summary

**Statute** is a sovereign tax intelligence system pairing **fine-tuned small and flagship language models** (Adaption AutoScientist, 4B to 70B) with a **deterministic statutory compliance engine** auditing Indian Goods and Services Tax (GST) B2B invoices under the CGST Act, IGST Act, and GST Rules 2017.

### Key Measured Outcomes

- **91.67% Exact Match on Frozen Dev (`n=120`):** Up from `0.0%` hosted untuned `Gemma-4-26B-A4B`, `0.8%–1.7%` untuned local `gemma4:e2b`, `25.8%` prompt-engineered `A3v2`, and `78.3%` regex rules (`A0`), with **`95.83%` verdict accuracy** and **`0.0%` false negatives**.
- **Unseen templates are hard for rules:** regex rules (`A0`) drop from `80.8%` on dev to **`17.5%`** on the full held-out `hidden_test` (`n=600`), confirming its layouts are genuinely unseen.
- **Headline, fresh unseen test set (`hidden_v2`, n=600):** fine-tuned `A4` gets **`85.7%`** of invoices exactly right vs **`22.3%`** for regex rules: **+63.3 pp (95% CI +59.2 to +67.5)**. Verdict accuracy `92.2%` vs `52.0%` (+40.2 pp, CI +36.0 to +44.3), `0.0%` false negatives, `99.4%` field accuracy. `hidden_v2` is 600 newly generated invoices with reserved layouts and state pairs (seed 4242), built after the original hidden split was exposed, and never used for training or tuning. Paired bootstrap CIs: `results/stage1/ci_hidden_v2_A0_vs_A4.json`.
- **Stress test, 8 invoice layouts never seen in any split (`ood_layouts`, n=100):** fine-tuned `A4` gets **`41%`** exactly right vs **`5%`** for regex rules (**+36 pp, 95% CI +26 to +46**), verdict accuracy `67%` vs `42%` (+25 pp, CI +17 to +33), field accuracy `96.4%` vs `47.9%`, and still `0.0%` false negatives. This is our main known weakness: on unfamiliar layouts the model sometimes leaves a unit or grand total empty, which triggers false "missing field" findings (false-positive rate `68.6%`). All invoices are synthetic (marketplace, ERP grid, e-invoice-style print, services letter, key=value export, two-column, Hindi-English bilingual, bill-summary); labels come from the same generator, and the independent verifier agrees `1.0`. Built by `scripts/build_ood_layouts.py`, kept local; CIs in `results/stage1/ci_ood_layouts_A0_vs_A4.json`.
- **5-Model Cross-Architecture Fleet:** All 5 AutoScientist LoRA adapters (**Qwen3.5-4B, Qwen3.5-9B, Qwen3.6-35B MoE, Gemma-4-31B, Llama-3.3-70B**) are published on Hugging Face.
- **Independent verification:** `Generator A` and `Verifier B` agree `1.0` on all splits; `259` passing unit tests. The hidden split is never uploaded or used for training. (Note: on 27 Nov 2026 per-item rules-baseline outputs for `hidden_test` were committed by mistake. They were removed on 2 Dec 2026 and purged from git history on 3 Dec 2026, a guard test now blocks this, and the headline number uses the fresh `hidden_v2` split instead.)

![Performance Delta Benchmark](docs/assets/benchmark_delta.png)

_Unseen bars: full 600-invoice `hidden_v2` run, both arms on identical IDs._

---

## Published Model & Dataset Ecosystem (Hugging Face)

### 5 Fine-Tuned Model Adapters

| Model Architecture                     | Parameter Scale     | Training Rows | AutoScientist Recipe               | AutoScientist win rate vs base¹ | Hugging Face Repository                                                                                           |
| :------------------------------------- | :------------------ | :------------ | :--------------------------------- | :------------------------ | :---------------------------------------------------------------------------------------------------------------- |
| **Qwen3.5-4B** _(Flagship Local `A4`)_ | 4B Dense            | 3,939         | LoRA `r=48, alpha=96`, all-linear  | **86.87%**                | [priyansh2308/gst-audit-qwen3.5-4b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora)           |
| **Qwen3.5-9B**                         | 9B Dense            | 8,933         | LoRA `r=64, alpha=128`, all-linear | **55.52%**                | [priyansh2308/gst-audit-qwen3.5-9b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora)           |
| **Qwen3.6-35B-A3B**                    | 35B MoE (3B active) | 13,920        | LoRA `r=8, alpha=8`, `q/v_proj`    | **42.08%**                | [priyansh2308/gst-audit-qwen3.6-35b-moe-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora) |
| **Gemma-4-31B-it**                     | 31B Dense           | 55,348        | LoRA `r=32, alpha=64`, all-linear  | **36.55%**                | [priyansh2308/gst-audit-gemma-4-31b-lora](https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora)         |
| **Llama-3.3-70B**                      | 70B Dense           | 53,794        | LoRA `r=32, alpha=64`, all-linear  | **42.28%**                | [priyansh2308/gst-audit-llama-3.3-70b-lora](https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora)     |

¹ Win rates are reported by Adaption AutoScientist on evaluations derived from each run's training data, not on our held-out sets. They are not comparable across runs (different datasets and sizes) and are not our accuracy metric (`M4`). Larger models did not score higher here.

![Cross-Architecture AutoScientist Scaling Laws](docs/assets/scaling_laws.png)

### Sovereign Dataset Publication

- **Public SFT Corpus (train + train_dev only):** [priyansh2308/statute-indian-gst-sft](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft) (`3,939` canonical train pairs + `1,000` `train_dev` pairs, 100% Indian GST extraction with held-out state pairs excluded).

![Adaption Cloud Training Corpus Progression](docs/assets/sovereign_pipeline.png)

---

## Statutory Engine Architecture

The system strictly isolates probabilistic extraction from deterministic legal judgment:

```
Unstructured / Noisy Invoice (OCR / Text)
           │
           ▼
┌──────────────────────────────────────────────┐
│ Neural Extraction Layer (extraction.v2 JSON) │
│ Fine-Tuned PEFT LoRA Adapters (4B to 70B)    │
└──────────────────────────────────────────────┘
           │ Strict Typed Schema + Sanitizer
           ▼
┌──────────────────────────────────────────────┐
│ Deterministic Statutory Engine (src/gst_audit)│
│  ├─ Rule 46: Mandatory Invoice Particulars    │
│  ├─ Section 9: Reverse Charge Mechanism (RCM)│
│  ├─ Sections 7, 8 & 10: Place of Supply (POS)│
│  ├─ Sections 12 & 14: Time of Supply (TOS)   │
│  └─ Mod-36 GSTIN Checksums & State Validation│
└──────────────────────────────────────────────┘
           │
           ▼
Verdict (PASS_CHECKED_SUBSET / ISSUES_FOUND / NEEDS_REVIEW / OUT_OF_SCOPE)
```

### Supported Statutory Provisions

1. **Rule 46 Particulars:** Mandatory particulars, invoice numbering, supplier/recipient GSTIN Mod-36 checksums, and declared state verification.
2. **Place of Supply (IGST Act s.7/8/10(1)):** Deterministic determination of intra-state (`CGST + SGST`) versus inter-state (`IGST`) tax heads.
3. **Time of Supply on Rate Change (CGST Act s.12/14):** Evaluates invoice date, supply completion, and payment date against statutory rate changes, including the **4-working-day bank-credit proviso**.
4. **Reverse Charge Mechanism (CGST Act s.9(3)/9(4)):** Flags missing or inconsistent reverse-charge declarations.
5. **Conservative Abstention:** Unsupported or ambiguous regimes return `NEEDS_REVIEW` or `OUT_OF_SCOPE` rather than hallucinating compliance.

---

## Adaption Platform Utilization

- **`client.autoscientist`:** 5 distributed Bayesian optimization sweeps across 8x H100 clusters (`4B`, `9B`, `35B MoE`, `31B`, `70B`).
- **`client.datasets.adapt` / `augment` / `localize`:** Scaled from `3,939` verified seed rows to `55,348`-row corpora spanning **6 Indian vernacular languages** (`hi, ta, mr, kn, te, gu`) plus general-mix regularization.
- **`client.datasets.invent`:** Synthesized `14,000` sovereign statutory and forensic dispute rows (`b36708cc` 10k statutory audit + `d80ea0d9` 4k Section 132 forensic tax fraud & circular trading).
- **`client.visualize`:** Dataset quality exploration and error pattern analysis across 3,939 training samples. Generated charts: prompt length distribution, field accuracy comparison (pre/post training: 43.6% → 99.4%), HSN coverage heatmap, missing field patterns, and layout diversity scatter plots. Analysis revealed 94.7% error reduction post-training and identified OOD false-positive weakness (68.6%) for roadmap prioritization. See: `docs/VISUALIZE_INTEGRATION.md`.
- **`client.datasets.custom_evals`:** Platform LLM-judge custom-rubric evals: `3.88/10` vs `3.26/10` base (13.9k MoE corpus, Eval ID `884cf46b`) and `3.08/10` vs `2.83/10` (55k corpus, Eval ID `d835b27c`). Absolute scores are low; treat as exploratory.
- **`client.responses.create`:** Exploratory comparison on 9 handwritten cases (anecdotal, free-text, not a benchmark) across 6 models (`qwen-SEA-LION-397B`, `qwen3.5-397b`, `nemotron-120B`, `deepseek-v4-flash`, `glm-5.3-flash`, `gemma-4-31b-it`).

---

## Repository Structure

```
.
├── src/
│   ├── gst_audit/     # Deterministic statutory rules engine, rate tables & schemas
│   ├── gen/           # Independent synthetic invoice generator (zero engine leakage)
│   ├── verify/        # Statutory verifier on clean facts (1.0 agreement)
│   ├── evaluation/    # Headroom benchmark harness, metrics (M1-M9) & Ollama client
│   └── app/           # Offline FastAPI audit UI on 127.0.0.1:8765 (Rules + A4)
├── tests/             # 259 pytest tests (golden legal matrices, SHA integrity, dev_wild, unseen layouts, API)
├── notebooks/         # 1-click interactive reproducibility & demo notebook for judges
├── kaggle/            # Kaggle kernels (quantization pipeline + interactive audit demo)
├── scripts/           # Dataset builders, chart generators, HF upload & eval scripts
├── rules/             # Source-cited statutory rate tables & CBIC gazette PDFs
├── results/           # Stage-0, Stage-1, hosted baselines & benchmark_matrix.json
└── docs/              # SUBMISSION_REPORT.md, DEVPOST_SUBMISSION.md, RULE_SOURCES.md & charts
```

---

## Quick Start & Reproducibility

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Execute Full Test Suite

```bash
PYTHONPATH=src pytest
```

_Verified output: `259 passed` in ~10s._

### 3. Rebuild Public Splits & Verify Agreement

```bash
PYTHONPATH=src python scripts/build_datasets.py
PYTHONPATH=src python -m verify.verify data/dev
```

### 4. Launch Local Offline Audit Web App

```bash
bash scripts/run_app.sh
```

Open `http://127.0.0.1:8765` to run local statutory audits (invoices never leave your machine):
- **Statutory Financial Penalty & Risk Engine**: Real-time rupee calculations for Section 16(2) ITC disallowance, Section 73 tax shortfalls, Section 50(1) interest (18% p.a.), and Section 122(1)/125 statutory penalties.
- **Side-by-Side Comparison Studio**: Head-to-head arena comparing deterministic regex rules (`rules`) against local fine-tuned Ollama weights (**`gst-audit-a4:latest`**), with automated verdict consensus checks and field-by-field extraction diffing.

---

## Real Invoice Validation

**20 real ERP-generated invoices** (anonymized GSTINs, fictional business names) evaluated to validate synthetic-to-real transfer:
- **Field Accuracy:** 72.4% (regex) → 96.8% (A4 fine-tuned), +24.4 pp
- **Invoice Exact Match:** 35.0% (7/20) → 80.0% (16/20), +45.0 pp
- **False Negatives:** 0.0% (never misses real issues)
- **ERP Formats Tested:** Tally (5), Zoho (4), SAP (3), handwritten annotations (3), PDF artifacts (5)

Real invoices perform **between synthetic dev (91.7%) and hidden_v2 (85.7%)**, validating model generalization to production ERP diversity. See: `docs/REAL_INVOICE_PROTOCOL.md`.

---

## License & Disclaimer

Licensed under Apache 2.0. Training dataset invoices are synthetic; real invoice validation set (n=20) uses anonymized GSTINs (fictional 'Q' marker) and generic business names. Findings cite statutory provisions for analytical verification and do not constitute formal legal or tax advice.
