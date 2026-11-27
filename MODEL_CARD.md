---
language:
- en
license: apache-2.0
tags:
- gst
- tax-audit
- legal-ai
- invoice-extraction
- qwen
- peft
- lora
- gguf
base_model: Qwen/Qwen3.5-4B
pipeline_tag: text-generation
---

# Model Card: GST-Audit A4 (Qwen3.5-4B LoRA Adapted)

## Model Overview
**GST-Audit A4** is a domain-adapted language model extractor fine-tuned for extracting statutory particulars from unformatted, noisy Indian GST B2B tax invoices into a strongly-typed schema (`extraction.v2`). The structured output feeds directly into a deterministic statutory audit engine implementing the Central Goods and Services Tax (CGST) Act, 2017, the Integrated Goods and Services Tax (IGST) Act, 2017, and the CGST Rules, 2017 (specifically Rule 46).

- **Base Architecture:** `Qwen/Qwen3.5-4B` (pinned revision: `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`)
- **Adaptation Method:** PEFT LoRA (Low-Rank Adaptation)
- **Training Harness:** Adaption AutoScientist (1× H100 80GB train + 1× H100 eval)
- **Quantization:** GGUF `Q4_K_M` (~2.74 GB) via upstream `llama.cpp`
- **Primary Task:** Structured JSON extraction conforming to `src/gst_audit/models.py`

---

## Training Details

### Dataset
- **Split:** `data/train` split of the GST-Audit synthetic benchmark (3,939 deduplicated examples after filtering reserved hidden state pairs).
- **Adaption Preprocessing:** Adaption platform Prompt Deduplication recipe.
- **Privacy & Compliance:** 100% synthetic fictional data; every GSTIN carries the fictional PAN marker `'Q'`. Held-out test data (`data/hidden/`) was strictly withheld and never uploaded or shown to any model or external API.

### Hyperparameters
- **LoRA Rank ($r$):** 48
- **LoRA Alpha ($\alpha$):** 96
- **Dropout:** 0.0
- **Target Modules:**
  - Attention projections: `q_proj`, `k_proj`, `v_proj`, `o_proj` (on the 8 full-attention layers of Qwen3.5's hybrid architecture)
  - MLP projections: `gate_proj`, `up_proj`, `down_proj` (across all 32 transformer layers)
  - Total adapted tensors: 256
- **Epochs:** 5 (215 optimizer steps)
- **Learning Rate:** 1e-5 with cosine decay (`min_lr_ratio: 0.1`)
- **Warmup:** 0.08
- **Weight Decay:** 0.015
- **Gradient Clipping:** 1.0
- **Format:** Single-turn SFT (`data_format: "chat"`) with empty `<think></think>` reasoning trace and stop token `<|im_end|>`.

---

## Intended Use & Pipeline Integration

GST-Audit separates unstructured interpretation from deterministic legal enforcement:

1. **Extraction (A4 Model):** Parses raw OCR/plain text into normalized JSON containing:
   - Supplier, recipient, and ship-to names, addresses, and 15-digit GSTINs.
   - Invoice number, dates (issue, supply, payment book, bank credit), and reverse charge declaration.
   - Line items: description, HSN/SAC code, quantity, unit, unit price, discount, taxable value, and GST rates.
   - Totals: taxable total, CGST, SGST, IGST, round-off, and grand total.
2. **Deterministic Engine (`src/gst_audit/engine.py`):**
   - GSTIN structure and Modulus 36 checksum calculation.
   - Section 10 / Section 12 Place of Supply determination.
   - Rule 46 mandatory invoice particular checks.
   - Rate transition resolution under Section 14 and Notification 9/2025-CT(R).
   - Strict 4-verdict decision hierarchy: `OUT_OF_SCOPE` > `ISSUES_FOUND` > `NEEDS_REVIEW` > `PASS_CHECKED_SUBSET`.

---

## Evaluation & Benchmarks

The model was evaluated against rule-based and hosted LLM baselines on the GST-Audit benchmark:

| Model / Baseline Arm | Split | Invoices ($n$) | M1 Field Acc | M4 Invoice Exact Match | M5 False Positive Rate |
|---|---|---|---|---|---|
| **A0 (Regex Rules)** | `data/dev` | 600 | 0.9731 | 0.8083 (80.8%) | 0.1975 (19.8%) |
| **A0 (Regex Rules)** | `data/hidden/hidden_test` | 600 | 0.7492 | **0.1750 (17.5%)** | **0.8889 (88.9%)** |
| **Gemma-4-26B-A4B-IT** (Hosted LLM) | `data/dev` | 600 | 1.0000 | **0.0000 (0.0%)** | **1.0000 (100%)** |
| **A3v2 Gemma4:e2b** (Prompted 2B) | `data/dev` (subset) | 120 | 0.9333 | 0.2583 (25.8%) | 0.6800 (68.0%) |
| **A4 Qwen3.5-4B LoRA** (Quantized) | `data/dev` (subset) | 120 | *Evaluating* | *Evaluating* | *Evaluating* |

---

## Inference Instructions

### Local Ollama Execution
```bash
# 1. Create model using Modelfile
ollama create gst-audit-a4 -f Modelfile

# 2. Run via Ollama API or CLI
curl http://localhost:11434/api/chat -d '{
  "model": "gst-audit-a4:latest",
  "messages": [{"role": "user", "content": "<SFT_SYSTEM_PROMPT>\n\nINVOICE TEXT:\n<RAW_TEXT>"}],
  "options": {"temperature": 0}
}'
```

---

## Limitations & Edge Cases
- **Fictional Data Domain:** Trained exclusively on synthetic invoices featuring fictional entities. Out-of-distribution human handwriting or skewed low-resolution scans require pre-OCR processing.
- **Service Invoices & Exemptions:** Currently focused on goods invoices; service accounting codes (SAC) and complex input tax credit eligibility are scoped to `NEEDS_REVIEW` or `OUT_OF_SCOPE`.
