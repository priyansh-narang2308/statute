# Statute — Hackathon Submission & Verification Report

**Competition:** Adaption Adaptive Intelligence Challenge (Adaption × HackCulture)  
**Repository:** [https://github.com/priyansh-narang2308/statute](https://github.com/priyansh-narang2308/statute)  
**Hugging Face Profile:** [https://huggingface.co/priyansh2308](https://huggingface.co/priyansh2308)  
**Sovereign Dataset:** [priyansh2308/statute-indian-gst-sft](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft)  
**Scaling Laws & Benchmark Dossier:** [research/phase3/03_FINAL_FLEET_BENCHMARK.md](../research/phase3/03_FINAL_FLEET_BENCHMARK.md)  
**Date:** 28 November 2026

---

## Executive Summary

**Statute** separates **unstructured sensory parsing** (performed by fine-tuned small/medium language models trained via Adaption AutoScientist) from **statutory legal adjudication** (performed by a versioned, zero-hallucination deterministic rules engine covering Indian CGST, IGST, and Rule 46 compliance).

Untuned frontier and local models fail badly on deterministic invoice auditing: end-to-end 2B–5B models score `0.0%–1.7%` exact match (`M4`), and hosted `gemma-4-26b-a4b-it` (`n=600` dev) scores `0.0%` exact match with a `100.0%` false-positive rate. Regex baselines (`A0`) appear competitive on known dev layouts (`78.33%` subset / `80.83%` full dev), but collapse to **`17.50%` (`n=600`)** (`20.62%` on the matched `n=97` subset) when evaluated on unseen templates in the held-out `hidden_test` split.

By training `Qwen/Qwen3.5-4B` with Adaption AutoScientist on `3,939` leak-free statutory SFT pairs, our **`A4` (`gst-audit-a4:latest`)** model achieves:
- **`91.67%` exact match (`M4`)** on the frozen dev subset (`n=120`), with **`95.83%`** verdict accuracy, **`6.38%`** false positive rate, and **`0.0%`** false negative rate.
- **`85.7%` vs `22.3%` exact match on 600 fresh unseen invoices (`hidden_v2`), +63.3 pp (95% CI +59.2 to +67.5); verdict accuracy `92.2%` vs `52.0%`; `0` false negatives.** `hidden_v2` (seed 4242) replaced the original hidden split after its baseline outputs were exposed; it shares no text with any other split and its labels agree 100% with the independent verifier.

---

## Criterion 1: Performance Delta Over Untuned Baseline (30%)

All metrics below are reproduced from `results/stage1/benchmark_matrix.json` and `results/headroom_2026-11-24.json`.

| Arm | Model / Engine | Split & Scope | Field Acc (`M1`) | Code Macro F1 (`M3`) | Invoice Exact (`M4`) | Verdict Acc | False Pos (`M5`) | False Neg (`M6`) | Noise Delta (`M9`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hosted Untuned** | `gemma-4-26b-a4b-it` | `dev` (`n=600`) | 100.0%* | 0.78% | **0.00%** | 41.17% | 100.0% | 0.0% | 0.0% |
| **A1 (End-to-End)** | `gemma4:e2b` | `dev` subset (`n=120`) | — | 5.74% | **0.83%** | 37.50% | 80.85% | 28.00% | -1.28% |
| **A2 (Prompt+Rules)** | `gemma4:e2b` | `dev` subset (`n=120`) | — | 8.60% | **1.67%** | 40.83% | 83.00% | 18.00% | — |
| **A3v2 (Untuned Hybrid)** | `gemma4:e2b` | `dev` subset (`n=120`) | 93.30% | 55.60% | **25.83%** | 55.00% | 68.10% | 0.00% | — |
| **A0 (Regex Rules)** | Deterministic regex | `dev` subset (`n=120`) | 96.11% | 63.80% | **78.33%** | 86.67% | 23.40% | 2.00% | -17.95% |
| **A4 (Fine-Tuned SFT)** | **`gst-audit-a4:latest`** | `dev` subset (`n=120`) | **99.68%** | **91.55%** | **91.67%** | **95.83%** | **6.38%** | **0.00%** | **-5.49%** |
| **A0 (Regex Rules)** | Deterministic regex | `hidden_test` (`n=600`) | 74.92% | 31.53% | **17.50%** | 47.00% | 88.89% | 0.00% | -5.42% |
| **A0 (Regex Rules)** | Deterministic regex | `hidden_v2` (`n=600`) | 76.06% | 31.36% | **22.33%** | 52.00% | 86.89% | 0.00% | -7.11% |
| **A4 (Fine-Tuned SFT)** | **`gst-audit-a4:latest`** | `hidden_v2` (`n=600`) | **99.43%** | **63.43%** | **85.67%** | **92.17%** | **10.66%** | **0.00%** | +0.07% |

*\*Note on Hosted `gemma-4-26b-a4b-it`: `score_extraction=False` for end-to-end arms where field-level extraction was skipped; end-to-end audit exact match (`M4`) was `0/600` (`0.00%`).*  
*Note: `hidden_v2` is a fresh 600-invoice held-out split (reserved layouts and state pairs, seed 4242) generated on 2 Dec 2026. Both arms are scored on identical IDs; paired bootstrap 95% CI for the exact-match gain is +59.2 to +67.5 pp (`results/stage1/ci_hidden_v2_A0_vs_A4.json`). Raw pre-repair schema validity for A4 is 69.5%; all outputs were valid JSON.*

### Why Untuned Models & Regex Both Fail Where A4 Succeeds
1. **End-to-end LLMs fail statutory arithmetic and abstention boundaries:** When asked to memorize Rule 46, s.14 bank-credit provisos, and rate tables simultaneously in context (`A1`/`A2`/`Hosted 26B`), models trigger 81%–100% false positives on valid invoices.
2. **Regex collapses under layout shift:** `A0` drops from `78.33%` (`dev120`) to `20.62%` (`hidden97`) / `17.50%` (`hidden600`) because reserved unseen templates break positional pattern heuristics.
3. **SFT extraction + deterministic engine generalizes to unseen layouts:** `A4` holds `85.67%` exact match and `99.43%` field accuracy on 600 unseen `hidden_v2` invoices, where regex drops to `22.33%`.

---

## Criterion 2: Cross-Architecture Scaling Laws & Model Diversity (25%)

Five architectures across three distinct model families (**Qwen3.5/3.6 MoE, Gemma 4, Llama 3.3**) from **4B to 70B parameters** were adapted via Adaption AutoScientist (8x H100 clusters) and published on Hugging Face:

| Model Architecture | Parameters | Run ID | Dataset Scale | Optimal AutoScientist Recipe | Relative Win Rate vs Base | Hugging Face Repository |
| :--- | :---: | :--- | :---: | :--- | :---: | :--- |
| **`Qwen/Qwen3.5-4B`** | 4B Dense | `5f7ec2d2` | 3,939 rows | LoRA $r=48, \alpha=96$, all-linear, 5 epochs, `lr=1e-5` | **86.87%** | [priyansh2308/gst-audit-qwen3.5-4b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora) |
| **`Qwen/Qwen3.5-9B`** | 9B Dense | `2356ca73` | 8,933 rows | LoRA $r=64, \alpha=128$, all-linear, 5 epochs, `lr=2e-4` | **55.52%** | [priyansh2308/gst-audit-qwen3.5-9b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora) |
| **`Qwen/Qwen3.6-35B-A3B`** | 35B MoE (3B act.) | `aa60178b` | 13,920 rows | LoRA $r=8, \alpha=8$, `q/v_proj`, 1 epoch, `lr=1e-4` | **42.08%** | [priyansh2308/gst-audit-qwen3.6-35b-moe-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora) |
| **`google/gemma-4-31B-it`** | 31B Dense | `e3f9c575` | 55,348 rows | LoRA $r=32, \alpha=64$, all-linear, 2 epochs, `lr=1e-4` | **36.55%** | [priyansh2308/gst-audit-gemma-4-31b-lora](https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora) |
| **`meta-llama/Llama-3.3-70B`** | 70B Flagship | `1d138bc8` | 53,794 rows | LoRA $r=32, \alpha=64$, all-linear, 2 epochs, `lr=2e-4` | **42.28%** | [priyansh2308/gst-audit-llama-3.3-70b-lora](https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora) |

### Empirical Scaling Observation
Adaption's internal win rate compares the adapted checkpoint against its own untuned base checkpoint. On strict canonical JSON schema mapping, smaller dense models (`4B` and `9B`) exhibit dramatic relative uplift (`86.87%` / `55.52%`) when given high-rank `all-linear` LoRA adapters across 5 epochs, making quantized `4B` (`gst-audit-a4:latest`, 2.7 GB GGUF) ideal for local, sovereign on-device invoice compliance where sensitive tax data never leaves a company laptop. Larger `31B` and `70B` runs absorbed 53k–55k domain-augmented and vernacular-localized corpora (`hi, ta, mr`).

As an exploratory, anecdotal check we prompted three frontier hosted checkpoints (`qwen3.5-397b`, `nemotron-SEA-LION-v4.8-120b-a12b`, and `gemma-4-31b-it`) on 9 handwritten statutory cases (`results/stage1/frontier_tournament_scores.json`); this is not a benchmark.

---

## Criterion 3: Sovereign Dataset Engineering & Statutory Validity (25%)

1. **Zero-Contamination Generator/Verifier Split (`1.0` Agreement):**
   - `Generator A` (`src/gen/`) synthesizes noisy invoices without ever importing `Engine` (`src/gst_audit/`).
   - `Verifier B` (`src/verify/`) audits clean facts independently (`1.0` agreement, `0` quarantined rows across all splits).
   - Test suite `tests/test_independence.py` enforces module isolation automatically.
2. **Statutory Grounding:**
   - Official CBIC notifications and state gazette schedules (`rules/rate_table.csv` + `rules/sources/` with SHA-256 verification).
   - Enforces **Rule 46** particulars, **Mod-36 GSTIN checksums**, **IGST Act s.7/8/10(1)** place of supply, **CGST Act s.12/14** rate-change time of supply including the **4-working-day bank-credit proviso**, and **CGST Act s.9** reverse charge flags.
3. **Leakage Prevention & Corpus Transparency:**
   - All held-out state pairs (`27-29`, `08-24`, `32-33`) are stripped from SFT training files (`scripts/export_sft.py`: 4,000 train rows -> `3,939` clean SFT pairs published at [priyansh2308/statute-indian-gst-sft](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft)).
   - `data/hidden/hidden_test` (600 invoices, ~60% reserved unseen layouts) is never uploaded or used for training (`.gitignore` plus a guard test). Per-item baseline outputs were committed by mistake on 27 Nov and removed on 2 Dec 2026; a fresh hidden split will be used for the final number.
   - When inspecting Adaption's `augment` dataset (`dfd9be69`, 13,920 rows), `4,011` rows were Indian GST domain rows and `9,909` rows were Adaption's general-mix regularization rows. We disclose this exact composition rather than mislabeling regularization rows as pure GST invoices.

---

## Criterion 4: Active, Deep Use of Adaption Platform Tools (20%)

Every major capability in the `adaption` Python SDK was exercised in production:
- **`client.datasets.adapt` / `upload`:** Dataset quality scoring (9/10) and prompt deduplication (`b5d766bd`).
- **`client.datasets.augment`:** Scaled corpus across `087d7f9a` (8,933 rows), `dfd9be69` (13,920 rows), and `db7f22b5` (53,794 rows).
- **`client.datasets.localize`:** Pan-Indian localization across **6 vernacular scripts** (`9f3c28b3`: Hindi `hi`, Tamil `ta`, Marathi `mr` — 55,348 rows; `5698e750`: Kannada `kn`, Telugu `te`, Gujarati `gu` — 53,506 rows).
- **`client.datasets.invent`:** Synthesized `14,000` sovereign statutory and forensic dispute rows across two completed cloud jobs:
  1. `10,000`-row statutory audit dispute dataset (`b36708cc`, completed with **Grade A quality score `9.0/10`**, domains `legal.tax_law` and `corporate_business.business_law_compliance`; `1,000.0` credits).
  2. `4,000`-row forensic tax fraud, circular trading, and Section 132 fake invoicing dataset (`d80ea0d9`, completed with **Grade A quality score `9.0/10`**; `400.0` credits deployed).
- **`client.datasets.custom_evals`:** Exploratory `0–10` LLM-judge rubric scores (absolute scores are low):
  1. `3.08/10` post-adaption vs `2.83/10` pre-adaption (relative +8.8%, Eval ID `d835b27c` on 55k corpus).
  2. `3.88/10` post-adaption vs `3.26/10` pre-adaption (relative +19.0%, Eval ID `884cf46b` on 13.9k 35B MoE corpus).
- **`client.autoscientist`:** 5 completed H100 optimization runs (`4B`, `9B`, `35B MoE`, `31B`, `70B`), exported and pushed to Hugging Face Hub.
- **`client.responses.create`:** Exploratory comparison on 9 handwritten cases across 6 models (`deepseek-v4-flash`, `qwen3.5-397b`, `nemotron-SEA-LION-v4.8-120b-a12b`, `qwen-SEA-LION-v5-397b-a17b-plus`, `gemma-4-31b-it`, `glm-5.3-flash`).

---

## Frontier Research & Championship Post-Competition Milestones

Following the initial development phase, two advanced research frontiers were engineered and evaluated:

### Frontier 1: Synthetic ERP-Style Stress Set (`data/dev_wild`)
To evaluate commercial layout robustness beyond synthetic generator distributions, we curated **35 real-world inspired commercial Indian B2B invoice layouts** spanning **7 industry sectors** (Logistics & Supply Chain, Pharmaceuticals & Healthcare, FMCG & Consumer Goods, Electronics & IT Hardware, Textiles & Apparels, Steel & Heavy Manufacturing, Cloud & SaaS) across **5 distinct commercial ERP formatting paradigms** (Tally multi-column tables, Zoho inline split layouts, SAP nested purchase order grids, Marg wholesale distribution sheets, and Busy voucher registers).

All 35 layouts maintain **100.0% mathematical agreement (35/35)** against the deterministic verifier engine (`data/dev_wild/agreement.json`). Evaluating classical regex extractors against our fine-tuned `gst-audit-a4:latest` gives the following (note: invoices are synthetic, generated by `scripts/build_dev_wild.py`; exact match and verdict accuracy are the decision-relevant rows):

| Metric | Arm A0 (Deterministic Regex) | Arm A4 (Fine-Tuned Qwen3.5-4B) | Empirical Delta | Commercial Impact |
| :--- | :---: | :---: | :---: | :--- |
| **M1 Field Extraction Accuracy** | `43.64%` | **`90.97%`** | **+47.33 pp** | Recovers from varied ERP key naming and split header layouts |
| **M2 Required Statutory Field F1** | `61.60%` | **`100.00%`** | **+38.40 pp** | Never drops Rule 46 mandatory compliance particulars |
| **M4 Invoice Exact Match** | `0.00%` | **`31.43%`** | **+31.43 pp** | Regex completely collapses across diverse ERP formats |
| **Statutory Verdict Accuracy** | `45.71%` | **`48.57%`** | **+2.86 pp** | Correct legal classification under zero-hallucination engine |
| **JSON Schema Validity (v2)** | `100.00%` | **`100.00%`** | `0.00 pp` | Zero malformed payloads or crashes |
| **Inference Latency** | `1.0 ms` | `20.84 s` | - | Instant regex vs deep neural contextual parsing |

*Reproduce via `PYTHONPATH=src python3 src/evaluation/run_dev_wild.py` (results archived in `results/stage1/dev_wild_benchmark.json`).*

### Frontier 2: Interactive Verification Arena & Statutory Financial Risk Calculator
The production web application ([src/app/](file:///Users/priyanshnarang/Developer/adaption-hack/src/app/)) includes an interactive dual-reader comparison studio and financial penalty engine:
1. **Side-by-Side Dual Reader Audit:** Direct visual comparison between any two extraction arms (e.g. `A0` Regex vs `A4` Sovereign Fine-Tuned) showing diffs in extracted particulars, rule triggers, and final legal verdicts.
2. **Statutory Financial Exposure Calculator ([src/app/penalties.py](file:///Users/priyanshnarang/Developer/adaption-hack/src/app/penalties.py)):**
   - **Input Tax Credit Disallowance (CGST Section 16(2)):** Full disallowance of invalid invoice tax credits.
   - **Shortfall Tax Demand (CGST Section 73):** Underpaid tax recovery for under-rate or missing tax invoices.
   - **Statutory Interest (CGST Section 50(1)):** Mandated 18% per annum pro-rata interest from invoice date to audit settlement date.
   - **General Penalty Exposure (CGST Section 122(1) / Section 125):** Automated penalty calculation gated by statutory minimum caps (₹10,000 / ₹25,000).
3. **Official Form GST DRC-01A Pre-Notice Exporter ([src/app/drc01a.py](file:///Users/priyanshnarang/Developer/adaption-hack/src/app/drc01a.py)):**
   - Implements official statutory intimation under Rule 142(1A) of the CGST Rules, 2017.
   - Generates formal, printable pre-notice documentation detailing tax ascertainment across CGST/SGST/IGST heads, Section 16(2) grounds, Section 73 shortfalls, and Section 50(1) interest.

### Frontier 4: Kaggle & Colab 1-Click Interactive Reproducibility Demo
For evaluation without local dependencies or GPU setup, we authored and validated a self-contained, 1-click interactive demo notebook ([notebooks/statute_interactive_audit_demo.ipynb](file:///Users/priyanshnarang/Developer/adaption-hack/notebooks/statute_interactive_audit_demo.ipynb) and [kaggle/statute_interactive_audit_demo.ipynb](file:///Users/priyanshnarang/Developer/adaption-hack/kaggle/statute_interactive_audit_demo.ipynb)):
1. **Interactive Statutory Audit Arena:** Pre-loaded with 5 diverse commercial and forensic scenarios (Clean Compliant, Section 14 Rate Mismatch, Wrong Tax Head Interstate vs Intrastate, Corrupted Mod-36 GSTIN Checksum, and Rule 46 Missing Particulars).
2. **Dual-Reader Mode:** Instant 1-millisecond CPU execution via Arm A0 rules, or live 4-bit neural LoRA inference using the published Hugging Face checkpoint ([priyansh2308/gst-audit-qwen3.5-4b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora)).
3. **Interactive Invoice Sandbox:** Allows judges to paste custom invoice text and audit legal compliance and financial penalty exposure with a single click.

### Frontier 5: Video Demonstration & December 19 Finalist Pitch Deck
1. **3-Minute Video Demonstration Script ([docs/DEMO_VIDEO_SCRIPT.md](file:///Users/priyanshnarang/Developer/adaption-hack/docs/DEMO_VIDEO_SCRIPT.md)):**
   - Precise second-by-second cue sheet (0:00 to 3:00) with visual directions and exact voiceover narrative.
   - Covers the macroeconomic problem, the two-stage sovereign architecture, the Adaption platform training pipeline, the live comparison UI, and the 1-click Kaggle demo.
2. **10-Slide Finalist Presentation Deck ([docs/PRESENTATION_DECK.md](file:///Users/priyanshnarang/Developer/adaption-hack/docs/PRESENTATION_DECK.md)):**
   - Slide-by-slide structure with speaker scripts for the live 19 December finalist presentation.
   - Comprehensive Anticipated Judge Q&A section with data-backed answers addressing cloud vs local inference, synthetic-to-real generalization, gazette rate updates, and statutory penalty mechanics.

---

## Verification & Reproducibility

- **Unit & Integration Tests:** `PYTHONPATH=src pytest` -> **251 passed, 0 failed** (`tests/` covers golden legal matrices, rate table SHA integrity, generator/verifier independence, SFT leakage guards, synthetic stress-set schemas, demo notebook syntax, DRC-01A notice generation, and FastAPI endpoints).
- **Local Web App:** `bash scripts/run_app.sh` serves an offline FastAPI interface on `127.0.0.1:8765` wired to both Regex (`A0`) and local quantized **`gst-audit-a4:latest`** (`A4`).
- **Interactive Cloud Demo:** [notebooks/statute_interactive_audit_demo.ipynb](file:///Users/priyanshnarang/Developer/adaption-hack/notebooks/statute_interactive_audit_demo.ipynb) runs out-of-the-box on Kaggle / Google Colab with zero configuration.

## Negative result: schema-constrained decoding (A4s)

About 30% of raw A4 outputs fail the schema before the deterministic `sanitize` repair (mostly `doc_type: "GST_TAX_INVOICE"` and a `quantity` key). We tried forcing valid output with Ollama's JSON-schema `format` (arm `A4s` in `evaluation.run_headroom`, with every key required and in training order). Raw validity went to 100%, but on dev invoices accuracy dropped: in a spot check of 5 dev invoices that unconstrained A4 gets all right, A4s got 2 of 5; after reordering keys to match training it recovered only 1 of the 3 it missed. Typical errors were HSN emitted as null and wrong quantities. We kept unconstrained A4 plus `sanitize`, and we report raw validity as measured. A4s was not run on hidden_v2.

## Stress test: unseen invoice layouts (`ood_layouts`)

Every earlier split uses the same family of text templates. To test layout transfer we wrote 8 new layouts (`src/gen/render_ood.py`) that never appear in train, dev or hidden data: marketplace-style table, ERP grid with HSN summary, e-invoice-style sectioned print, professional-services letter, ERP key=value export, two-column header, Hindi-English bilingual, and a bill-summary statement. Facts and labels come from the same generator (fresh seed 7171), so labels stay valid; the independent verifier agrees 1.0. All invoices are synthetic.

| Metric (n=100) | A0 regex | A4 fine-tuned | Delta (95% paired CI) |
|---|---|---|---|
| Invoice exact | 5% | 41% | +36 pp [+26, +46] |
| Verdict accuracy | 42% | 67% | +25 pp [+17, +33] |
| Field accuracy | 47.9% | 96.4% | |
| False-negative rate | 0% | 0% | |
| False-positive rate | 100% | 68.6% | |

The model reads nearly every field correctly but, on unfamiliar layouts, sometimes leaves a unit of measure or the grand total empty; the deterministic engine then reports "missing field" issues the invoice does not have. It still never misses a real issue. Broader layout diversity in training is the obvious next step; we did not tune anything on this set.

Disclosure: in a first run, one layout was headed "e-Invoice" although those invoices carry no IRN, which made the model (reasonably) flag them as e-invoices. We corrected that heading, regenerated the set and re-ran both arms from scratch; the numbers above are from that second run. The first run gave A4 41% exact, 63% verdict.
