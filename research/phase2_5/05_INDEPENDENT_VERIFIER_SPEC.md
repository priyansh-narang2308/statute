# 05 — Independent Verifier / Engine Spec

The **engine** is the deterministic audit used in the product. The **verifier** is the same engine run on the generator's clean sidecar to label data. It is one codebase, written independently of the generator (04 §2).

## 1. Inputs and outputs
- Input: an `extraction.v1` object (from the model, or from the clean sidecar) plus `config` (`fictional_mode`, `rounding_tolerance_inr=1.00`, `confidence_floor=0.6`, `holiday_calendar`, `turnover_class=null`).
- Output: `audit_output.v1`.

## 2. Pipeline (in order; each stage can short-circuit)

```mermaid
flowchart TD
  S0[Schema validate] -->|fail| NR0[NEEDS_REVIEW MODEL_OUTPUT_INVALID]
  S0 --> S1{doc_type == TAX_INVOICE\nand scope_flags empty?}
  S1 -- no --> OOS[OUT_OF_SCOPE]
  S1 -- yes --> S2{Any field conf < floor\nor ambiguities?}
  S2 -- yes --> mark1[add LOW_CONFIDENCE / AMBIGUITY reasons]
  S2 --> S3[Rule 46 presence]
  mark1 --> S3
  S3 --> S4[GSTIN structure, checksum, state-prefix vs declared state]
  S4 --> S5[Arithmetic: lines, totals, tax amounts, round-off]
  S5 --> S6[Place of supply → tax type]
  S6 --> S7[s.14 / s.12 time of supply → rate version]
  S7 --> S8[HSN lookup in versioned table → expected rate]
  S8 --> S9[Compare declared vs expected]
  S9 --> V[Verdict]
```

## 3. Check catalogue

| Code | Check | Rule ref | Severity | Test cases (min) |
|---|---|---|---|---|
| R46_* (12 codes) | Presence of each v1 Rule 46 particular (01 §2) | r.46(a)…(p) | ERROR (RCM flag: WARN) | 1 positive + 1 negative each |
| R46_INVOICE_NO_INVALID | len ≤ 16, charset `[A-Za-z0-9/-]` | r.46(b) | ERROR | 17-char; `#` char; valid |
| GSTIN_STRUCTURE_INVALID | `^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$`, state code in list | GSTIN format (CBIC/GSTN spec; secondary) | ERROR | 6 |
| GSTIN_CHECKSUM_INVALID | Mod-36 weighted checksum on the first 14 chars | same | ERROR | 4 |
| GSTIN_STATE_MISMATCH | GSTIN prefix ≠ declared party state | consistency | WARN | 2 |
| LINE_ARITHMETIC_ERROR | \|qty×price − discount − taxable\| > tol | r.46(i)(j)(k) | ERROR | 4 |
| TAX_AMOUNT_ERROR | \|taxable×rate − amount\| > tol | r.46(m) | ERROR | 4 |
| TOTAL_ARITHMETIC_ERROR | Sum of lines vs totals; grand = taxable + taxes ± round-off (round-off ≤ ₹1) | r.46(j) | ERROR | 4 |
| CGST_SGST_UNEQUAL | CGST rate ≠ SGST rate or amounts differ > tol | IGST s.8 + rate split | ERROR | 2 |
| WRONG_TAX_TYPE | Expected intra/inter (from place of supply vs supplier state) ≠ declared | IGST ss.7, 8, 10(1) | ERROR | 6 (incl. bill-to/ship-to) |
| RATE_MISMATCH_FOR_HSN_AND_DATE | Declared rate ≠ table rate for (HSN, rate version) | 9/2025-CT(R) + amendments, s.14 | ERROR | T14-1…7 + 10 HSN rows |
| AMOUNT_IN_WORDS_INCONSISTENT | Parsed words ≠ grand total | **not Rule 46**: consistency only | INFO | 2 |

## 4. Place-of-supply algorithm (goods, v1)

```
if scope_flags ∩ {SEZ, EXPORT, IMPORT}: OUT_OF_SCOPE
pos = delivery_state_code                          # s.10(1)(a): where movement terminates
if pos is null and place_of_supply_state_code: pos = place_of_supply_state_code  # declared on invoice (r.46(n))
if ambiguity BILL_TO_SHIP_TO_DIFFER and the third-party direction is unknown: NEEDS_REVIEW PLACE_OF_SUPPLY_UNDETERMINED  # s.10(1)(b)
if pos is null: NEEDS_REVIEW PLACE_OF_SUPPLY_UNDETERMINED
tax_type = INTRA if pos == supplier.state_code else INTER          # s.7(1), s.8(1)
UT without legislature → CGST+UTGST (state-code list marks UTs)
```

## 5. Rate lookup
- Table file: `rules/rate_table.csv` with columns `hsn_prefix, guard, cgst_rate, igst_rate, valid_from, valid_to, notification, serial_no, schedule, verified_by, verified_on`.
- Longest-prefix match on HSN. Several rows, or a non-empty guard, without a matching extracted guard fact → `NEEDS_REVIEW HSN_GUARD_FACT_MISSING`.
- **v1 table size: 30–60 verified rows,** chosen from common B2B goods: fasteners, packaging, stationery, auto parts, fertiliser, tyres, cement and similar. **Every row must reach PRIMARY-VERBATIM** (gazette PDF opened) before being marked `verified_by`.

## 6. Engine test plan
- ≥ 1 test per check × (positive, negative, edge), plus T14-1…7 and the 60 golden cases (04 §5). This gives about 150 unit tests.
- **Property tests:** any clean generated invoice → no ERROR. Injecting exactly one defect → exactly that code fires.
- **Mutation testing** on the arithmetic module: flip operators and tolerances; the tests must catch ≥ 95% of mutants.
- **Rule traceability report:** a generated table of check → rule_ref → test IDs, shipped in the repo.
