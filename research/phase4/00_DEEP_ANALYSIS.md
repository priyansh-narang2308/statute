# Phase 4 · 00: Deep Codebase, Legal, Evaluation & Strategy Analysis

Date: **2026-11-26** · Repo commit baseline: current local HEAD · Test baseline: `229 passed in 15.57s` (`PYTHONPATH=src pytest -q`, run 2026-11-26) [VERIFIED].

> **Epistemic labels used throughout:**
> - **VERIFIED** — directly observed in local repository files, tool output, or retrieved primary/official documentation.
> - **INFERRED** — reasoned conclusion from verified facts; explicitly flagged as inference.
> - **UNKNOWN** — cannot be confirmed without running an unapproved operation, querying an external API, or obtaining organizer clarification.

---

## Executive Summary: 10 Most Important Findings

1. **A4 (`adaption_qwen3_5_4b_indian_gst_invoice_extra_5f7ec2d2`) is trained and sitting idle on disk — measuring it on `dev` and `hidden_test` is the #1 blocker.** The LoRA adapter (`models/a4_adapter/`, 254.8 MB `adapter_model.safetensors`, sha256 `0fe29fd1...`) finished 5 epochs / 215 steps at eval loss `0.0010` (`models/a4_adapter/trainer_state.json:1769-1776`), yet **no actual M4 score exists for A4** [VERIFIED]. Until A4 beats A0 (`0.808` full dev, `0.607` heavy noise) and generalizes to the unseen `R` templates in `hidden_test`, Criterion 1 is unproven [VERIFIED].
2. **The evaluation metrics have two subtle bugs that overstate LLM performance:**
   - `M3_code_macro_f1` (`src/evaluation/metrics.py:133,140`) averages **only** over codes present in gold, silently dropping codes with 0 gold occurrences and non-zero false positives (e.g., 7 spurious codes in `A3v2_gemma4_e2b` with `F1 = 0.0`, including 50 `GSTIN_STATE_MISMATCH` errors) — inflating `A3v2` M3 from `0.371` (all 21 codes) to `0.556` [VERIFIED].
   - `M8_abstention_precision/recall` (`src/evaluation/metrics.py:121-123`) lumps `NEEDS_REVIEW` and `OUT_OF_SCOPE` together AND credits `EXTRACTION_INVALID` schema failures (mapped to `NEEDS_REVIEW` in `src/evaluation/run_headroom.py:108`) as abstention true positives [VERIFIED].
3. **A0 (regex baseline) is tightly overfit to seen `E/T/H/S` + `A/B/C/D` templates, while `hidden_test` still contains ~16% non-`R` items.** `src/evaluation/rules_parser.py:19-34,165,209-218` hardcodes exact `render.py` label strings, OCR inverse maps, and totals delimiters. In `hidden_test`, `render.py:70-71` selects `labset="R"` (`p=0.6`) and `linefmt="R"` (`p=0.6`) **independently**, so `357/600` (`59.5%`) use label `R`, `380/600` (`63.3%`) use format `R`, and ~16% use neither (`data/MANIFEST.json:387-400`). Judges will rightly ask for the strict `R`-only out-of-template slice [INFERRED].
4. **The generator has a verified state-pair leakage bug (`08-24`, `32-33`) and small lexical diversity.** `src/gen/generator.py:61,183-190` checks sorted `pair` against unsorted tuples `("24", "08")` and `("33", "32")`, so only `("27", "29")` is withheld from `dev`/`prompt_dev`/`train`. `scripts/export_sft.py:35,67` fixes this for SFT training (filtering 61 rows -> `3,939` rows), but `08-24` and `32-33` remain in `dev` (`7` items) and `prompt_dev` (`2` items) [VERIFIED]. Furthermore, the entire synthetic corpus draws from 18×14 firm names, 8 streets, 8 HSNs (17 descriptions), and 5 boilerplate strings [VERIFIED].
5. **The deterministic rules engine (`src/gst_audit/`) is remarkably clean and 100% self-consistent with `generator.py`, but has 5 real legal/logic bugs:**
   - `_rates()` (`src/gst_audit/engine.py:255`) overwrites `TimeOfSupply` per line, losing earlier lines' rate-version metadata on multi-line invoices, and passes only the single `near` change date to `receipt_date()` (`engine.py:241-242`) [VERIFIED].
   - `tos.receipt_date()` (`src/gst_audit/tos.py:53-56`) silently accepts `book` when `bank is None` (even if `book < C`, where an unstated late bank credit `> 4` working days after `C` would legally flip `P` to after `C` under the s.14 proviso) [VERIFIED].
   - `tos.working_day_after()` (`src/gst_audit/tos.py:31-37`) treats all Saturdays as non-working days, ignoring RBI banking rules (1st, 3rd, and 5th Saturdays are bank working days) [VERIFIED].
   - `pos.place_of_supply()` (`src/gst_audit/pos.py:66-68`) triggers IGST s.10(1)(b) (bill-to/ship-to third-person deeming rule) whenever `ship != bill`, even if `ship_to.name == recipient.name` and `ship_to.gstin is None` (same entity receiving goods at its own branch/site -> legally s.10(1)(a)) [VERIFIED].
   - `rates.guard_holds()` (`src/gst_audit/rates.py:90-97`) uses naive substring `"tractor" in d` (misclassifying `"non-tractor"` as 5% retreaded tractor tyre) and treats any non-tractor 4012 description mentioning `"retread"` as 18% rather than abstaining when vehicle type is unspecified [VERIFIED].
6. **Supplier `GSTIN_STATE_MISMATCH` creates a destructive cascade in `engine.py` + `pos.py`.** When a reader (like `A3v2`, 55 times in `results/stage0/diagnosis.json:21-22`) mis-extracts `supplier.state_code` from the recipient instead of the supplier GSTIN, `pos._party_state()` (`src/gst_audit/pos.py:42-43`) returns `None`, which triggers `SUPPLIER_LOCATION_UNDETERMINED` (`NEEDS_REVIEW`) and skips `_declared_pos`, `_tax_type`, and `_rates` — even though the supplier's GSTIN prefix is legally authoritative for registration state [VERIFIED].
7. **`llama.cpp` `convert_hf_to_gguf.py` DOES support `Qwen3_5ForConditionalGeneration`, making the Kaggle → GGUF Q4_K_M → Ollama path viable.** Upstream `ggml-org/llama.cpp` maps `Qwen3_5ForConditionalGeneration` to `MODEL_ARCH.QWEN35` (PR `#19468` and `conversion/qwen.py`), and local Ollama `0.40.16` already caches `qwen3.5:2b` (`docs/SETUP.md:10-11`). Still, converting a PEFT-merged `Qwen/Qwen3.5-4B` multimodal config (`adapter_config.json` excludes `model.visual.*`) carries conversion risk; a Kaggle GPU transformers/vLLM fallback on `dev` only keeps evaluation unblocked [VERIFIED / INFERRED].
8. **Custom Modelfile templating for Ollama A4 has a high-risk trap:** `models/a4_adapter/chat_template.jinja:144-148` opens the assistant turn with `<|im_start|>assistant\n<think>\n\n</think>\n\n` (guarded by `tests/test_sft_export.py:98`), and `src/app/service.py:60` sends a single user message with no system message. A mismatched Ollama `TEMPLATE` (e.g., injecting an empty system block or omitting `<think>\n\n</think>\n\n`) will silently degrade A4 [VERIFIED].
9. **Criterion 4 (Adaptive Data + AutoScientist + Visualize) is currently under-leveraged:** Only `Prompt Deduplication` (`40` credits) and one `AutoScientist` run (`0` credits via voucher) have been executed, and training used the *Original* columns rather than adapted columns (`research/phase3/02_GATE_AND_NEXT_STAGE.md:6-10`). **Visualize has not been used at all (`0` evidence), and Adaptive Data `expand`/`custom_evals`/`invent` have not been used** (`~2,510` credits remain unused) [VERIFIED].
10. **Weekly Giveaway metric (`tokens` vs `credits`) is CONFLICTING — do not burn credits blindly.** Week 1 ends **Sat 28 Nov 2026** (2 days away), Week 2 runs **29 Nov–5 Dec**, Week 3 runs **6–12 Dec** (`research/01_COMPETITION_FORENSICS.md:37-43`). Hosted Responses API baselines (`deepseek-v4-flash` at `$0.045/$0.14` per 1M tokens, `gemma-4-31b-it` at `$0.09/$0.34`, `qwen3.5-397b` at `$0.55/$3.50`) on `dev` cost **< 3 credits** while generating high token volume and strengthening Criterion 1 [VERIFIED / INFERRED].

---

## 1. Architecture Map

### 1.1 Complete Inventory of Files Read

- **`src/gst_audit/`** (Deterministic Rules Engine `0.2.0`):
  - `__init__.py` (`ENGINE_VERSION = "0.2.0"`), `models.py` (`Extraction`, `Audit`, enums, Pydantic `extra="forbid"`), `states.py` (`STATES`, `UTGST_CODES`, `is_valid_state`, `uses_utgst`), `gstin.py` (`checksum_char`, `structure_ok`, `checksum_ok`, `is_fictional`, `make`), `pos.py` (`place_of_supply`, `_party_state`, `PosResult`), `tos.py` (`working_day_after`, `receipt_date`, `decide`, `TosResult`), `rates.py` (`RateTable`, `RateRow`, `guard_holds`, `REGIME_START`), `schema.py` (`extraction_schema`, `audit_schema`, `validate_extraction`, `--write`), `engine.py` (`Engine`, `Config`, `UNASSESSED`, `_scope`, `_rule46`, `_gstins`, `_other_charges`, `_arithmetic`, `_declared_pos`, `_tax_type`, `_rates`, `_finish`).
- **`src/gen/`** (Generator A `gen-0.2.0`, isolated from `gst_audit`/`verify`):
  - `__init__.py`, `generator.py` (`Gen`, `fictional_gstin`, `load_live_rates`, `gen_rate`, `words_inr`, `_tos_new`, `_inject`, `build`), `render.py` (`LABELS` E/T/H/S/R, `fmt_date`, `inr`, `render` with header `1/2/3`, line `A/B/C/D/R`, totals `x/y/z`), `noise.py` (`apply_noise` with 6 ops: `OCR_CONFUSABLES`, `COLUMN_MERGE`, `LINE_WRAP`, `DROP_LABEL`, `EXTRA_BOILERPLATE`, `WHITESPACE_JITTER`).
- **`src/verify/`** (Independent Verifier B, isolated from `gen` and `meta/`):
  - `__init__.py`, `verify.py` (`verify_split`: validates `<split>/clean/*.json` via `validate_extraction`, runs `Engine.audit()`, writes `<split>/verify/*.json`).
- **`src/evaluation/`** (Agreement, Baselines, Harness, Metrics):
  - `__init__.py`, `agree.py` (`check_split`: compares `meta/` vs `verify/`), `rules_parser.py` (`extract`, `fz`, `words_to_int`, `parse_date` — arm `A0`), `prompts.py` (`A1_SYSTEM`, `A2_SYSTEM`, `A3_SYSTEM`, `A3V2_SYSTEM`, `SFT_SYSTEM`, prompt hashes), `llm.py` (`chat`, `parse_json`, `ALLOWED_MODELS`), `run_headroom.py` (`sanitize`, `run`, `ABSTAIN_INVALID`), `hf_local.py` (legacy local bf16 runner — **DO NOT RUN**).
- **`src/app/`** (Local FastAPI Web UI on `127.0.0.1:8765`):
  - `__init__.py`, `server.py` (`app`, routes `/`, `/api/info`, `/api/samples`, `/api/samples/{sample_id}`, `/api/audit`), `service.py` (`available_readers`, `installed_ollama_models`, `_model_extract`, `audit_text`), `explain.py` (`FINDINGS`, `REVIEW`, `OUT_OF_SCOPE`, `ASSUMPTIONS`, `UNASSESSED`, `VERDICTS`, `money_impact`, `explain`), `static/index.html` (offline vanilla HTML/JS/CSS), `samples/` (`index.json` + 10 `.txt` synthetic invoices from `train`).
- **`rules/`**:
  - `rate_table.csv` (12 data rows: 9 `LIVE`, 2 `UNVERIFIED_GUARDED` (`R4011-x`, `R3101-x`), 1 `UNVERIFIED` (`ANY-pre`)), `sources/` (official PDFs, text extracts `ctr.txt`, `ctr_corr.txt`, `mgst.txt`, `itr.txt`, `n01.txt`, `n19.txt`, `SHA256SUMS`).
- **`scripts/`**:
  - `build_datasets.py` (builds splits, verifies, checks agreement & leakage, freezes 120-item `dev/headroom_ids.txt`, writes `data/MANIFEST.json`), `export_sft.py` (exports `train` to `data/sft/`, filters quarantine + `HOLDOUT_STATE_PAIRS`), `run_stage0.sh`, `run_stage0_v2.sh`, `summarize_stage0.py`, `diagnose_stage0.py`, `run_app.sh`, `smoke_a4.py` (**DO NOT RUN**).
- **`tests/`** (15 files, 229 tests):
  - `conftest.py`, `test_app.py`, `test_arithmetic.py`, `test_generator_invariants.py`, `test_golden_engine.py`, `test_golden_pos.py`, `test_golden_s14.py`, `test_gstin.py`, `test_harness.py`, `test_independence.py`, `test_property_regression.py`, `test_rate_table_integrity.py`, `test_rates.py`, `test_rule46.py`, `test_schema_and_ambiguity.py`, `test_sft_export.py`.

### 1.2 End-to-End Data Flow

```mermaid
flowchart TD
    RT["rules/rate_table.csv + rules/sources/*"] --> GEN["src/gen/generator.py + render.py + noise.py"]
    RT --> ENG["src/gst_audit/Engine (rates, pos, tos, gstin, engine)"]

    GEN -->|"texts/*.txt"| SPLITS["data/{train_dev,train,dev,prompt_dev,hidden_test}"]
    GEN -->|"clean/*.json (no labels)"| SPLITS
    GEN -->|"meta/*.json (intended labels)"| SPLITS

    SPLITS -->|"clean/*.json only"| VER["src/verify/verify.py"]
    ENG --> VER
    VER -->|"verify/*.json"| AGR["src/evaluation/agree.py"]
    SPLITS -->|"meta/*.json"| AGR
    AGR -->|"quarantine.txt + MANIFEST.json"| SPLITS

    SPLITS -->|"train only (filter quarantine + 3 holdout state pairs)"| SFT["scripts/export_sft.py"]
    SFT -->|"data/sft/train_extraction_pc.jsonl (3,939 rows)"| ADP["Adaption Platform: Adaptive Data (dedup) -> AutoScientist (Qwen3.5-4B LoRA)"]
    ADP -->|"Weights Export (.tgz)"| ADAPTER["models/a4_adapter/ (262 MB LoRA)"]

    ADAPTER -.->|"Planned: Kaggle CPU merge + llama.cpp GGUF Q4_K_M"| OLL["Ollama (127.0.0.1:11434) / gst-audit-a4:latest"]

    subgraph Inference & Evaluation
        READ_A0["A0: rules_parser.py (regex)"]
        READ_OLL["A1/A2/A3/A3v2: Ollama (llm.py / service.py)"]
        READ_A4["A4: Planned Ollama / Legacy hf_local.py"]
    end

    SPLITS -->|"texts/*.txt (dev / hidden_test local)"| READ_A0
    SPLITS -->|"texts/*.txt (dev only)"| READ_OLL
    SPLITS -->|"texts/*.txt (dev / hidden_test local)"| READ_A4

    READ_A0 -->|"extraction.v2 JSON"| SAN["run_headroom.sanitize() + validate_extraction()"]
    READ_OLL -->|"A3/A3v2 extraction JSON"| SAN
    READ_A4 -->|"extraction JSON"| SAN
    SAN --> ENG

    ENG -->|"audit_output.v2"| MET["evaluation/metrics.py + summarize_stage0.py"]
    READ_OLL -->|"A1/A2 end-to-end audit JSON"| MET
    SPLITS -->|"meta/*.json + clean/*.json"| MET

    USER["Local User / Invoice Text"] --> APP["src/app/server.py (127.0.0.1:8765)"]
    APP -->|"reader='rules'"| READ_A0
    APP -->|"reader='gemma4:e2b' or 'gst-audit-a4:latest'"| READ_OLL
    APP -->|"audit + explain.py"| UI["src/app/static/index.html"]
```

---

## 2. Correctness Audit of the Rules Engine (`src/gst_audit/`)

All checks were audited against `rules/rate_table.csv`, `rules/sources/ctr.txt`, `docs/RULE_SOURCES.md`, `docs/RULES.md`, and `research/phase2_5/01_CURRENT_GST_LAW_AND_NOTIFICATION_MATRIX.md`.

### 2.1 Verified Rate Table Integrity
- Every `LIVE` row in `rules/rate_table.csv` (`R2523-a`, `R3208-a`, `R3917-a`, `R7318-a`, `R8481-a`, `R8544-a`, `R4012-a/b/c`) was cross-checked by `tests/test_rate_table_integrity.py` against `rules/sources/SHA256SUMS`, `ctr.txt`, `mgst.txt`, `itr.txt`, and inspected directly in `rules/sources/ctr.txt` (`S.No.` 9, 50, 118, 138, 296, 466, 516) [VERIFIED].
- Unverified entries (`R4011-x`, `R3101-x`, `ANY-pre`) are never loaded (`src/gst_audit/rates.py:41-44`) [VERIFIED].
- Residual legal caveat documented in `docs/RULE_SOURCES.md:31,42`: `rules/sources/n09_2025_ITR.pdf` is a third-party-hosted copy (though numerically consistent with `9/2025-CT(R)` + `9/2025-MGST(R)`), and Notification `10/2025-CT(R)` (goods exemptions) and UTGST rate notifications were not read [VERIFIED].

### 2.2 Rule-by-Rule Legal & Implementation Audit

| Rule Area | Code Location | Status vs Law & Sources | Disagreements / Gaps (`file:line`) | Test Coverage |
|---|---|---|---|---|
| **GSTIN structure & checksum** | `src/gst_audit/gstin.py:19-44`<br>`src/gst_audit/states.py:9-28`<br>`src/gst_audit/engine.py:142-155` | Base-36 mod-36 weighted checksum (`1,2` alternating from left) matches standard GSTN format (`docs/RULE_SOURCES.md:49-50`, secondary-verified). | 1. **Missing GSTN special codes (`states.py:9-18`):** `"97"` (Other Territory, IGST s.2(16)) and `"99"` (Centre Jurisdiction / OIDAR) are rejected as `GSTIN_STRUCTURE_INVALID`.<br>2. **State mismatch cascade (`engine.py:154-155`, `pos.py:42-43`):** If `supplier.state_code != supplier.gstin[:2]`, `_gstins` emits `GSTIN_STATE_MISMATCH` (`WARN`), **and** `pos._party_state` returns `None`, causing `SUPPLIER_LOCATION_UNDETERMINED` (`NEEDS_REVIEW`) and skipping PoS, tax-type, and rate checks—even though GSTIN prefix legally fixes registration state.<br>3. **`ship_to.gstin` unchecked (`engine.py:143`):** `_gstins` checks only `supplier` and `recipient`.<br>4. **Fictional `'Q'` marker (`gstin.py:22`):** Believed unused in real PANs, marked `UNVERIFIED` (`gstin.py:9`). | Tested (`tests/test_gstin.py`, 6 tests). Missing: `ship_to` GSTIN, `"97"`/`"99"` codes, `recipient` state mismatch effect on `_party_state`. |
| **Place of supply (goods)** | `src/gst_audit/pos.py:48-93`<br>`src/gst_audit/engine.py:206-212` | Correctly implements IGST s.10(1)(b) override before s.10(1)(a)/(c), `dispatch_state_code` abstention, and UTGST abstention (`docs/RULE_SOURCES.md:14-16`). | 1. **s.10(1)(b) over-trigger (`pos.py:66-68`):** `ship_differs` triggers `IGST_s10_1_b` whenever `ship != bill`, even if `ship_to.name == recipient.name` and `ship_to.gstin is None` (same legal person directing delivery to its own site/unregistered depot -> legally s.10(1)(a) termination state, not s.10(1)(b) third-person direction).<br>2. **PPoB proxy (`pos.py:11,72`):** Uses `recipient` billing GSTIN state as proxy for principal place of business (reasonable for single-state entities; documented).<br>3. **Rule 46(n) state name (`engine.py:206-212`):** Checks 2-digit `declared_place_of_supply_state_code`, not whether the State *name* text was printed. | Tested (`tests/test_golden_pos.py`, 11 tests; `test_golden_engine.py`). **Untested:** same-name different-state `ship_to`, `goods_movement=False` with `ship_to`. |
| **IGST vs CGST+SGST** | `src/gst_audit/pos.py:84-93`<br>`src/gst_audit/engine.py:214-226` | Matches IGST Act s.7(1) (inter-State) and s.8(1) (intra-State). | 1. **UTGST vs SGST confusion (`engine.py:219,224-226`):** Line 219 groups `cgst, sgst, utgst` into `has_split`, and line 224 only checks `CGST_SGST_UNEQUAL` when `tt == INTRA_CGST_SGST`. Thus charging SGST instead of UTGST in Chandigarh (`04`) emits no `WRONG_TAX_TYPE` (mitigated because `pos.py:92` returns `UTGST_RATES_NOT_VERIFIED` -> `NEEDS_REVIEW`).<br>2. **Zero-rated line edge case (`engine.py:218-219`):** `(v or 0) > 0` ignores `0.0` rate/amount fields when checking wrong tax head. | Tested (`test_golden_pos.py`, `test_arithmetic.py`). **Weakly tested:** UTGST with wrong SGST/IGST head. |
| **Time of supply (s.12 / s.14)** | `src/gst_audit/tos.py:68-130`<br>`src/gst_audit/engine.py:229-267` | All 6 s.14(a)(i)-(iii), (b)(i)-(iii) clauses and s.12(2) match CGST Act ss.12(2), 14 (`docs/RULE_SOURCES.md:12-13`). | 1. **Multi-line `TimeOfSupply` overwrite (`engine.py:255`):** `out = TimeOfSupply(...)` overwrites previous lines, so only the last line's ToS rule/date appears in `Audit.time_of_supply`.<br>2. **Nearest-only change date in proviso (`engine.py:241-242`):** Only `near = min(changes, ...)` is passed to `receipt_date()`, rather than testing each change date.<br>3. **`lookup_date` indexing (`tos.py:129`):** `changes[v - 1]` works only while rate regimes transition monotonically by `valid_from` without `valid_to` gaps.<br>4. **s.12(2) unstated S/P near `REGIME_START` (`tos.py:105-127`):** For any invoice within 60 days of `2025-09-22` with `S=None` or `P=None`, `decide` enumerates pre-regime interval `0` and returns `RATE_TRANSITION_FACTS_MISSING` even on non-4012 items (consistent with conservative abstention, though undocumented for `2025-09-22`–`2025-11-20` invoices). | Strong coverage for single-line 4012 (`test_golden_s14.py`, 18 tests; `test_golden_engine.py`, 8 s.14 tests). **Untested:** multi-line mixed change dates, non-monotonic table windows. |
| **Bank-credit proviso (s.14)** | `src/gst_audit/tos.py:31-65` | Explanation (earlier of book/bank) and >4 working days proviso match CGST Act s.14 (`docs/RULE_SOURCES.md:13,20-23`). | 1. **Missing bank date with `book < C` (`tos.py:53-56`):** When `bank is None`, `receipt_date` returns `book` unconditionally, asserting *"the earlier-of rule can only move P earlier"*. **Legally false under the proviso:** if `book < C` and the unstated `bank` credit occurred >4 working days after `C`, the proviso moves `P` **later** (to `bank > C`), flipping `(b)(ii)` -> `(b)(i)` or `(a)(ii)` -> `(a)(i)`!<br>2. **Saturday handling (`tos.py:35`):** `d.weekday() < 5` treats **all** Saturdays as non-working days. Under RBI rules, 1st, 3rd, and 5th Saturdays are bank working days (only 2nd and 4th Saturdays are holidays). For a mid-week rate change, this shifts `lo` later by 1 day, potentially misclassifying a 5th-working-day credit when `holidays` is provided. | Tested for `C=2026-11-01` (Sunday) (`test_golden_s14.py:52-77`, `test_schema_and_ambiguity.py:41-45`). **Untested:** `book < C` with `bank=None`, rate change on Wed/Thu/Fri crossing a Saturday. |
| **HSN rate-on-date** | `src/gst_audit/rates.py:34-98`<br>`rules/rate_table.csv` | Longest prefix match on `LIVE` rows; `REGIME_START = 2025-09-22`. All 9 `LIVE` rows match cited notifications (`test_rate_table_integrity.py`). | 1. **Guard substring & negative-proof flaw (`rates.py:90-97`):** `"tractor" in d` matches `"non-tractor"` (assigning 5% instead of 18%!). Also `NOT_RETREADED_TRACTOR_TYRE` returns `True` whenever `not tractor and (retread or ...)`: an ambiguous `"Retreaded pneumatic tyre"` (vehicle unstated) is forced to 18% instead of `HSN_GUARD_FACT_MISSING`.<br>2. **10/2025-CT(R) exemptions unread (`docs/RULE_SOURCES.md:42`):** Conditional exemptions not checked (low risk for the 8 industrial headings). | Tested (`test_rates.py`, 12 tests; `test_rate_table_integrity.py`, 38 tests). **Untested:** `"non-tractor"` negation, ambiguous `"Retreaded tyre"`. |
| **Arithmetic & s.15** | `src/gst_audit/engine.py:158-204` | Checks line `qty*price - disc`, `taxable*rate`, column sums, `grand_total` (tol ₹1.00), `round_off > ₹1` (`WARN`), `words` (tol ₹0.50, `INFO`), `other_charges` -> `NEEDS_REVIEW`. | 1. **Grand total check skipped if `taxable_total is None` (`engine.py:193`):** Even when all lines have `taxable_value`, `t.taxable_total is None` silently skips checking `grand_total` (though `TOTAL_ARITHMETIC_ERROR` fires if `taxable_total` is missing? No! Line 191 also checks `if tv is not None`! Missing `totals.taxable_total` triggers **no** error at all!).<br>2. **₹1.00 tolerance on tiny lines (`engine.py:35,179`):** Fixed ₹1.00 tolerance exceeds 100% of tax on sub-₹5 lines (low practical impact). | Tested (`test_arithmetic.py`, 12 tests; `test_property_regression.py`). **Untested:** `totals.taxable_total=None` with wrong `grand_total`. |
| **Rule 46 particulars & scope** | `src/gst_audit/engine.py:93-140` | Checks r.46(a)-(d), (g)-(n), (p); reports 7 unassessed items in `UNASSESSED` (`engine.py:21-29`). | 1. **B2C vs B2B (`engine.py:100-101`):** Unregistered-buyer invoices without explicit `ScopeFlag.B2C` get `R46_MISSING_RECIPIENT_DETAILS` (`ERROR`) instead of `OUT_OF_SCOPE`.<br>2. **r.46(o) omission:** `UNASSESSED` omits r.46(o) delivery-address check (handled instead via `DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS`). | Tested (`test_rule46.py`, 23 tests). **Untested:** `B2C`, `IMPORT`, `MARGIN_SCHEME`, `CESS_PRESENT`, `DOC_TYPE_DEBIT_NOTE`, `DOC_TYPE_OTHER`. |
| **SEZ & out-of-scope** | `src/gst_audit/engine.py:93-99`<br>`src/gst_audit/pos.py:49-52` | Correctly flags `SEZ` as `OUT_OF_SCOPE` (even intra-state, per IGST s.7(5)(b)) and suppresses findings (`engine.py:271-273`). | No legal discrepancy. Note `pos.py:50-52` OOS check is unreachable via `Engine.audit` because `engine._scope` gates it at line 76. | Tested (`test_golden_engine.py:76-79`, `test_rule46.py:60`). |

---

## 3. Evaluation Integrity Audit (Judging Criterion 1)

### 3.1 Split Isolation & Leakage Audit
- **Seeds & hashes (`scripts/build_datasets.py:22-26`, `data/MANIFEST.json`):** `train_dev` (101, `n=1000`), `train` (505, `n=4000`), `dev` (202, `n=600`), `prompt_dev` (303, `n=100`), `hidden_test` (909, `n=600`), `headroom_ids.txt` (seed 4242, `n=120`).
- **Measured overlap (`data/MANIFEST.json:407-458`):** `0` identical normalized texts, `0` identical `(supplier.gstin, invoice.number)`, `0` shared GSTINs across all 10 split pairs [VERIFIED].
- **State-pair bug (`src/gen/generator.py:61,183-190`):** Because `("24","08")` and `("33","32")` are unsorted in `RESERVED_STATE_PAIRS` while `pair` at line 183 is sorted, those two pairs leak into `train_dev` (`18`), `train` (`61`), `dev` (`7`), and `prompt_dev` (`2`) (`docs/DATASET.md:56-62`). `scripts/export_sft.py:35,67` normalizes `HOLDOUT_STATE_PAIRS` and drops all `61` rows (`data/sft/train_extraction_pc.manifest.json:10-12`), keeping all three state pairs unseen in A4 SFT training [VERIFIED].
- **Template holdout asymmetry (`src/gen/render.py:70-71`, `data/MANIFEST.json:387-400`):** `hidden_test` applies `labset == "R"` (`p=0.6`, 357/600) and `linefmt == "R"` (`p=0.6`, 380/600) **independently**. Thus ~16% of `hidden_test` uses seen `E/T/H/S` + `A/B/C/D`, ~48% uses one `R`, and ~36% uses both `R+R` [INFERRED from `0.6*0.6`].
- **Independence (`tests/test_independence.py`):** AST checks verify `gen` never imports `gst_audit`/`verify`/`evaluation`, and `verify` never imports `gen` (`tests/test_independence.py:19-30`). However, both share `rules/rate_table.csv` (common-mode dependency, documented in `docs/DATASET.md:20`) [VERIFIED].
- **Prompt isolation:** `A3V2_SYSTEM` embeds `inv_pr3030000004` from `prompt_dev` (`src/evaluation/prompts.py:131`, verified by `tests/test_harness.py:90-93`); `SFT_SYSTEM` has no example (`tests/test_sft_export.py:43-49`) [VERIFIED].

### 3.2 Metrics & CI Soundness (`src/evaluation/metrics.py`)
1. **M1 (`metrics.py:50-76,138`):** Micro-averaged leaf exact match (`SequenceMatcher >= 0.85` for `name/address/description`, `abs <= 0.011` for floats). **Weakness:** `None == None` (`field_eq` line 52) makes ~50–60% of flattened fields trivially match when both output `null`, giving an inflated baseline (~0.933 for `A3v2` despite `0.258` M4); extra hallucinated lines beyond `gold` count only once via `lines.len` [VERIFIED].
2. **M3 (`metrics.py:128-133,140`):** **BUG:** Line 133 filters `gold_codes = [c for c in codes if code_tp[c] + code_fn[c] > 0]`. Any code with 0 gold occurrences and `>0` false positives (e.g., `GSTIN_STATE_MISMATCH`: 50 FPs in `A3v2`; `R46_MISSING_QTY_UNIT`: 28 FPs; `R46_MISSING_DESCRIPTION`: 13 FPs) has `F1 = 0.0` in `M3_per_code_f1` yet is **omitted** from `M3_code_macro_f1`! Recalculating across all 21 observed codes in `results/stage0/A3v2_gemma4_e2b/metrics.json:6-28` drops M3 from `0.556` to `0.371` (`7.7905 / 21`) [VERIFIED].
3. **M4 (`metrics.py:82-90,111,142`):** Exact match on `(verdict, set(codes), set(needs_review), set(out_of_scope))`. **Subtlety:** Strips `@line_index` (`metrics.py:83,89`), making it slightly looser on multi-line error attribution than `agree.py:18` [VERIFIED].
4. **M5 / M6 (`metrics.py:117-120,144-145`):** M5 (`PASS -> ISSUES_FOUND`) and M6 (`ISSUES_FOUND -> PASS`) are exact for those two transitions, but do not capture `PASS -> NEEDS_REVIEW/OUT_OF_SCOPE` (`5` items in `A3v2`, `results/stage0/diagnosis.json:12`) or `NEEDS_REVIEW -> ISSUES_FOUND` (`9` items, `diagnosis.json:7`) [VERIFIED].
5. **M8 Abstention (`metrics.py:121-123,148-149`):** **BUG:** Conflates `NEEDS_REVIEW` and `OUT_OF_SCOPE`, AND credits `EXTRACTION_INVALID` (which `run_headroom.py:108` sets to `NEEDS_REVIEW`) as a true positive when gold is `NEEDS_REVIEW` or `OUT_OF_SCOPE` [VERIFIED].
6. **Paired bootstrap CIs (`metrics.py:156-166`):** 2,000-resample paired percentile CI on binary item differences `{-1, 0, +1}`. Sound for aggregate `n=120` / `n=600` [VERIFIED], though `n=120` deviates from `phase2_5/06 §5` (`n=600` full dev) and leaves per-scenario slices (`n=4` to `n=15`) underpowered [VERIFIED].

### 3.3 Was A0 Overfit to Dev Templates?
**Yes — explicitly (`src/evaluation/rules_parser.py:3-4`).** `rules_parser.py` hardcodes:
- Exact 4-template label dictionary `LBL` (`lines 19-31`: e.g., `"Bill No / बिल सं."`, `"Maal bheja"`, `"From WH"`),
- Exact inverse of `noise.py:8` in `_OCR` (`line 34`),
- Exact header/totals regexes (`line 140` `From: ... / ...`, `line 165` `CGST X% Y SGST X% Z`, `lines 209-218` `Sub-total (...) ........`),
- Zero support for format `R` (`[1] HSN :: desc`, `quantity=10/NOS ; ...`, `CGST ... ; SGST ...`, `"Document Number"`, `"Registration No."`) (`src/gen/render.py:26-30,141-143`) [VERIFIED].

### 3.4 What a Sceptical Judge Will Attack & How to Pre-Empt Each Attack

| Sceptical Judge Attack | Underlying Vulnerability | How to Pre-Empt |
|---|---|---|
| *"Your hidden test is still from the same synthetic generator; maybe A4 just memorized your templates/lexicon."* | Shared `FIRM_A` (18), `ITEMS` (8 HSNs), `STREETS` (8), `BOILER` (5); 16% of `hidden_test` has neither `R` label nor `R` line format. | 1. Report the **strict `R+R` unseen-template slice** (`~36%` of `hidden_test`) separately.<br>2. Add **20–30 human-typed / real-layout anonymized invoices** (`research/phase3/02_GATE_AND_NEXT_STAGE.md:129`) as a clean OOD sanity set.<br>3. Add an **Adaptive Data (`expand` / `invent` / `localize`)** OOD slice or rephrased layout test. |
| *"AutoScientist reported 87 vs 13 win rate, so why do you need local eval?"* | AutoScientist evals derive from training data (`HANDOFF.md:102`). | State explicitly in model card & slides that we **reject** AutoScientist's internal win rate as evidence and use only local M4 on held-out `dev` + `hidden_test` + OOD set. |
| *"Your `A3v2` baseline only used 2B/5B models on `n=120` (`dev`), not a strong hosted frontier model or 4B base."* | `qwen3.5:4b` untuned base was never evaluated (`HANDOFF.md:129`); `n=120` has wide CIs. | Run **A4**, **A0**, **A3v2** on **full `dev` (`n=600`)** and **full `hidden_test` (`n=600`)**; run **untuned `Qwen/Qwen3.5-4B`** (on Kaggle GPU on `dev` only, or via Ollama if approved) AND a **hosted reference arm (`deepseek-v4-flash` / `qwen3.8-27b`) on `dev`** (`<1` credit) so "small fine-tuned model beats big/untuned model" is apples-to-apples! |
| *"Your `M3` macro-F1 ignores hallucinated codes, and `M8` rewards invalid JSON."* | `metrics.py:133` skips `gold=0` FP codes; `metrics.py:122` counts `EXTRACTION_INVALID` in `ABSTAIN`. | Fix both metric bugs (clearly versioned in `metrics.py`), recompute Stage-0 metrics transparently, and report `EXTRACTION_INVALID` separately from intentional abstention (`NEEDS_REVIEW`/`OUT_OF_SCOPE`). |
| *"Isn't your verifier circular with your generator?"* | Shared `rules/rate_table.csv` (`docs/DATASET.md:20`). | Highlight the **72 independent golden legal tests** (`tests/test_golden_*.py`, `test_rule46.py`) anchored to verbatim CBIC/Maharashtra notifications (`rules/sources/SHA256SUMS`), plus `tests/test_independence.py`. |

---

## 4. Dataset Quality Audit (Judging Criterion 2)

- **Strengths:**
  - **100% deterministic verifiable ground truth:** `agreement_rate == 1.0`, `0` quarantined across all 6,800 generated invoices (`data/MANIFEST.json`).
  - **Safety & privacy:** Fictional `'Q'` PAN marker + `FAKE0000000` IFSC + zero real taxpayer PII (`docs/DATASET.md:14-19`).
  - **Domain authenticity:** Encodes real Indian B2B GST nuances rarely seen in public datasets — Indian lakh/crore numbering (`1,24,156.00`), Hinglish Devanagari/transliterated headers (`H`), 5 Indian date formats, CGST s.14 6-way straddle logic + 4-working-day bank proviso, IGST s.10(1)(b) bill-to/ship-to override, and Rule 46 mandatory particulars [VERIFIED].
- **Weaknesses & Gaps:**
  1. **Zero meaningful Adaptive Data transformation so far:** `train_extraction_pc.jsonl` (`3,939` rows) only ran `Prompt Deduplication` (`40` credits), and AutoScientist trained on `Original prompt + Original completion` (`research/phase3/02_GATE_AND_NEXT_STAGE.md:6-10`). No `rephrase`, `expand`, `custom_evals`, or diversity metrics (DCScore / n-gram / embedding dedup) were run [VERIFIED].
  2. **Low lexical entropy:** Only 18×14 party names, 8 streets, 8 HSNs (17 descriptions), 5 invoice-number patterns, 5 boilerplate strings (`src/gen/generator.py:64-87,394`; `src/gen/noise.py:9-12`). Only 13 of 37 valid state codes appear (`generator.py:47-62`).
  3. **Missing real-world invoice noise/patterns:** All 7 non-4012 HSNs are 18% only; discounts are always 0 or exact 5% (`generator.py:402`); no tabular column headers (`Sl.No | Description | HSN | Qty | Rate | Tax`), no multi-page headers/footers, no percentage-format discounts (`5%`), no OCR line-merging across `Description` + `HSN` columns in `noise.py` [VERIFIED].
  4. **Zero human-typed or real anonymized invoices** for OOD validation (`docs/DATASET.md:23`) [VERIFIED].

### Concrete Zero-Money Improvements
1. **Generate a separate OOD "Wild-Layout" dev/test benchmark (`dev_wild`, FREE):** Write 25–40 hand-crafted / human-typed invoices (or realistic Tally/Zoho/Busy/ClearTax-style ASCII exports with unseen headers, column grids, `%` discounts, multi-line descriptions, mixed slabs, and real-world phrasing) — strictly disjoint from `generator.py` — to prove A4's advantage over `A0` on real formatting! (Can be done locally at $0).
2. **Compute & publish local dataset science metrics (`FREE`):** Add a script computing DCScore / distinct-n / exact & MinHash near-duplicate rates, scenario/verdict balance, and schema validity across `train` (`3,939` rows) and `dev`/`hidden_test` (`research/04_INVENT_DATASET_TECHNICAL_AUDIT.md:70-85`).
3. **Publish a rigorous Hugging Face + Kaggle Dataset Card (`FREE`):** Document `train` (`4,000`), `train_dev` (`1,000`), `dev` (`600`), `prompt_dev` (`100`) — **never `hidden_test`** — with full schema, legal provenance, known `08-24`/`32-33` erratum, and SFT export manifest.
4. *(If creating a v2 training run with approved credits later)*: Expand `generator.py` entity pools (100+ firm names, 36 states, table column headers, `%` discounts, more HSN slabs) and use Adaptive Data `prompt_rephrase` + `custom_evals` + `Visualize` to prove before/after dataset quality delta for C2 + C4.

---

## 5. Fine-Tuned Model Path (`A4`)

### 5.1 Review of `HANDOFF.md §7` Plan
- **Base model:** `Qwen/Qwen3.5-4B` at revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` (Apache-2.0, ~9.32 GB bf16) [VERIFIED in `HANDOFF.md:111`, `02_GATE_AND_NEXT_STAGE.md:14`].
- **Adapter:** `models/a4_adapter/` (`adapter_model.safetensors` sha256 `0fe29fd18c3bc5d1779f536213ba6eee7fc9bff8f8e8df8d61656b740801c995`; `adapter_config.json` sha256 `831c97c6837567421e2bf8e81139446903e5dfe93d0ece60c18180b41b5eb066`). Note `adapter_config.json:4` references private `togethercomputer/Qwen3.5-4B`, `r=48`, `lora_alpha=96`, targets `q/k/v/o/gate/up/down_proj`, and explicitly excludes all 260 `model.visual.*` modules (`adapter_config.json:8-260`) [VERIFIED].
- **Mac memory safety:** Local Mac has 16 GB RAM and ~17 GB free disk; loading 4B bf16 + merging caused ~5 GB swap and froze the Mac (`HANDOFF.md:75`). Merging on Kaggle CPU (~30 GB RAM) and quantizing to GGUF `Q4_K_M` (~2.7 GB, ~3.5 GB RAM in Ollama) keeps local inference well within Mac RAM/disk limits [VERIFIED].

### 5.2 `llama.cpp` Support for `Qwen3_5ForConditionalGeneration`
- **Architecture:** `models/a4_adapter/config.json:2-88` confirms `architectures: ["Qwen3_5ForConditionalGeneration"]`, `model_type: "qwen3_5"`, `text_config.model_type: "qwen3_5_text"`, 32 layers alternating 3× `linear_attention` + 1× `full_attention` (`full_attention_interval: 4`), `mrope_interleaved: true`, `mtp_num_hidden_layers: 1`, `vision_config` present [VERIFIED].
- **`llama.cpp` support:** Web search against `github.com/ggml-org/llama.cpp` confirms that `convert_hf_to_gguf.py` (via `conversion/qwen.py`) explicitly registers `Qwen3_5ForConditionalGeneration` alongside `Qwen3_5ForCausalLM` / `Qwen3_5TextModel` and maps it to `gguf.MODEL_ARCH.QWEN35` (integrated starting around PR `#19468`: `https://github.com/ggml-org/llama.cpp/pull/19468`, `https://github.com/ggml-org/llama.cpp/blob/master/convert_hf_to_gguf.py`) [VERIFIED].
- **Ollama support:** Ollama `0.40.16` already supports Qwen 3.5 GGUFs (`https://ollama.com/library/qwen3.5`) and `qwen3.5:2b` is already cached on this Mac (`docs/SETUP.md:10-11`) [VERIFIED].
- **Remaining practical caveats (must verify on Kaggle during conversion):**
  1. `Qwen3_5ForConditionalGeneration` includes `vision_config` (`model.visual.*`). When converting with `convert_hf_to_gguf.py --outtype f16` on `merged_dir`, verify whether `convert_hf_to_gguf.py` cleanly skips vision weights or requires `--mmproj` / text-only config extraction; also verify `llama-server` output on 2 **`train`** invoices (never `dev` or `hidden_test`!).
  2. Do **not** run `pip install -r llama.cpp/requirements.txt` after `transformers==5.16.1` / `peft==0.22.0` (`HANDOFF.md:163`), as it can downgrade `torch`/`transformers` [VERIFIED]. Install only missing `gguf` wheel if needed (`pip install --no-deps ./llama.cpp/gguf-py`).

### 5.3 Fallback Plan if GGUF Conversion or Local Ollama Fails
1. **Fallback A (Kaggle GPU evaluation on `dev` ONLY):** If `convert_hf_to_gguf.py` or `llama-quantize` fails on `Qwen3_5ForConditionalGeneration`, merge the LoRA in bf16 on a **free Kaggle T4/P100/2×T4 GPU notebook** and run `transformers` (or `vLLM` if supported, or 4-bit `bitsandbytes` NF4) inference **on `data/dev` ONLY** (never upload `data/hidden/`!). This immediately produces `A4` dev M4 (`n=600`) and base `Qwen/Qwen3.5-4B` dev M4 (`n=600`) for Criterion 1 at `$0`.
2. **Fallback B (4-bit `bitsandbytes` or MLX on local Mac for `hidden_test`):** If GGUF fails *and* you must run `hidden_test` strictly locally without uploading `hidden_test`, test Apple `mlx-lm` 4-bit quantized base + LoRA or `bitsandbytes` 4-bit (~2.5–3 GB), subject to explicit user approval and memory/disk check before running.

### 5.4 Training vs Inference Prompt Format Alignment
- **Training format (`scripts/export_sft.py:78`, `tests/test_sft_export.py:88-103`):**
  - Single user turn: `prompt = SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text` (`SFT@8e8d734a16eb`).
  - `models/a4_adapter/chat_template.jinja:84-86,144-148` renders a single user message with `add_generation_prompt=True, enable_thinking=False` as:
    ```
    <|im_start|>user
    {SFT_SYSTEM}

    INVOICE TEXT:
    {text}<|im_end|>
    <|im_start|>assistant
    <think>

    </think>

    ```
  - `eos_token` in `models/a4_adapter/tokenizer_config.json:9` is `<|im_end|>`.
- **Critical Modelfile & Ollama Integration Check:**
  - `src/app/service.py:59-60` already sends `messages = [{"role": "user", "content": prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text}]` with `"think": False, "format": "json"` (`service.py:64`).
  - **TRAP:** `src/evaluation/llm.py:18` sends `[{"role": "system", "content": system}, {"role": "user", "content": user}]`! When switching `A4` in `src/evaluation/run_headroom.py:126-135` from `hf_local` to Ollama (`gst-audit-a4:latest`), you MUST pass a **single user message** (`system` omitted or merged into `user` via a single-user-turn helper in `llm.py`) — NOT a `system` role message, because `train_extraction_pc.jsonl` had NO `system` role (`<|im_start|>system` was never seen during AutoScientist SFT)!
  - Furthermore, the Ollama `Modelfile` `TEMPLATE` must explicitly reproduce `<|im_start|>user\n...<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n` (avoiding Ollama's default system block injection) and set `PARAMETER stop "<|im_end|>"` and `PARAMETER temperature 0` [VERIFIED].

---

## 6. Code Quality, Bugs & Security Audit (Ranked by Severity)

| Sev | Category | Issue & Impact | Location |
|---|---|---|---|
| **HIGH** | Metric Bug | `M3_code_macro_f1` drops all codes with `gold == 0` and `FP > 0`, hiding hallucinated findings and inflating A3v2 M3 from `0.371` to `0.556`. | `src/evaluation/metrics.py:133,140` |
| **HIGH** | Metric Bug | `M8_abstention_*` merges `NEEDS_REVIEW` + `OUT_OF_SCOPE` and credits `EXTRACTION_INVALID` schema failures as abstention true positives. | `src/evaluation/metrics.py:121-123`<br>`src/evaluation/run_headroom.py:108` |
| **HIGH** | Legal Bug | `tos.receipt_date()` returns `book` when `bank is None`; if `book < C`, an unstated late bank credit (`>4` working days after `C`) would flip `P` after `C` under the s.14 proviso. | `src/gst_audit/tos.py:53-56` |
| **HIGH** | Legal Bug | `pos._party_state()` returns `None` if `state_code != gstin[:2]`, turning an extraction typo on printed state name into `SUPPLIER_LOCATION_UNDETERMINED` and skipping PoS, tax-type, and rate checks (50 times in `A3v2`). | `src/gst_audit/pos.py:42-43`<br>`src/gst_audit/engine.py:154-155` |
| **HIGH** | Generator Bug | Unsorted `("24","08")`, `("33","32")` in `RESERVED_STATE_PAIRS` leak those pairs into `train_dev`, `train`, `dev`, `prompt_dev` (mitigated in `export_sft.py`, not in `dev`). | `src/gen/generator.py:61,183-190` |
| **MED** | Legal / Logic Bug | `pos.place_of_supply()` triggers `s.10(1)(b)` third-person deeming whenever `ship != bill`, even if `ship_to.name == recipient.name` and `ship_to.gstin is None` (same legal entity -> `s.10(1)(a)`). | `src/gst_audit/pos.py:66-68` |
| **MED** | Logic Bug | `engine._rates()` overwrites `out = TimeOfSupply(...)` per line and passes only `near` change date to `receipt_date()`. | `src/gst_audit/engine.py:241-242,255` |
| **MED** | Legal / Guard Bug | `rates.guard_holds()` uses `"tractor" in d` (matches `"non-tractor"`) and forces `"Retreaded tyre"` (vehicle unstated) to 18% instead of `HSN_GUARD_FACT_MISSING`. | `src/gst_audit/rates.py:90-97` |
| **MED** | Legal Gap | `tos.working_day_after()` treats all Saturdays as non-working days; under RBI rules 1st/3rd/5th Saturdays are bank working days. | `src/gst_audit/tos.py:35` |
| **MED** | Logic Bug | `engine._arithmetic()` skips grand total check if `totals.taxable_total is None`; `sanitize()` drops `0.0` `other_charges`, omits `DEBIT_NOTE` from `ENUMS`, and doesn't zero-pad 1-digit `dispatch_state_code` / `declared_place_of_supply_state_code`. | `src/gst_audit/engine.py:193`<br>`src/evaluation/run_headroom.py:27,95,99,103` |
| **MED** | Security (`src/app`) | Binds safely to `127.0.0.1` (`scripts/run_app.sh:5`, `server.py:3`) and uses safe `textContent` (`index.html:113`), **but** lacks `TrustedHostMiddleware` / `Origin` check (exposed to localhost DNS-rebinding/CSRF from malicious browser tabs) and leaks raw exception details on HTTP 502 (`server.py:61`). | `src/app/server.py:23,60-61` |
| **MED** | UX / App Bug | `factsSection` omits `other_charges`, `supply_date`, `payment_*_date`, `dispatch_state_code`; `init()` lacks error handling; `server.info()` reloads `RateTable()` from disk every call; `service._model_extract()` pings `/api/tags` on every inference. | `src/app/static/index.html:120,206-234`<br>`src/app/server.py:38`<br>`src/app/service.py:57` |
| **LOW** | Dead / Legacy Code | `hf_local.py` & `smoke_a4.py` (Mac-freezing); unused `rcm_printed` (`generator.py:220`), `keep_grand` (`421`), no-op branches (`293`, `504`, `engine.py:100`, `rules_parser.py:154`), unused `activeSample` (`index.html:117`). | Multiple (see locations) |
| **LOW** | Duplication | Ollama HTTP call duplicated between `llm.py` and `service.py:64-70`; `diagnose_stage0.py:25-31` duplicates `run_headroom.py:148-153`; `conftest.py:36-48` duplicates `generator.py:421-438`. | Multiple |

---

## 7. Judging-Criteria Scorecard (Today: 2026-11-26)

| Criterion | Score (1–10) | Evidence Today | What Is Missing | Highest-Leverage Move |
|---|---|---|---|---|
| **1. Measurable improvement over baseline** | **3 / 10** | Strong deterministic engine (`1.0` agreement, 229 tests) and clean Stage-0 baseline (`A0=0.808` dev, `A3v2 gemma4:e2b=0.258`). **A4 has 0 measurements** (`HANDOFF.md:129`). | A4 M4 on `dev` (`n=600`) & `hidden_test` (`n=600`), strict `R+R` unseen-template slice, untuned `Qwen3.5-4B` baseline, hosted large-model reference, fixed `M3`/`M8` metrics. | **Measure A4 vs A0 vs untuned `Qwen3.5-4B` vs `deepseek-v4-flash` / `qwen3.8-27b`**, especially on heavy noise & `R+R` unseen layouts. |
| **2. Quality & originality of adapted dataset** | **5 / 10** | Original Indian GST domain + legal provenance + `1.0` verifiable truth + Hinglish/Indian numbering. Only `Prompt Deduplication` (`40` credits) run; AutoScientist trained on `Original` columns (`02_GATE_AND_NEXT_STAGE.md:6-10`). | Real Adaptive Data transformation (rephrase/expand/eval), dataset quality metrics (DCScore, near-dup, class balance), larger entity/layout diversity, human-typed OOD test set, dataset card. | **Publish dataset card + science metrics**, create `dev_wild` human-typed OOD set, and run **Adaptive Data `custom_evals` / `adapt`** if doing a v2 ablation run. |
| **3. Real-world applicability & impact** | **7 / 10** | Clear SME/CA compliance pain point, local privacy-preserving FastAPI app (`127.0.0.1`), plain-language explanations + rupee impact (`explain.py`), honest `UNASSESSED` & `NEEDS_REVIEW` abstention. | A4 actually working inside the local app (`gst-audit-a4:latest`), handling real-world pasted invoices (column headers, `%` discounts, noisy scans), demo video / PDF upload or OCR story. | **Wire quantized A4 into the local app**, show live speed/cost (`~3.5 GB` local RAM, `₹0/invoice`) vs cloud API, and record a crisp 2-min demo. |
| **4. Use of Adaptive Data, AutoScientist & Visualize** | **4 / 10** | AutoScientist used (`738c1546...`, 215 steps, loss `0.0010`); Adaptive Data used minimally (`Prompt Deduplication`, 40 cr, quality score 9/10). **Visualize = 0% used.** | **Visualize** (zero usage/screenshots), meaningful **Adaptive Data** (`rephrase`/`expand`/`custom_evals` with measured before/after effect), pipeline diagram linking all 3 tools to a measurable gain. | **Use Visualize immediately** on the uploaded dataset (`b5d766bd...`) for coverage/error analysis (screenshots + findings) + run **`custom_evals`** / **Adaptive Data** ablation. |
| **5. Open release quality (Kaggle + HF)** | **3 / 10** | Repo is well-structured, reproducible (`MANIFEST.json`, `SETUP.md`, `RULE_SOURCES.md`), 229 tests pass. Nothing is published on Kaggle or HF yet (`models/a4_adapter/README.md` is an empty PEFT template). | Merged weights + GGUF + adapter on **both HF and Kaggle**; complete model card & dataset card; reproducible Kaggle eval notebook; demo video; clean `README`. | **Publish model (merged + GGUF + adapter) + dataset (never `hidden_test`!) + runnable Kaggle eval notebook** on both HF and Kaggle by 14 Dec. |

### Documented Cost Estimates for Unused Adaption Tools (Criterion 4)
From `research/03_ADAPTIVE_DATA_DEEP_DIVE.md`, `research/08_GRANTS_AND_CREDIT_ECONOMICS.md`, and `research/phase2_5/09_ADAPTION_INTEGRATION_AND_CREDIT_PLAN.md` (current balance: **~2,510 credits**):
1. **Visualize** (NOT YET USED): **UNKNOWN** cost (UI-only Beta feature; no pricing published in docs; zero API/SDK mentions — `research/phase1_5/05_VISUALIZE_FORENSIC_AUDIT.md:23-26`). *Must be inspected read-only in the Adaption UI before running anything.*
2. **Adaptive Data — `expand` inside `adapt`** (NOT YET USED): **1 credit per 100 rows**, rounded up per block (`research/03_ADAPTIVE_DATA_DEEP_DIVE.md:38` — the **only** explicit unit price in Adaptive Data docs). Example: `500` similar/domain/general rows = **5 credits** (`VERIFIED`).
3. **Adaptive Data — `adapt` (`prompt_rephrase`, `blueprint`, `reasoning_traces`) / `invent` / `augment` / `translate` / `custom_evals`** (NOT YET USED): **UNKNOWN** unit prices — exact quotes are free via `estimate=True` (`research/08_GRANTS_AND_CREDIT_ECONOMICS.md:32-38`). Note `Prompt Deduplication` on `3,939` rows cost **40 credits** (`02_GATE_AND_NEXT_STAGE.md:6`).
4. **Responses API (hosted inference)** (NOT YET USED): **VERIFIED** published prices per 1M input / output tokens (`research/08_GRANTS_AND_CREDIT_ECONOMICS.md:41`; `HANDOFF.md:103`):
   - `deepseek-v4-flash`: **$0.045 / $0.14** per 1M tokens (1 credit = $1).
   - `gemma-4-31b-it`: **$0.09 / $0.34** per 1M tokens.
   - `qwen3.5-397b`: **$0.55 / $3.50** per 1M tokens.
   - `qwen3.8-27b`: price **UNKNOWN** in local research ledger (check `docs.adaptionlabs.ai/inference-stacks/models/` or API `/models` before quoting).

---

## 8. Weekly Giveaway Analysis

- **Schedule & Prizes (`research/01_COMPETITION_FORENSICS.md:40-43,52-54`):**
  - **Week 1:** 23–28 Nov (winner Sat 28 Nov) — Logitech MX Keypad
  - **Week 2:** 29 Nov–5 Dec (winner Sat 5 Dec) — Logitech MX Master 4
  - **Week 3:** 6–12 Dec (winner Sat 12 Dec) — Marshall speaker
  - Requires top usage in window **plus** a LinkedIn post tagging Adaption and HackCulture.
- **Metric Conflict:** Event guidelines say *"Number of tokens utilised"* while Prizes/FAQ say *"top Adaption credit usage"* — **CONFLICTING / UNRESOLVED** (`research/01_COMPETITION_FORENSICS.md:83`, `research/phase2/02_ADAPTION_TOKEN_AND_CREDIT_AUDIT.md:31-36`).

### Project-Useful Ways to Generate Usage (Do NOT Execute Without Approval + Organizer Clarification)

| Activity | Value to Main Entry (C1–C4) | Est. Token Volume (dev only, `n=600`) | Documented Credit Cost |
|---|---|---|---|
| **1. Hosted reference arm on `dev` (`n=600`) via `deepseek-v4-flash`** | **High (C1):** Proves whether a strong hosted model solves `A3v2` extraction without SFT (`~1.0k` in + `0.7k` out / row per `02_GATE_AND_NEXT_STAGE.md:125`). | ~0.6M in + ~0.42M out = **~1.02M tokens** | `0.6 × 0.045 + 0.42 × 0.14` = **~0.086 credits** (VERIFIED price arithmetic) |
| **2. Hosted reference arms on `dev` (`n=600`): `gemma-4-31b-it` + `qwen3.5-397b`** | **High (C1):** Establishes mid & frontier upper bounds vs 4B local A4 ("small beats/matches big" story). | ~1.02M tokens each (**~2.04M tokens** total) | `gemma-4-31b-it`: **~0.20 credits**<br>`qwen3.5-397b`: **~1.80 credits** (VERIFIED price arithmetic) |
| **3. Multi-seed / prompt-ablation (`A1`, `A2`, `A3v2`) on `dev` with `deepseek-v4-flash`** | **Med–High (C1):** Gives full `dev` end-to-end vs extraction breakdown for a hosted model. | ~3M tokens | **~0.25 credits** |
| **4. Adaptive Data (`adapt` w/ `prompt_rephrase` + `expand=500` + `custom_evals`) on `train`** | **High (C2 & C4):** Produces a genuinely *adapted* dataset + rubric score improvement + ablation (v1 raw vs v2 adapted). | Platform-billed (tokens not disclosed) | `expand` = **5 credits** (`500` rows); `rephrase` + `custom_evals` = **UNKNOWN** (quote free via `estimate=True`; likely ~40–150 cr based on dedup=40 cr — INFERRED) |
| **5. Visualize inspection & chart creation on `b5d766bd...` + adapted dataset** | **Critical (C4):** Directly satisfies named Criterion 4 tool. | N/A | **UNKNOWN** (check UI before running) |

**Strategic conclusion:** Do not burn credits blindly for Week 1 (ends 28 Nov). Ask at Discord/HackCulture whether weekly usage = LLM tokens or credits, and run only **project-advancing** operations (hosted `dev` reference arms + Visualize + Adaptive Data ablation).

---

## 9. Plan to Win (26 Nov → 17 Dec + 19 Dec Presentation)

### Phase A: Measure A4 & Fix Evaluation Integrity (27 Nov – 30 Nov)
1. **[NEEDS MY ACTION + FREE]** Upload `models/a4_adapter/` (`adapter_model.safetensors`, `adapter_config.json`, tokenizer files — **verify sha256**, private Kaggle dataset).
2. **[FREE]** Write `scripts/make_kaggle_merge_notebook.py` → `kaggle/a4_merge_quantize.ipynb`: merges LoRA into `Qwen/Qwen3.5-4B` (`851bf6e8...`) on Kaggle CPU, sanity-checks on 2 **`train`** invoices, converts with `llama.cpp/convert_hf_to_gguf.py --outtype f16`, quantizes to `Q4_K_M`, tests `llama-server`, writes `a4_gguf_manifest.json`. *(Fallback: if GGUF fails, run bf16/4-bit eval on Kaggle GPU on **`dev` only**).*
3. **[NEEDS MY ACTION]** Run the Kaggle notebook, download `gst-audit-a4-q4_k_m.gguf` (~2.7 GB) after confirming local disk has ≥ 7 GB free (leaving ≥ 4 GB free).
4. **[FREE]** Write `Modelfile` + `scripts/import_a4_ollama.sh` (verify `<|im_start|>user\n...<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n` template match!), update `src/evaluation/llm.py` (`single-user-turn` support + `gst-audit-a4:latest`) and `src/evaluation/run_headroom.py` (switch A4 to Ollama, retire `hf_local.py` & `smoke_a4.py` with approval).
5. **[FREE]** Fix engine & metric bugs identified in §§2, 3, 6 (`M3_code_macro_f1`, `M8` separation of `EXTRACTION_INVALID`, `engine._rates` multi-line `TimeOfSupply`, `tos.receipt_date` missing bank date, `pos.ship_differs`, `rates.guard_holds`, `app` `TrustedHostMiddleware` + date/charges display) + add regression tests.
6. **[FREE]** Run **Stage 1 Evaluation**: `A0`, `A3v2` (`gemma4:e2b`), and `A4` (`gst-audit-a4:latest`) on **full `dev` (`n=600`)**, then **once** on **local `hidden_test` (`n=600`)**, reporting:
   - Overall M4, strict `R+R` unseen-template slice (`n≈215`), heavy-noise slice (`M9`), `EXTRACTION_INVALID` rate, and 95% paired bootstrap CIs vs `A0` and `A3v2`.

### Phase B: Close C1/C2/C4 Gaps & Hosted Baselines (1 Dec – 8 Dec)
7. **[NEEDS MY ACTION]** Attend **AMA 1 (3 Dec 18:00 IST)** and ask organizers: criteria weights, weekly metric (tokens vs credits), dataset publication requirement, Visualize evidence expectations, and 19 Dec presentation format.
8. **[NEEDS CREDITS — Quote ~2.1 credits]** Run hosted reference arms (`deepseek-v4-flash` ~0.09 cr, `gemma-4-31b-it` ~0.20 cr, `qwen3.5-397b` ~1.80 cr) on **`dev` (`n=600`) ONLY** (never `hidden_test`) to prove small local A4 vs frontier cloud models (also maximizes Week 2 token usage if tokens count).
9. **[NEEDS MY ACTION + FREE/UNKNOWN CREDITS]** Open **Visualize** on `b5d766bd...`: verify credit cost (if any) before running; generate distribution/coverage charts + export screenshots.
10. **[NEEDS CREDITS — Quote first via `estimate=True`]** Decide based on A4's `dev` / `hidden_test` `R+R` score:
    - If `A4` already crushes `A0` on `R+R` and heavy noise (>0.85 M4): run **`custom_evals`** + targeted **Adaptive Data** (`rephrase` + `expand`) ablation (`v2` vs `v1` on `dev`) to cement C2 & C4 while keeping ≥ 1,500 credits reserve.
    - If `A4` underperforms on unseen `R+R` templates or `%` discounts/column headers: build a richer `train_v2` (more lexical diversity, table headers, `%` discounts + Adaptive Data `prompt_rephrase`/`expand`), run a second **AutoScientist** training (quote first; check if free-month voucher still covers it!), and re-evaluate cleanly on `hidden_test`.
11. **[FREE]** Build **`dev_wild`** (`25–40` human-typed / real-layout anonymized invoices) and score `A0`, `A4`, and hosted baseline to defeat "synthetic-only" criticism.
12. **[FREE]** Wire verified `gst-audit-a4:latest` into `src/app/` and test end-to-end in the local UI.

### Phase C: Open Release & Submission (9 Dec – 16 Dec; target submit by 15 Dec)
13. **[FREE]** Compute dataset science metrics (DCScore, near-dup rate, class/scenario balance) and write `MODEL_CARD.md` + `DATASET_CARD.md` + comprehensive `README.md` with honest threats-to-validity.
14. **[NEEDS MY ACTION]** Publish open weights (merged `bf16`/`fp16` + `Q4_K_M` GGUF + LoRA adapter) and adapted dataset (**`train`/`train_dev`/`dev` ONLY — NEVER `data/hidden/`**) to **both Hugging Face and Kaggle**, plus a runnable Kaggle reproducibility notebook (evaluates on `dev` + `dev_wild`).
15. **[NEEDS MY ACTION]** Record a 2–3 minute demo video (local app catching real GST errors + rupee impact + `A4` vs `A0` on noisy/unseen invoice).
16. **[NEEDS MY ACTION]** Submit on HackCulture by **15 Dec** (48h before the 17 Dec 23:59 IST deadline, since submissions are immutable). Attend **AMA 2 (16 Dec 18:00 IST)**.

### Phase D: 19 Dec Live Finalist Presentation Outline (11:00–18:00 IST)
1. **Hook (30s):** Every Indian SME/CA faces GST ITC disallowance (`Rule 46`, wrong tax head under `IGST s.10(1)(b)`, rate-transition penalties under `CGST s.14`). Sending raw invoices to cloud LLMs leaks sensitive B2B financial data and still hallucinates legal rules (`A1/A2 M4 = 0.01–0.02`).
2. **Core Thesis (45s):** *"Code decides the law; the fine-tuned 4B model only reads."* Show the neuro-symbolic split (`A4` extractor → verified `0.2.0` legal engine citing verbatim CBIC notifications + 72 golden legal tests).
3. **Platform Loop (60s):** Show how **Adaptive Data + Visualize + AutoScientist** closed the extraction gap — Visualize insight → data improvement → AutoScientist Qwen3.5-4B LoRA (`r=48`) → `Q4_K_M` running in 3.5 GB RAM on a 16 GB laptop.
4. **Honest Benchmarks (60s):** Present `A0` (regex) vs `A2` (prompted) vs `A3v2` (untuned) vs `A4` (fine-tuned) vs hosted frontier on **held-out `hidden_test`**, **unseen `R+R` layouts**, **heavy OCR noise**, and **`dev_wild`**, with 95% CIs and failure cases.
5. **Live Demo (90s):** Paste a messy noisy unseen-layout invoice (e.g. `4012` retreaded tractor tyre straddling `1 Nov 2026` or bill-to/ship-to `s.10(1)(b)`), run `gst-audit-a4:latest` in the local `127.0.0.1:8765` app, show instant rule citations, rupee impact, and privacy (`0` bytes leaving the machine).

---

## Questions for the User

1. **Kaggle upload approval:** Ready for me to draft `kaggle/a4_merge_quantize.ipynb` (and generator script) so you can upload `models/a4_adapter/` as a private Kaggle dataset?
2. **Local disk / Ollama check:** Can you confirm current free disk space and whether `gemma4:e2b` (7.16 GB) should stay cached in Ollama for Stage-1 `dev` (`n=600`) comparison before pulling/importing `gst-audit-a4:latest` (~2.7 GB)?
3. **Legacy code retirement:** Should we plan to remove `src/evaluation/hf_local.py` and `scripts/smoke_a4.py` once the Kaggle GGUF + Ollama path is verified?
4. **Hosted reference arm budget:** Once you approve, do you want quotes/approval for running `deepseek-v4-flash` (~0.09 cr), `gemma-4-31b-it` (~0.20 cr), and/or `qwen3.5-397b` (~1.80 cr) on `data/dev` (`n=600`)?
5. **Weekly giveaway & Visualize:** Can you check the Adaption UI read-only for Visualize (whether opening `b5d766bd...` shows any credit charge) and ask HackCulture/Discord whether the weekly giveaway tracks **tokens** or **credits**?
6. **Bug fixes before Stage 1:** Do you want me to fix the `M3` / `M8` metric bugs and the `src/gst_audit/` legal/logic bugs (e.g., `tos.py` missing bank date, `engine.py` multi-line ToS, `pos.py` `s.10(1)(b)` same-entity check, `rates.py` `"non-tractor"` guard) *before* running Stage-1 evaluation (note: fixing engine bugs would require re-running `verify` + `agree` on existing splits)?
