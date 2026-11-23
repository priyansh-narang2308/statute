# 04 — Problem Discovery

## Filters for a specialised-model problem
A problem passes only if **all** of these hold:

1. **Not solved by a system prompt.** The base model fails at it even with good instructions. This needs testing (headroom).
2. **Not solved by plain RAG.** The difficulty is a *skill*: multi-step rule application, robust extraction from messy input, or calibrated output. It is not the lookup of a fact.
3. **Not solved by a deterministic program alone.** The input is unstructured or noisy, or the output needs explanation.
4. **Programmatic or authoritative ground truth.** We can label at scale without trusting an LLM.
5. **Legal data.** Self-authored, synthetic, or public-domain/openly licensed sources.
6. **Zero cash.** Evaluable locally (≤9B) or cheaply through hosted inference.
7. **Uncrowded on the leaderboard** (phase1_5/06): avoid "General" and chart patterns (PolyChart imitations exist).

## Why these filters (evidence)
- **Synthetic-data fine-tunes can lose to strong bases.** In the Invent paper, Qwen3.5-9B base scored 44% against the Invent fine-tune's 38%. Hence filter 1, plus a measurement before committing (phase1_5/02).
- **Invent's weakest dimension is spec adherence.** A verifier is mandatory (phase1_5/02).
- **Winners have used labels created by construction and independent verifiers** (PolyChart).
- **"Stale data" is one of Adaption's own listed causes of fine-tuning failure** (blog, 2026-09-21). A domain whose rules changed after base-model training cutoffs gives a principled reason to specialise.

## Domains surveyed
- Scientific workflows (statistical reporting)
- Engineering (units)
- Technical docs and developer tools (SQL, IaC policies)
- Data interpretation (claim-vs-table)
- Education
- Indian-language public services (scheme eligibility, notices)
- Accessibility (plain language)
- Finance documents (GST invoices, bank statements)
- Compliance (GST, limitation periods)
- Healthcare-adjacent, non-diagnostic (trial eligibility)
- Reliability (abstention)

Thirteen concepts are written up in [05](05_TWELVE_PROJECT_CONCEPTS.md).

## Notable discovery: GST 2.0 (a real-world rule change)
India's GST Council (56th meeting, 3 Sep 2025) replaced the 5/12/18/28% slabs with **two main rates (5% and 18%) plus a 40% demerit rate**. CBIC notified this on 17 Sep 2025, effective **22 Sep 2025** (EY alert; Business Today; Tally — CORROBORATED by secondary sources; the official notification text is still to be read).

**Why this matters:**
- Base models with training cutoffs before Sept 2025 learned the old slabs. Applying the new structure correctly is a concrete, measurable knowledge-plus-skill gap.
- Invoices carry invoice dates, so the correct regime depends on the date. That is a reasoning skill, not a lookup.
- **Rule 46 of the CGST Rules** prescribes mandatory invoice particulars (taxinformation.cbic.gov.in). Penalty for incorrect invoices: ₹10,000 or the tax amount, whichever is higher (s.122, per Tally — secondary).
- **No public GST-compliance reasoning dataset was found on HF.** There are only invoice-OCR extraction sets and an unverified Q&A set, `ligaments-dev/gst-india-sft`. Evidence: web search, 2026-11-23.
