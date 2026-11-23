# 06 — Competitive & Dataset Validation (shortlist)

Sources:
- phase1_5 leaderboard dataset (top 50, 2026-11-23)
- web searches 2026-11-23 (see the ledger in 16)

## C01 GST invoice compliance auditor

| Check | Finding | Class |
|---|---|---|
| Leaderboard overlap | None of the top 50 is GST- or invoice-related. Nearest: "scope3-ledger-classifier", "india_sector_sentiment", "hindi-payment-safety". | VERIFIED (top 50 only; 466 entries unscraped) |
| Public datasets | Invoice OCR/extraction sets: `featsystems/invoices`, `AjitRawat/invoiceReplicated`, `shrey9669/sam_ocr_donut`. A GST Q&A SFT set `ligaments-dev/gst-india-sft` with unverified answers. **No compliance-audit dataset with verified labels found.** | CORROBORATED (search snippets; cards not opened) |
| Authoritative sources | Rule 46 (CBIC taxinformation portal); GST Council 56th-meeting rate rationalisation, notified 17 Sep 2025, effective 22 Sep 2025 | CORROBORATED (secondary); **must read the official notification texts in Phase 3** |
| Licensing | Synthetic and self-authored data, so no restriction. Statutory text: s.52(1)(q)(i) permits reproducing Gazette matter except Acts. | CORROBORATED |
| Ground truth | Fully programmatic for arithmetic, tax type, rates (curated HSN subset), mandatory fields and amount-in-words | Design (file 08) |
| Hard cases | Multi-rate invoices; services vs goods; SEZ supplies (zero-rated, IGST); reverse charge; composite vs mixed supply; invoices dated around 22 Sep 2025; GSTIN with valid format but mismatched state; lakh/crore words; rounding to the rupee | Design |
| Ambiguous cases | Place of supply for services (complex rules). **Scope decision:** handle a defined subset, and label others `NEEDS_REVIEW` (abstain). | Design |

## C02 Claim-vs-table checker
- **Prior art:** TabFact (Chen et al., 2020), SciTab, FEVEROUS (known benchmarks; not re-verified here).
- **Leaderboard:** "pop_growth_chart_qa" (Carson) and chart-misleading entries overlap conceptually.
- **Data:** data.gov.in under GODL-India (attribution; INFERRED, verify); US federal data is public domain.

## C03 Scheme eligibility reasoner
- **Leaderboard:** no overlap.
- **Data:** scheme guidelines are government publications; the myScheme portal's terms are UNKNOWN, so do not scrape it.
- **Effort risk:** encoding ≥30 schemes accurately is a multi-day job, with high label-error risk.

## Dataset-quality demonstration (all three)
1. A datasheet covering provenance, generator version and hash, and verifier rules.
2. **Verifier agreement:** injection log vs independent verifier, target 100% on clean synthetic rows (proves the generator and verifier are consistent).
3. **Invent/Adapt pass rate:** the share of platform-generated rows passing our verifier, a direct measure of spec adherence.
4. Dedup statistics (exact and near-dup).
5. Distribution plots in Visualize (error type, difficulty tier, language, length).
6. A human spot-check of 100 rows by you, with the disagreement rate reported.
