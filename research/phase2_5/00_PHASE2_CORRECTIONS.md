# 00 — Phase 2 Corrections (red-team of our own work)

Date: 23 Nov 2026. The Phase 2 files in `research/phase2/` are **left unchanged** as the historical record. This file lists what was wrong or weak in them, and what replaces it.

Status legend:
- **WRONG**: a factual error.
- **WEAK**: an unsupported or over-broad claim.
- **INCONSISTENT**: two files disagree.
- **FIXED-IN**: the Phase 2.5 file that replaces it.

## A. Legal / regulatory errors

| # | Phase 2 claim | Problem | Correct position | FIXED-IN |
|---|---|---|---|---|
| A1 | GST facts came from news and blog sources (P9–P12, P14) | WEAK: no primary text was opened | CGST s.12, s.14, s.31; IGST ss.7, 8, 10; and Rule 46 were read **verbatim** from CBIC's Tax Information Portal. The 57th Council release was read on PIB. Notification texts remain secondary (see 01 §4). | 01, 13 |
| A2 | Finding `AMOUNT_IN_WORDS_MISMATCH` treated as a compliance error | **WRONG**: Rule 46(a)–(s) does **not** require the amount in words | Keep it only as an *internal-consistency* finding (severity INFO), never a Rule 46 breach | 05 |
| A3 | "The 22 Sep 2025 rate change" is decided by invoice date (`OUTDATED_RATE_REGIME`) | **WRONG**: CGST **s.14** fixes the time of supply from **three** dates (supply, invoice, payment), plus a bank-credit proviso | The rate is decided by s.14. If the payment date or supply date is missing, the result is **NEEDS_REVIEW**, not NON_COMPLIANT | 01 §3, 05 |
| A4 | The banner says a 12% rate on an invoice dated 05·10·2025 is wrong ("slab removed Sept 2025") | **WRONG as stated**: under s.14(a)(iii), goods supplied before 22 Sep with payment received before 22 Sep and invoiced on 5 Oct take the **old** rate (time of supply = payment date) | The banner's note is changed (see 12) | 12 |
| A5 | Place of supply treated as "buyer's GSTIN state" | **WRONG**: IGST **s.10(1)(a)** says that when goods move, it is where the movement **terminates for delivery**. s.10(1)(b) covers bill-to/ship-to on a third party's direction. SEZ is always inter-State (s.7(5)(b), s.8(1) proviso). | Place of supply needs a *delivery location*. If it is absent → NEEDS_REVIEW. SEZ is out of scope. | 01, 02 |
| A6 | Rate regime modelled as a single 22 Sep 2025 switch | WEAK: the rate table has since been amended. 19/2025-CT(R) (tobacco, effective 1 Feb 2026), 01/2026-CT(R) (Finance Act 2026 alignment, effective 1 May 2026, corrigendum 6 May 2026) and 02/2026-CT(R) (retreaded tractor tyres 18%→5%, effective 1 Nov 2026) all amend it | A **versioned** rate table with effective-from/to dates, keyed by notification and serial number | 01, 05 |
| A7 | 57th Council (8 Oct 2026) not considered | Gap | Its rate items were **notified** on 27 Oct 2026 (2/2026–10/2026-CT(R), effective 1 Nov 2026). Most process items (section 69 omission, ₹5 cr prosecution threshold, s.73/74 notice threshold) need **Act amendments** and are **not law** as of 23 Nov 2026, unless a Finance Act or Notification is found | 01 §5 |
| A8 | s.122 penalty "₹10,000 or tax amount" cited as the reason for the problem | WEAK: secondary source. The 57th Council also *recommends* changes to penalty provisions (s.125 general penalty ₹25k→₹10k), and that recommendation is not yet law | Do not cite penalty amounts in product or marketing copy | 12 |
| A9 | HSN on invoice "required" | Incomplete: Rule 46(g) requires an HSN, but the **number of digits** is set by notification under the Rule 46 proviso (by turnover class) | The digit count is a turnover-dependent rule. If turnover is unknown → NEEDS_REVIEW, not an error | 01, 05 |

## B. Product and ML errors

| # | Phase 2 claim | Problem | Correction | FIXED-IN |
|---|---|---|---|---|
| B1 | "Model audits the invoice end-to-end": it computes the expected tax, applies rules and gives a verdict | WEAK: arithmetic, the CGST/SGST split, rate lookup and the GSTIN checksum are **deterministic**. A model adds error and no value there. Judges with ML literacy will see this. | **Hybrid:** the model does extraction, normalisation, fact-sufficiency and abstention. A deterministic engine does every check. The end-to-end model is kept only as a **comparison arm**. | 03 |
| B2 | "The model learns post-2025 rates" | **Anti-pattern**: memorising a rate table that changes 3+ times a year means the weights go stale on the next notification | Rates live in a versioned lookup table, never in the weights | 03, 05 |
| B3 | Large B2B invoices are an under-served problem | WEAK: taxpayers with turnover ≥ ₹5 cr must e-invoice through the IRP, which already validates GSTIN, HSN, rate-for-HSN, line and total arithmetic (±1 tolerance) and place-of-supply codes (vendor documentation; see 08) | The un-served slice is **non-e-invoiced paper/PDF invoices from small suppliers, checked by the *recipient*** | 02, 08 |
| B4 | GSTIN checksum errors in the finding set | The model should not compute a mod-36 checksum. A *real-looking* GSTIN in synthetic data may collide with a real taxpayer. | Checksum check is engine-only. Fictional GSTINs use a reserved marker (see 04 §3). | 04, 05 |
| B5 | Synthetic labels "proven correct" by an independent verifier | WEAK: generator–verifier agreement proves **consistency**, not legal correctness | Legal tests are anchored to cited provisions, plus hand-written golden cases (04, 05) | 04, 05 |
| B6 | Claimed users: "MSME accountants, CA firms, AP teams" | No interviews | Marked **HYPOTHESIS**. An interview script is in 08 §4. | 08 |

## C. Internal inconsistencies

| # | Where | Issue | Resolution |
|---|---|---|---|
| C1 | phase2/09 gate G1 ("F1 ≥ 0.85 ⇒ no headroom") vs phase2/12 ("< 0.6 ⇒ go") | Two different thresholds, and a 0.60–0.85 zone with no rule | **Pre-registered three-band rule on a new primary metric**: see 06 §5 |
| C2 | phase2/07 assumed a cached 4B model | Local cache (checked today) holds `qwen3.5:2b` (2.74 GB) and `gemma4:e2b` (7.16 GB). The tag `gemma-4-e4b-it` is an **alias of the same e2b blob** (identical digest `4e30e2665218`), **not a 4B model**. | No ~4B model is cached. Qwen3.5-4B needs a download (size UNKNOWN until shown on ollama.com; see 06 §2). |
| C3 | phase2 used "F1" without saying whether it is micro or macro | Ambiguous | Finding-code **macro-F1**, with per-code reporting (07) |

## D. What survives
- Synthetic, programmatically verified data. Fictional parties. The hidden test stays local.
- A deterministic verifier as the source of truth.
- The zero-cash stack and the credit discipline.
- The on-device/privacy argument (strengthened by B3: the target users are small, non-e-invoicing businesses sharing supplier PDFs).
