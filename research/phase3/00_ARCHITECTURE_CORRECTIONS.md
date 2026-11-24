# Phase 3 · 00 — Architecture corrections (A–J) and schema v2

Date: 23 Nov 2026. Phase 2.5 files are unchanged (historical).
- New schemas: `docs/schemas/extraction.v2.schema.json` and `audit_output.v2.schema.json`, generated from `src/gst_audit/models.py`.
- They supersede `research/phase2_5/schemas/*.v1`.

| ID | Issue | Resolution in code | Where |
|---|---|---|---|
| A | Place of supply was taken from the invoice | Computed from facts (supplier registration, bill-to, ship-to, movement). The declared value is only compared, and a mismatch gives `POS_DECLARED_MISMATCH` (ERROR, IGST s.10 ref). | `pos.py`, `engine._declared_pos` |
| B | Supplier location and dispatch facts were missing | Added `movement.dispatch_state_code` and `movement.goods_movement`. The supplier location is its registration state (GSTIN prefix). Dispatch from a different State → `NEEDS_REVIEW DISPATCH_STATE_DIFFERS_FROM_REGISTRATION`. | `models.Movement`, `pos.py` |
| C | Bill-to/ship-to ordering | s.10(1)(b) (third-person direction, i.e. the bill-to party's PPoB) is tested **before** s.10(1)(a) movement termination, because (b) is a deeming override. Then (a), then (c) no-movement. | `pos.py` docstring + code |
| D | Payment evidence | `payment_book_date` and `payment_bank_credit_date` are separate fields. Receipt = the earlier of the two (s.14 Explanation). **Proviso:** a bank credit more than 4 working days after the change makes the bank date the receipt date. Without a holiday calendar, borderline credits → `BANK_CREDIT_PROVISO_UNRESOLVED`. Interpretation: working days are counted from the day after the change (documented). | `tos.receipt_date` |
| E | Reverse-charge flag severity | r.46(p) is a listed mandatory particular, so absence is now an **ERROR** (`R46_MISSING_RCM_FLAG`; it was WARN). RCM = yes → `OUT_OF_SCOPE`. | `engine._rule46` |
| F | Particulars v1 cannot assess | Every audit lists `unassessed_particulars`: r.46(b) FY uniqueness, (e)/(f), (q) signature, (r) QR/IRN, (s) declaration, the HSN digit-count proviso, and s.15 inclusions beyond line discounts | `engine.UNASSESSED` |
| G | Taxable-value conditions (CGST s.15) | v1 supports only `qty × price − line discount shown on the invoice` (s.15(3)(a)). Any freight, packing, insurance or other charge → `NEEDS_REVIEW TAXABLE_VALUE_COMPONENTS_UNSUPPORTED`. These raise s.15(2) inclusion and composite-supply questions that v1 does not decide. Post-supply discounts (s.15(3)(b), amended by the Finance Act 2026, not read) are out of scope. | `engine._other_charges` |
| H | Separate CGST / SGST / IGST / UTGST sources | `rate_table.csv` has separate `cgst_source`, `sgst_source` and `igst_source` columns. Intra-UT (UTGST) supplies → `NEEDS_REVIEW UTGST_RATES_NOT_VERIFIED` (the UTGST notification was not read). | `rules/rate_table.csv`, `pos.py` |
| I | No unverified rows in the live engine | `RateTable` loads `status == LIVE` only. 4011, 3101 and the pre-22-Sep-2025 regime are `UNVERIFIED*` and are never loaded. A possible time of supply before 22 Sep 2025 → `RATE_VERSION_UNVERIFIED`. | `rates.py` |
| J | Unsupported → abstain | Every unsupported branch returns NEEDS_REVIEW or OUT_OF_SCOPE (see the reason list in `docs/RULES.md`) | engine-wide |

## Rate rows: what was verified, and how
- **Sources read verbatim (PDF text extracted locally; SHA-256 in `rules/sources/SHA256SUMS`):**
  - 9/2025-State Tax (Rate), Maharashtra Government Gazette (official mahagst.gov.in copy). This is the SGST mirror of 9/2025-CT(R).
  - 9/2025-Integrated Tax (Rate), third-party-hosted copy incorporating later amendments.
  - 02/2026-CT(R) and 02/2026-IT(R), CBIC-format copies.
  - 01/2026-CT(R), copy: it amends only heading 2202 entries.
  - 19/2025-CT(R), copy: none of our headings appear in it.
- **CGST rows** for 9/2025 are **inferred** from the SGST and IGST mirrors (same S.No., same Schedule). The CGST notification PDF itself was not obtained. This is stated in each row. *(Update 24 Nov 2026: now verified against the official CBIC text; see `docs/RULE_SOURCES.md`.)*
- **Live rows (9):** 2523, 3208, 3917, 7318, 8481, 8544; 4012 (one row before 1 Nov 2026, two guarded rows from 1 Nov 2026).
- **Residual risk:**
  - The exemption notification 10/2025 was not read. A heading could have a conditional exemption entry, though none is expected for these industrial goods.
  - "Any Chapter" entries exist (e.g. S.No. 638 RCM promoter); they are out of scope.
- **Guard for 4012 from 1 Nov 2026:** deterministic description test. Both "retread" and "tractor" → S.No. 272A (5%). A positive non-tractor 4012 description → S.No. 138 (18%). Anything else → `HSN_GUARD_FACT_MISSING`.

## Assumptions the engine reports in its output (never silently)
- `DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS`: no separate delivery address is printed. Rule 46(o) requires one only when it differs from the place of supply.
- `UNSTATED_DATES_ASSUMED_WITHIN_60_DAYS_OF_INVOICE`: unstated supply and payment dates are enumerated only within ±60 days of the invoice date. Without this, any invoice could theoretically straddle 22 Sep 2025.

## Verdict precedence
1. OUT_OF_SCOPE (all findings suppressed).
2. ISSUES_FOUND (any ERROR).
3. NEEDS_REVIEW (any reason).
4. PASS_CHECKED_SUBSET.

Unchanged from Phase 2.5, except that reasons and findings can co-exist under ISSUES_FOUND.
