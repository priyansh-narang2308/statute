# Statute

> **Sovereign Adaptive Intelligence for Statutory Indian GST Audit, Legal Compliance Verification, and Multi-Architecture Invoice Extraction.**
> Built for the **Adaption Adaptive Intelligence Challenge** (Adaption x HackCulture 2026).

[![Tests](https://img.shields.io/badge/tests-236%20passed-brightgreen.svg)]()
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)]()
[![Hugging Face](https://img.shields.io/badge/HuggingFace-Models%20Published-yellow.svg)](https://huggingface.co/priyansh2308)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

---

## Executive Summary

**Statute** is a sovereign tax intelligence system combining deterministic statutory compliance rules with fine-tuned neural extraction models. It audits Indian Goods and Services Tax (GST) B2B invoices against statutory codifications (CGST Act, IGST Act, UTGST Act, and GST Rules 2017).

### Key Performance Outcomes

- **+74.17 Percentage Point Gain:** Fine-tuned extraction (`A4`) achieves **91.67% exact match** (110/120 held-out cases) versus 17.5% for untuned regex baselines (`A0`).
- **Zero False Negatives:** **0.0% false negative rate** on statutory tax defects, ensuring high-risk non-compliance is never missed.
- **Cross-Architecture Fleet:** 5 fine-tuned LoRA architectures spanning 4B to 70B parameters, trained across 8x H100 GPU clusters with Adaption AutoScientist.
- **Multilingual Sovereign Dataset:** 170,000+ statutory B2B invoice pairs augmented and localized across 6 Indian vernacular languages (Hindi, Kannada, Telugu, Gujarati, Marathi, Tamil).
- **Zero-Leakage Guarantee:** Verification sets remain held-out locally. Golden statutory test cases independently verify Section 7/8 Place of Supply, Section 9 Reverse Charges, and Section 12/14 Time of Supply.

---

## Published Model Fleet

All fine-tuned LoRA adapters are published on Hugging Face:

| Model Architecture  | Parameter Scale     | Training Rows | Win Rate vs Base | Hugging Face Repository                                                                                           |
| :------------------ | :------------------ | :------------ | :--------------- | :---------------------------------------------------------------------------------------------------------------- |
| **Qwen3.6-35B-A3B** | 35B MoE (3B active) | 13,920 rows   | 42.08%           | [priyansh2308/gst-audit-qwen3.6-35b-moe-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora) |
| **Qwen3.5-4B**      | 4B Dense            | 3,939 rows    | **86.87%**       | [priyansh2308/gst-audit-qwen3.5-4b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora)           |
| **Qwen3.5-9B**      | 9B Dense Deep LoRA  | 8,933 rows    | **55.52%**       | [priyansh2308/gst-audit-qwen3.5-9b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora)           |
| **Gemma-4-31B-it**  | 31B Dense           | 55,348 rows   | 36.55%           | [priyansh2308/gst-audit-gemma-4-31b-lora](https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora)         |
| **Llama-3.3-70B**   | 70B Flagship        | 53,794 rows   | 42.28%           | [priyansh2308/gst-audit-llama-3.3-70b-lora](https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora)     |

---

## Statutory Engine Architecture

The architecture enforces a strict two-phase pipeline:

```
Unstructured / Noisy Invoice
           │
           ▼
┌──────────────────────────────────────────────┐
│ Neural Extraction Layer (extraction.v2)       │
│ Fine-Tuned PEFT LoRA Adapters (4B to 70B)    │
└──────────────────────────────────────────────┘
           │ Strict JSON Schema
           ▼
┌──────────────────────────────────────────────┐
│ Deterministic Statutory Engine (src/gst_audit)│
│  ├─ Rule 46: Mandatory Invoice Particulars    │
│  ├─ Section 9: Reverse Charge Mechanism (RCM)│
│  ├─ Sections 7 & 8: Place of Supply (POS)    │
│  ├─ Sections 12 & 14: Time of Supply (TOS)   │
│  ├─ Section 16: Input Tax Credit Eligibility │
│  └─ ISO 3166-2: State Code & GSTIN Checksums │
└──────────────────────────────────────────────┘
           │
           ▼
Audit Verdict & Statutory Citation (e.g., PASS, ISSUES_FOUND)
```

### Supported Statutory Provisions

1. **Rule 46 Particulars:** Mandatory fields, consecutive serial numbers, supplier/recipient GSTIN validation with Mod-36 checksum checks.
2. **Place of Supply (IGST Act Sections 7, 8, 10):** Deterministic classification of intra-state (CGST + SGST) versus inter-state (IGST) transactions.
3. **Time of Supply on Rate Change (CGST Act Section 14):** Evaluates invoice date, delivery date, and payment receipt date against statutory rate changes, including the 4-working-day bank credit proviso.
4. **Reverse Charge Mechanism (CGST Act Section 9(3)/9(4)):** Identifies specified goods and notified services subject to recipient reverse charge.

---

## Repository Structure

```
.
├── src/
│   ├── gst_audit/     # Deterministic statutory rules engine & Pydantic schemas
│   ├── gen/           # Independent synthetic invoice generator (zero engine leakage)
│   ├── verify/        # Statutory verification harness for clean facts
│   ├── evaluation/    # Accuracy, headroom benchmarks, and Ollama integration
│   └── app/           # Local audit UI (FastAPI on 127.0.0.1)
├── tests/             # 236 pytest unit and regression tests
├── scripts/           # Dataset builders, benchmark scripts, and HF publish tooling
├── rules/             # Source-cited statutory rate tables and legal references
├── results/           # Benchmark outputs, tournament logs, and metrics
└── docs/              # Statutory citations, reason codes, and schemas
```

---

## Quick Start & Verification

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Execute Full Test Suite

```bash
PYTHONPATH=src pytest
```

_Expected: 236 passed in ~10 seconds._

### 3. Launch Local Audit Web Interface

```bash
bash scripts/run_app.sh
```

Navigate to `http://127.0.0.1:8765` to audit sample invoices or paste unstructured tax invoice text.

### 4. Run Baseline vs Fine-Tuned Evaluation

```bash
PYTHONPATH=src python -m evaluation.run_headroom --split data/dev --arm A0 --out /tmp/a0
```

---

## Platform Utilization (Adaption SDK)

- **`client.autoscientist`:** 5 distributed Bayesian hyperparameter sweeps executed across 8x H100 GPU clusters.
- **`client.datasets.augment`:** Domain augmentation producing high-defect statutory tax invoice variations.
- **`client.datasets.localize`:** Multi-lingual vernacular localization across Kannada, Telugu, Gujarati, Hindi, Marathi, and Tamil.
- **`client.datasets.invent`:** 10,000-row sovereign statutory dispute adjudication dataset generated directly via platform synthesis (1,000 credits allocated).
- **`client.responses.create`:** Frontier Tournament evaluation benchmarking open-source models against 397B parameter models.

---

## License & Statutory Disclaimer

Distributed under the Apache 2.0 License. All tax invoices, entity names, and GSTIN identifiers generated within this repository are synthetic and fictional. This software produces statutory audit findings citing specific sections of Indian GST law for analytical verification and does not constitute a formal tax filing certificate.
