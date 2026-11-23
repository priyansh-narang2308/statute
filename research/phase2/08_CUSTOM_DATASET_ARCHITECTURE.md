# 08 — Custom Dataset Architecture

This file gives the full specification for **C01 (primary)** and summary specifications for C02 and C03.

**Status:**
- Design only.
- No data generated.
- No upload.

---

## C01 — "GST-Audit" dataset

### 1. Scope (v1)
- **In scope:**
  - B2B tax invoices for goods and common services
  - intra- vs inter-state supply
  - invoice dates from 1 Jul 2024 to 31 Dec 2026, spanning the 22 Sep 2025 rate change
  - Hindi/English bilingual labels
- **Out of scope:** complex place-of-supply rules for services (emitted as `NEEDS_REVIEW`).

### 2. Input/output schema

**Input (`prompt`):**
- An instruction, then the invoice text: a rendered layout, an OCR-noise variant, a table-as-text, or bilingual.
- An optional "audit date".

**Output (`completion`, strict JSON):**
```json
{
  "extracted": {"supplier_gstin": "...", "recipient_gstin": "...", "invoice_no": "...", "invoice_date": "YYYY-MM-DD",
                "place_of_supply_state_code": "..", "lines": [{"desc": "...", "hsn": "....", "qty": 0, "rate": 0.0, "taxable": 0.0, "gst_rate_pct": 18}],
                "tax_charged": {"igst": 0.0, "cgst": 0.0, "sgst": 0.0}, "total": 0.0, "amount_in_words": "..."},
  "supply_type": "INTRA_STATE | INTER_STATE | UNDETERMINABLE",
  "expected_tax": {"igst": 0.0, "cgst": 0.0, "sgst": 0.0},
  "findings": [{"code": "WRONG_TAX_TYPE", "field": "tax_charged", "severity": "error|warning", "evidence": "...", "rule_ref": "IGST Act s.7 / CGST Rule 46(...)"}],
  "verdict": "COMPLIANT | NON_COMPLIANT | NEEDS_REVIEW"
}
```

### 3. Label definition (finding codes, v1)

| Code | Definition (computed by the verifier) | Tier |
|---|---|---|
| MISSING_MANDATORY_FIELD | A field from the curated Rule 46 subset is absent (per field) | easy |
| GSTIN_FORMAT_INVALID | Fails the 15-character structure (2-digit state code 01–38 + PAN pattern + entity + 'Z' + check character) | easy |
| GSTIN_CHECKSUM_INVALID | Check character fails the published mod-36 algorithm. **Reported separately; may be excluded from the headline metric.** | hard |
| WRONG_TAX_TYPE | IGST used for intra-state supply, or CGST+SGST for inter-state supply | medium |
| CGST_SGST_SPLIT_ERROR | CGST ≠ SGST, or the pair ≠ rate × taxable | medium |
| LINE_ARITHMETIC_ERROR | qty × rate ≠ taxable (beyond ±₹1 tolerance) | medium |
| TOTAL_ARITHMETIC_ERROR | Sum of lines + tax ≠ total (beyond tolerance) | medium |
| RATE_MISMATCH | Rate ≠ the curated HSN rate applicable on the invoice date | hard |
| OUTDATED_RATE_REGIME | A pre-22-Sep-2025 rate is used on an invoice dated on or after 22 Sep 2025, or the reverse | hard |
| AMOUNT_IN_WORDS_MISMATCH | Words ≠ total (Indian numbering: lakh/crore) | hard |
| DATE_INVALID | Impossible date, or a future date relative to the audit date | easy |
| DUPLICATE_LINE | An identical line appears twice (warning) | easy |
| (none) | Clean invoice: `findings: []`, `COMPLIANT` | — |

### 4. Distributions (targets for 10k training rows; dev and test mirror them)

| Dimension | Distribution |
|---|---|
| Error count | 0 errors 35% · 1 error 35% · 2 errors 20% · 3+ errors 10% |
| Tier | Easy 30% · medium 40% · hard 30% (by the hardest finding) |
| Supply type | Intra 55% · inter 40% · undeterminable 5% |
| Date regime | Pre-22-Sep-2025 30% · within ±14 days of the change 15% · after 55% |
| Layout | Clean text 40% · OCR-noise 25% · table-as-text 20% · bilingual 15% |
| Lines per invoice | 1–3: 50% · 4–8: 40% · 9–20: 10% |
| **Adversarial** | 10%: values that look plausible but are wrong (e.g. GSTIN state code valid but mismatched; arithmetic off by ₹2; totals right while lines are wrong) |
| **Near-miss negatives** | 10%: unusual but **valid** invoices (rounding exactly at tolerance; SEZ zero-rated with IGST at 0 and a declared LUT) |

### 5. Provenance and construction pipeline
1. **Generator A** (self-authored Python): samples entities (Faker-IN, fictional), HSN items from a **curated table of about 150 HSN codes with official pre/post rates**, dates, quantities and prices. Builds a correct invoice, then injects errors from the taxonomy. Logs the ground truth.
2. **Renderer:** several layout templates, OCR-noise model, Hindi label variants.
3. **Invent (Adaption) — optional, approved:** generates realistic **business scenarios and item descriptions** (vocabulary only). Each row is checked: descriptions must match the sampled HSN category, or the row is rejected. This measures Invent's spec-adherence rate.
4. **Verifier B** (separate module, no imports from Generator A): parses the generator's structured sidecar and recomputes every finding independently from statute rules. **A row is kept only if B's findings = A's injection log.** Disagreements are logged as generator bugs.
5. **Completion writer:** deterministic JSON from B's output, plus short evidence strings, so labels never come from an LLM.
6. **Optional rationale layer:** Adapt with `reasoning_traces` / Blueprint for an explanation field. The output is re-verified (the JSON must be unchanged) and rejected otherwise. This is ablated (with vs without).

### 6. Rejection rules
- Verifier disagreement.
- JSON schema invalid.
- Invent description outside the HSN category (keyword and embedding check).
- Duplicate or near-duplicate (see below).
- Any real-looking PAN/GSTIN that validates against a real taxpayer. We cannot check this, so we **use reserved/fictional PAN patterns** (e.g. a fixed fictional 4th character plus fake names).

### 7. Deduplication
- Exact: SHA-256 of the normalised prompt.
- Near-duplicate: MinHash on character 5-grams (Jaccard > 0.85) **within and across splits**.
- Template-family capping: ≤15% of any split from one layout template.

### 8. Splits and contamination prevention

| Split | Size | Where it lives |
|---|---|---|
| train | ~10k (≥12k if DPO) | Uploaded to Adaption (synthetic, non-sensitive) |
| dev | 1,000 | Local; may be sent to hosted models for baselines |
| **hidden test** | **600 synthetic + ~60 hand-built realistic invoices** | **Local only.** Never uploaded, never sent to hosted APIs. Hashed and committed before training. |

- **Held-out generalisation slices in the test set:**
  - **unseen layout templates** (2 templates reserved for test only)
  - **unseen HSN codes** (20% reserved)
  - **unseen state pairs**
- This makes memorisation impossible to pass off as skill.
- The hand-built invoices are written by you or me in formats not produced by the generator.

---

## C02 summary (fallback)
- **Input:** a table (markdown) + a claim sentence.
- **Output:** JSON `{verdict: SUPPORTED|REFUTED|NEI, cells: [...], computation, stated_value, actual_value}`.
- **Source:** public-domain tables + programmatic claims (correct, perturbed, unverifiable).
- **Splits:** reserve unseen table sources for the test set.

## C03 summary (alternative)
- **Input:** a profile narrative in Hindi/English/Hinglish.
- **Output:** JSON `{attributes, eligible: [scheme_id], ineligible_with_reason, missing_info_questions}`.
- **Truth:** our rule encoding of N official schemes, each cross-checked against the official PDF by a second pass.
- **Splits:** reserve unseen schemes for the test set (transfer of the skill).
