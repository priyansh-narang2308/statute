---
language:
- en
license: apache-2.0
tags:
- legal-benchmark
- gst
- tax-audit
- synthetic-dataset
- information-extraction
size_categories:
- 1K<n<10K
task_categories:
- text-generation
- token-classification
---

# Dataset Card: GST-Audit Synthetic Benchmark

## Dataset Description

The **GST-Audit Benchmark** is a synthetic, legally grounded dataset of Indian Goods and Services Tax (GST) Business-to-Business (B2B) tax invoices designed to evaluate information extraction models and automated statutory tax audit systems.

- **Domain:** Indian Indirect Taxation (CGST Act 2017, IGST Act 2017, CGST Rules 2017)
- **Generator Version:** `gen-0.2.0`
- **Verifier Engine:** `engine-0.2.0`
- **Total Invoices:** 6,300 across 5 strictly isolated splits
- **Real-World Scraped / Paid Data:** Exactly 0 rows. 100% synthetic and fictional.

---

## Dataset Structure

Every invoice record consists of three synchronized files across matching directories:
1. `texts/<id>.txt`: Unstructured, noisy text representation simulating OCR output or plain text invoices.
2. `clean/<id>.json`: Ground-truth structured extraction conforming to `extraction.v2` schema.
3. `meta/<id>.json`: Invoice generation metadata, including scenario classification, injected noise operations, template family, and the statutory audit verdict.

### Dataset Splits

| Split Name | Invoices ($n$) | Seed | Role & Use Case | Heavy Noise ($\ge 3$ ops) |
|---|---|---|---|---|
| `train` | 4,000 | 505 | Training split for fine-tuning extractors (3,939 after filtering) | 1,228 (30.7%) |
| `train_dev` | 1,000 | 101 | Earlier development / validation split | 303 (30.3%) |
| `dev` | 600 | 202 | Frozen evaluation split for benchmarking models and rule engines | 191 (31.8%) |
| `prompt_dev` | 100 | 303 | Split reserved exclusively for few-shot prompt engineering | 27 (27.0%) |
| `hidden_test` | 600 | 909 | Strictly held-out test split (gitignored, withheld from models/APIs) | 169 (28.2%) |

---

## Statutory & Legal Grounding

The dataset encodes compliance checks across Indian GST statutes:

1. **Rule 46 Particulars (CGST Rules, 2017):**
   - Mandatory supplier & recipient particulars (clauses a & d).
   - Consecutive, unique invoice numbers up to 16 alphanumeric characters (clause b).
   - Date of issue (clause c).
   - Place of supply with state name for inter-State supplies (clause n).
   - Reverse charge declaration statement (clause p).
   - Line particulars: HSN/SAC, description, unit, quantity, rate, taxable value, and tax amounts (clauses g–m).
2. **Time of Supply & Rate Transitions (CGST Act Section 14):**
   - Simulates rate changes under Notification No. 9/2025-Central Tax (Rate) effective 22 September 2025.
   - Evaluates whether the applicable tax rate depends on the invoice date, delivery date, or bank credit date.
3. **Place of Supply Determination (IGST Act Section 10 & 12):**
   - Intra-State vs. Inter-State classification (CGST+SGST vs. IGST).
   - Bill-to / Ship-to triangulation under Section 10(1)(b).
4. **Valuation & Arithmetic (CGST Act Section 15):**
   - Pre-discount line arithmetic, column subtotals, round-off tolerances ($\le$ ₹1.00), and grand totals.

---

## Dual-Agent Generator & Verifier Verification

To guarantee zero labeling noise:
1. **Generator A (`src/gen/`):** Generates business facts first, synthesizes line items and tax schedules, renders text via template engines, and injects realistic noise.
2. **Verifier B (`src/verify/`):** Independently executes the statutory rules engine on the raw extracted facts.
3. **Agreement Gate (`src/evaluation/agree.py`):** Compares generator intent with verifier output. Invoices are quarantined if arithmetic or statutory agreement is not **1.0 (100%)**.

---

## Noise & Variation Models

Realistic document distortion is applied through controlled noise operations:
- **OCR Confusables:** Substitutes visually similar characters (e.g. `O` $\leftrightarrow$ `0`, `I` $\leftrightarrow$ `1`, `S` $\leftrightarrow$ `5`) strictly in labels and firm names (never corrupting monetary figures).
- **Layout Jitter:** Multi-column collapse, line wrapping, dropped label headers, and random whitespace shifts.
- **Language & Digits:** Hindi/Hinglish headers (Devanagari script), Tally ERP-style tables, Indian lakh/crore comma grouping (`₹1,23,456.00`) vs. international formats.
- **Reserved Formats:** `hidden_test` includes reserved line formats and templates completely unseen in training or dev splits.

---

## Privacy, Ethics & Leakage Prevention

- **Fictional Taxpayers:** All entity names, addresses, and bank accounts (`FAKE0000000`) are synthetically generated.
- **PAN Fictional Marker:** Every 15-digit GSTIN embeds the character `'Q'` as the 4th PAN character (position 6), preventing collision with real registered taxpayers.
- **Leakage Integrity:** Verified by `tests/test_independence.py`:
  - 0 identical normalized text strings across splits.
  - 0 shared GSTINs between any train/dev/hidden split pair.
  - 0 shared (supplier GSTIN, invoice number) tuples across splits.
