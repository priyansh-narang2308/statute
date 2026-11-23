# 02 — Product Scope & Non-Goals (v1)

## One-line definition
**GST-Audit v1 is a local, offline pre-check for an incoming domestic B2B tax invoice for goods.**
- It reads a messy text, PDF-text or OCR invoice.
- It extracts the facts into strict JSON and says which facts are missing.
- A deterministic engine then checks Rule 46 particulars, arithmetic, tax type and rate against a versioned, cited table.
- It returns findings with rule references, or `NEEDS_REVIEW` when it cannot decide.

It is a **pre-check that tells a human where to look**. It is not a compliance certificate.

## Who and where (hypotheses until interviews; see 08)
- **Primary user (H1):** the accounts person at a small or medium business that *receives* paper or PDF invoices from small suppliers who do **not** e-invoice.
  - The e-invoice mandate threshold is reported as ₹5 cr turnover (secondary source).
  - Large suppliers' e-invoices are already validated by the IRP (see 08).
- **Secondary (H2):** a CA firm article clerk who pre-screens client purchase files before return filing.
- **Why local (H3):** supplier invoices carry counterparty names, prices and margins, and users may not want to upload them. This is unproven: ask in interviews.

## In scope

| Dimension | v1 |
|---|---|
| Supply type | Goods only |
| Parties | Both registered (B2B), domestic |
| Tax type | CGST+SGST/UTGST (intra) or IGST (inter), decided by IGST ss.7, 8, 10 |
| Rates | Only HSN rows in the **verified** versioned table (01 §4) |
| Dates | Any date. The rate-transition logic follows s.14. |
| Input | Plain text from the invoice: typed, PDF text layer or OCR text. Noisy formatting, Hinglish labels, Indian number formatting (1,18,000). |
| Output | JSON per `schemas/audit_output.schema.json` |

## Out of scope (returns `OUT_OF_SCOPE` or `NEEDS_REVIEW`, never a guess)
- Services and complex supplies; composite/mixed supplies.
- Imports, exports, SEZ, deemed exports, tourists.
- Reverse charge supplies (any line with RCM = yes → `OUT_OF_SCOPE`).
- Margin scheme, second-hand goods, compensation cess, 40% demerit goods.
- B2C invoices; e-invoices with IRN/QR (already IRP-validated).
- Credit and debit notes, bills of supply, delivery challans.
- HSN codes not in the verified table; description-guarded entries without the guard fact.
- Place of supply not determinable (no delivery location, bill-to/ship-to with an unknown third party).
- Rate-change straddles with missing supply or payment dates.
- Image input. v1 takes text; OCR is an upstream user step. A VLM is a stretch goal only.

## Non-goals (said plainly in the README and the post)
1. **No claim of full GST compliance.** It checks a listed subset of Rule 46 and tax arithmetic, nothing else.
2. **No ITC-eligibility opinion** (s.16/17, GSTR-2B matching, time limits). This is explicitly excluded.
3. **No HSN classification opinion.** It checks the declared HSN against the declared description only where the table has a guard. Otherwise it does not say which HSN is "right".
4. **No GSTIN existence lookup.** Structure and checksum only. Whether a GSTIN is real or active needs the GST portal, which is out of scope and also a privacy issue.
5. **No legal advice.** Every finding cites its rule and says "verify".

## Verdict semantics

| Verdict | Meaning |
|---|---|
| `PASS_CHECKED_SUBSET` | All in-scope checks ran and none failed. **Not** "compliant". |
| `ISSUES_FOUND` | One or more ERROR findings |
| `NEEDS_REVIEW` | A required fact is missing or ambiguous, or a rule needs a guard fact. Lists exactly which. |
| `OUT_OF_SCOPE` | The invoice falls in an excluded category (which one is stated) |

(Phase 2's `COMPLIANT` / `NON_COMPLIANT` are retired. They over-claim.)

```mermaid
flowchart LR
  A[Invoice text] --> B{In scope?}
  B -- no --> OOS[OUT_OF_SCOPE + reason]
  B -- yes --> C[Extract facts]
  C --> D{Facts sufficient?}
  D -- no --> NR[NEEDS_REVIEW + missing facts]
  D -- yes --> E[Deterministic checks]
  E --> F{Any ERROR?}
  F -- yes --> IF[ISSUES_FOUND + cited findings]
  F -- no --> P[PASS_CHECKED_SUBSET]
```
