# 05 — Project Concepts (13)

Each concept answers the 14 required points.
- **Headroom** = whether the base model has room to improve. It is untested for every concept; it is the E1 measurement in file 09.
- "Licence" claims are VERIFIED only where cited; otherwise they are marked.

---

## C01 — GST Invoice Compliance Auditor (India)

| # | Point | Answer |
|---|---|---|
| 1 | Users | Indian MSME accountants, CA firms, AP clerks, buyers checking supplier invoices before claiming input tax credit (ITC) |
| 2 | Problem | Defective invoices — missing Rule 46 particulars, wrong IGST vs CGST+SGST, arithmetic errors, outdated pre-22-Sep-2025 rates, amount-in-words mismatch — cause penalties and ITC denial |
| 3 | Existing | GSTN portal / e-invoice IRP validations (structured JSON only); accounting software (Tally, Zoho) for invoices *they* create; manual checking |
| 4 | Gaps | Received invoices arrive as PDFs, scans and plain text in varied layouts and in Hindi/English. Rule engines need clean structured input. Generic LLMs carry stale (pre-GST-2.0) rate knowledge and make arithmetic and rule slips. |
| 5 | Why custom model | End-to-end skill: robust extraction from messy layouts, plus date-aware rule application, plus a structured, explained finding list. A small model can run **on-device**, which matters because invoices are confidential. |
| 6 | Must learn | Field extraction; intra- vs inter-state determination from GSTIN state codes and place of supply; line and total arithmetic; date-dependent rate regime; mandatory-field checklist; Indian number-to-words; **abstaining when information is missing**; strict JSON output |
| 7 | Dataset | Invoice text → JSON audit (findings with codes, fields, explanations). About 35% clean invoices, plus single- and multi-error invoices, near-miss negatives and adversarial layouts. |
| 8 | Source | **Programmatic generator** (self-authored), plus Invent for surface diversity (business types, item descriptions), plus a curated HSN→rate subset from official notifications |
| 9 | Legal | Synthetic, self-authored data: no third-party rights. Gazette-published rules and notifications may be reproduced under Copyright Act s.52(1)(q)(i) (CORROBORATED; confirm on indiacode). No real taxpayer data. |
| 10 | Ground truth | By construction: injected errors are logged, then **re-derived by an independent rule-engine verifier** |
| 11 | Measurement | Local hidden test. Exact-match per finding code (precision/recall/F1), tax-type accuracy, total-tax accuracy, JSON validity, false-alarm rate on clean invoices. All programmatic. |
| 12 | Demo | Paste or upload an invoice and get flagged problems with rule citations, side by side with the base model's mistakes. Immediately understandable. |
| 13 | Adaption advantage | Invent (diversity) + verifier filter (fixes Invent's spec-adherence weakness); Expand/translate (Hindi variants); AutoScientist SFT (and DPO if we reach ≥12k rows); custom rubric eval for explanation quality; Visualize on error-taxonomy and eval results |
| 14 | Zero cash | Local generator and verifier; local 4B evaluation (Ollama/MLX); Adaption credits only for platform steps |

## C02 — Numeric Claim-vs-Table Consistency Checker

| # | Point | Answer |
|---|---|---|
| 1 | Users | Analysts, journalists, auditors, report reviewers |
| 2 | Problem | Narrative text in reports misstates figures from its own tables (growth %, totals, rankings) |
| 3 | Existing | TabFact / FEVEROUS / SciTab research benchmarks; manual review |
| 4 | Gaps | General LLMs make arithmetic and aggregation errors; benchmarks are academic and English Wikipedia–centric |
| 5 | Why custom model | Learned multi-step numeric verification with an explained verdict |
| 6 | Must learn | Locate the relevant cells; compute deltas, %, sums and ranks; tolerate rounding; give a verdict (supported / refuted / not-enough-info) |
| 7 | Dataset | (table, claim) → verdict + computation trace |
| 8 | Source | Public-domain tables: data.gov.in (GODL-India), US government data (public domain), plus synthetic tables |
| 9 | Legal | GODL requires attribution (INFERRED; verify); US federal works are public domain |
| 10 | Ground truth | Claims generated programmatically from tables, with perturbations |
| 11 | Measurement | Verdict accuracy and numeric error on a local test |
| 12 | Demo | Highlight a sentence and see "refuted: 12.4% stated, 9.8% actual" |
| 13 | Adaption | Forge (tables from PDFs); Invent (claim phrasing); AutoScientist; Visualize |
| 14 | Zero cash | Yes |

**Risk:** an existing research area, so lower originality. Overlaps with PolyChart's "shown-is-not-supported" theme.

## C03 — Welfare-Scheme Eligibility Reasoner (Hindi/English)

| # | Point | Answer |
|---|---|---|
| 1 | Users | Citizens, CSC (Common Service Centre) operators, NGO field workers |
| 2 | Problem | Hundreds of central and state schemes with complex criteria (income, age, caste category, land, occupation, state); people miss benefits |
| 3 | Existing | myScheme.gov.in questionnaire; helplines |
| 4 | Gaps | Form-driven; poor with free-text life situations and Hinglish; no explanation of near-misses |
| 5 | Why custom model | Map a free-text profile → structured attributes → rule evaluation → explanation in the user's language |
| 6 | Must learn | Attribute extraction from narratives; multi-criteria rule logic; asking for missing info |
| 7 | Dataset | Profile narrative → eligible schemes + reasons + missing-info questions |
| 8 | Source | Official scheme guidelines (Gazette/ministry PDFs) encoded as rules by us; synthetic profiles |
| 9 | Legal | Government guidelines may be reproduced under s.52(1)(q) (CORROBORATED); myScheme site terms UNKNOWN (do not scrape) |
| 10 | Ground truth | Our rule encoding. **Risk:** encoding errors become label errors; rules change. |
| 11 | Measurement | Set-level precision/recall of eligible schemes |
| 12 | Demo | Very strong (social impact, Hindi) |
| 13 | Adaption | Expand / translate / localize is a natural fit; Invent for profiles |
| 14 | Zero cash | Yes |

**Risk:** rule-encoding effort for ≥30 schemes; Indic evaluation of explanations is hard.

## C04 — Engineering Unit-Consistency Checker
- **Users:** engineering students, junior engineers, technical reviewers.
- **Problem:** dimensional and unit errors in calculations.
- **Existing tools:** `pint` and similar libraries. Gap: they need structured input; LLMs slip on unit conversion.
- **Ground truth:** programmatic (dimensional analysis via `pint`, BSD).
- **Data:** synthetic worked calculations with injected errors.
- **Demo:** moderate.
- **Risk:** a well-prompted large model may already do well (low headroom); lower significance.

## C05 — Statistical-Reporting Consistency Checker
- **Problem:** reported test statistics, degrees of freedom and p-values are inconsistent. This is widespread in psychology papers (statcheck literature; not re-verified here).
- **Existing tool:** statcheck, an R package that uses regex and APA format only.
- **Ground truth:** recompute p from (t, df) and similar.
- **Data:** synthetic sentences in varied formats, plus PMC Open Access CC-BY text (licence varies per article).
- **Risk:** the core computation is a solved program, so the model's value is limited to format robustness.

## C06 — Execution-Verified Text-to-SQL
- **Ground truth:** execution.
- **Crowded:** Spider/BIRD exist, and strong code models are already good. Low originality.

## C07 — IaC Policy-Misconfiguration Explainer
- **Ground truth:** checkov/OPA (Apache-2.0).
- **Risk:** code models are already capable; the tooling already explains findings. Low originality.

## C08 — Plain-Language Rewriting of Government Notices
- High accessibility impact.
- **Ground truth is weak:** fact preservation needs an LLM judge or humans. Fails filter 4.

## C09 — Hinglish Payment-Scam Message Detector
- High impact.
- **Labels need humans; real scam data has privacy and licensing issues.** A similar entry exists on the leaderboard (hindi-payment-safety, rank 37).

## C10 — Bank-Statement Categorisation & Reconciliation
- Programmatic labels by construction.
- Moderate originality.
- Real statements are private, so the data would be synthetic only.

## C11 — Clinical-Trial Eligibility → Structured Logic
- Source data is public (ClinicalTrials.gov; US government, public domain).
- **Ground truth requires expert annotation.** Healthcare-adjacent risk.

## C12 — Indian Limitation-Period Deadline Calculator
- Computes legal filing deadlines from events (Limitation Act schedule, holidays, exclusions).
- **Ground truth:** a programmatic date engine.
- **Narrow,** with lower demo appeal. Legal-advice risk.

## C13 — Calibrated Abstention for Document QA
- Teaches "not answerable from this document".
- Labels by construction.
- **Generic,** and lower originality (much prior work).
