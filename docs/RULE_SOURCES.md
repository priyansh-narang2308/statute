# Rule sources

Not legal advice. The engine encodes a **narrow subset** of the law, chosen deliberately. Anything
outside that subset abstains (`NEEDS_REVIEW` / `OUT_OF_SCOPE`).

## Statute provisions encoded
These were read verbatim on official government pages on 23 Nov 2026. The ledger is in
`research/phase2_5/01_CURRENT_GST_LAW_AND_NOTIFICATION_MATRIX.md` and `13_SOURCE_LEDGER.md`.

| Ref | Provision | Encoded in | Golden tests |
|---|---|---|---|
| CGST s.12(2) | Time of supply of goods; payment = earlier of books entry and bank credit | `tos.receipt_date`, `tos.decide` (no-change case) | `test_golden_s14.py` |
| CGST s.14 (a)(i)–(iii), (b)(i)–(iii), Explanation, proviso | Rate-change time of supply; bank credit more than 4 working days after the change → bank date | `tos.py` | `test_golden_s14.py` (6 cases + 2 s.12 cases + proviso) |
| IGST s.7(1), 7(5) | Inter-State; SEZ is always inter-State (SEZ → OUT_OF_SCOPE in v1) | `pos.py` | `test_golden_pos.py`, `test_rule46.py` |
| IGST s.8(1) | Intra-State | `pos.py` | `test_golden_pos.py` |
| IGST s.10(1)(b) then (a), (c) | Bill-to/ship-to deeming rule is tested first; then movement termination; then no movement | `pos.py` | `test_golden_pos.py` |
| CGST Rules r.46 (a)–(s) | Mandatory particulars; (p) RCM flag = ERROR. Unassessed particulars are listed on every audit. | `engine._rule46`, `engine.UNASSESSED` | `test_rule46.py` |
| CGST s.15(3)(a) | Only discounts shown on the invoice are supported; other value components → NEEDS_REVIEW | `engine._arithmetic`, `engine._other_charges` | `test_arithmetic.py` |

**Interpretation choice (documented, not settled law):** for the s.14 proviso, working days are
counted from the day after the change date. With no holiday calendar configured, a bank credit
within 7 calendar days after the earliest possible 4th working day returns
`BANK_CREDIT_PROVISO_UNRESOLVED`.

## Rate notifications (files in `rules/sources/`, SHA-256 in `SHA256SUMS`)
| File | What it is | Provenance | Used for |
|---|---|---|---|
| `n09_2025_CTR.pdf` | 9/2025-Central Tax (Rate), 17 Sep 2025 (G.S.R. 641(E)), effective 22 Sep 2025 | **Official, CBIC Tax Information Portal** (taxinformation.cbic.gov.in), downloaded 24 Nov 2026, 552,779 bytes | CGST column of the 9/2025 rows (Sch. II, 9%) |
| `n09_2025_CTR_corr.pdf` | Corrigendum to 9/2025-CT(R), 18 Sep 2025 | Official, CBIC Tax Information Portal, 124,667 bytes | Read: it only re-letters a sub-list on Gazette page 88 ("b."–"i." → "a."–"h."). No effect on the chosen rows. |
| `mgst_9_2025_SR.pdf` | 9/2025-State Tax (Rate), Maharashtra Gazette | Official (mahagst.gov.in) | SGST column of the 9/2025 rows |
| `n09_2025_ITR.pdf` | 9/2025-Integrated Tax (Rate), as amended | **Third-party-hosted copy** | IGST column |
| `notfctn_02_CTR_En-1.pdf`, `notfctn_02_ITR_En-1.pdf` | 02/2026-CT(R) and IT(R), 27 Oct 2026, effective 1 Nov 2026 | CBIC-format copies | 4012 split: Sch I S.No.272A "Retreaded tractor tyres" at 5%; Sch II S.No.138 substituted to exclude them (stays 18%) |
| `n01_2026_CTR.pdf` | 01/2026-CT(R) | copy | Read to confirm it touches only heading 2202 (no effect on the chosen rows) |
| `CBIC-No.-19-2025-Central-Tax-Rate.pdf` | 19/2025-CT(R) (tobacco) | CBIC | Read to confirm no effect on the chosen rows |

Text extracts with line numbers (`pdftotext -layout`): `ctr.txt`, `ctr_corr.txt`, `mgst.txt`, `itr.txt`, `n01.txt`, `n19.txt`. Each row in
`rules/rate_table.csv` cites its schedule serial number and the extract line, e.g.
`ctr.txt:1285; mgst.txt:1599; itr.txt:1709`.

## Known gaps (why some rows are not LIVE)
- ~~CGST text of 9/2025-CT(R) not read directly~~ **Resolved 24 Nov 2026.** All seven 9/2025 rows were checked against the official CBIC text. Each HSN appears only in Schedule II (9%), under the same S.No. as in the SGST and IGST notifications. The corrigendum does not touch these rows. The IGST copy is still third-party-hosted, but its rates now agree with two official sources (CGST + SGST: 9 + 9 = 18).
- **10/2025 (exemptions), the UTGST rate notification and the pre-22-Sep-2025 regime (1/2017) were not read.**
  - The corresponding situations abstain:
    - `UTGST_RATES_NOT_VERIFIED`
    - `RATE_VERSION_UNVERIFIED`
    - `HSN_NOT_IN_VERIFIED_TABLE`
  - The rows 4011 (multiple competing entries) and 3101 (exemption interplay) are `UNVERIFIED_GUARDED`.
    They are never loaded.
- GSTIN checksum algorithm: secondary sources, cross-checked against a public documentation
  sample. It is not an official GSTN specification.
