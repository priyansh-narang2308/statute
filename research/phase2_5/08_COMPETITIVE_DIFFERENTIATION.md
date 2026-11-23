# 08 — Competitive Differentiation (evidence-graded)

Evidence classes:
- **VENDOR-CLAIM**: the vendor's own marketing.
- **DOC**: vendor or government documentation.
- **UNVERIFIED**.

We have **no** first-hand trial of any product. No claim below says a product *cannot* do something; at most it says no evidence was found that it does.

## 1. What already exists

| Product / system | What it does (per source) | Evidence | Overlap with GST-Audit v1 |
|---|---|---|---|
| **GSTN e-invoice IRP** | Validates uploaded e-invoice JSON against GSTIN master, HSN master and schema; rate-for-HSN, line and total reconciliation (±1 tolerance), place-of-supply codes; rejects with error codes (2182, 2189, 2194, 2235, 2240, 2243…) | DOC (secondary: ClearTax, Tally, Gimbooks, Vertex IRP docs) | **High for e-invoiced B2B** (turnover ≥ reported ₹5 cr). Those invoices are already machine-validated at source, so we exclude them. |
| ClearTax (ITC matching / Max ITC) | GSTR-2B vs purchase-register reconciliation; "200+ smart validations"; ERP sync | VENDOR-CLAIM | High for reconciliation; it works on *structured* register data. Paid, cloud. |
| TallyPrime AI invoice capture | Captures purchase invoices into GST fields (tax split, HSN) | VENDOR-CLAIM | Extraction overlap. No evidence found of a rule-cited compliance check. Paid, desktop. |
| ICAI AI use-case library | Community prototypes: ChatGPT-based ITC eligibility screening, reconciliation agents | DOC (ICAI site) | Shows that practitioners want this. These use hosted LLMs (data leaves the device). |
| Generic invoice OCR (HF datasets, Donut models) | Field extraction from images | DOC (HF cards, from Phase 1.5) | Extraction only, no GST logic |
| Online GSTIN validators | Format/checksum (+ portal lookup) | UNVERIFIED (many sites) | Trivial overlap, one check |

## 2. Honest differentiation (what we can actually claim)
1. **Target slice:** *non-e-invoiced* text and PDF invoices from small suppliers, checked by the recipient **before** booking. IRP does not see these. Reconciliation tools see them only after data entry.
2. **Offline / on-device:** the invoice text never leaves the laptop. Hosted-LLM approaches (ICAI examples) send it out. *Whether users value this is unproven (H3).*
3. **Traceability:** every finding has a rule_ref to a specific clause, section or notification S.No. Every rate row records its notification and verification date.
4. **Calibrated abstention:** says NEEDS_REVIEW with the exact missing fact (e.g. the payment date needed for s.14), instead of guessing.
5. **Open:** weights, data generator, engine and eval harness are public; anyone can audit them. Commercial tools are closed.

**What we must NOT claim:**
- "Better than ClearTax/Tally": never compared.
- "Catches all GST errors".
- "Saves ₹X".
- "Accountants need this": no interviews yet.

## 3. Threat assessment
- **Biggest threat to the *project*:** a frontier model plus a 50-line Python checker does the same, and we can't show a measurable gain at on-device size. That is what 06 tests.
- **Biggest threat to the *product story*:** small suppliers' invoices are increasingly made in Tally, Zoho or Vyapar, so the arithmetic is right by construction and the real errors are tax type, rate and missing fields. Our defect mix must reflect that (04 §4). **To be checked in interviews.**

## 4. User-interview plan (to run before any claim of demand)
Target 5–8 short calls (15 min): small-business accountants, CA article clerks, AP staff. Recruit via personal network only. No incentives (zero cash).

Questions (neutral; no pitching first):
1. Walk me through what happens when a supplier invoice arrives. Who checks it, and how?
2. Roughly what share of your purchase invoices are e-invoices (with IRN/QR) vs. plain PDF/paper?
3. In the last 3 months, what was wrong with a supplier invoice that you caught or missed? What happened after?
4. How do you check the GST rate and tax type today? What do you do around a rate change (e.g. Sept 2025, Nov 2026)?
5. Do you use any software for this? What does it catch, and what does it miss?
6. Would you paste a supplier invoice into an online AI tool? Why or why not?
7. If a tool said "needs review: payment date missing for a rate-change check", would that help or annoy you?
8. What would make you trust or distrust a tool's finding?

Record (anonymised, no firm names) in `research/interviews/`. **The LinkedIn post and the README may claim demand only after ≥5 interviews, and only for what they show.**
