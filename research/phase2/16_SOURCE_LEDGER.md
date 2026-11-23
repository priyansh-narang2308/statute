# 16 — Phase 2 Source Ledger

All sources below were retrieved **2026-11-23**. Phase 1.5 sources S1–S28 are in [phase1_5/13](../phase1_5/13_SOURCE_LEDGER_AND_CHANGELOG.md) and are re-used here.

| ID | Source | URL | Date | Used for | Type | Class |
|---|---|---|---|---|---|---|
| P1 | Adaption app: Profile & Settings → payment details | adaptionlabs.ai/app/settings?tab=payment_details | live | Balance 2,550; $0 spend; no payment method | Primary (account) | VERIFIED |
| P2 | Adaption app: Plans | adaptionlabs.ai/app/plans | live | Free-plan features; Enterprise-only commercial licence line | Primary | VERIFIED |
| P3 | Adaption ToS (Termly embed) | app.termly.io/…policyUUID=b4763fc3-69dc-4cb6-8279-688187c1ed31 | updated 24 Feb 2026 | §5–6 payments, §8–9 contribution licence | Primary | VERIFIED |
| P4 | Adaption Privacy Policy (Termly embed) | app.termly.io/…policyUUID=ad597f60-01de-465b-85d4-3c5312a0182d | updated 24 Feb 2026 | AI products, retention | Primary | VERIFIED (excerpts) |
| P5 | Docs: Supported models | docs.adaptionlabs.ai/autoscientist/supported-models (llms-full §2547) | re-fetched | Model list, min rows, DPO ≥12k, LoRA limits | Primary | VERIFIED |
| P6 | Docs: FAQ | docs.adaptionlabs.ai/resources/faq | re-fetched | Monthly credits, estimates | Primary | VERIFIED |
| P7 | Docs: Create a dataset (user-pasted copy) | docs.adaptionlabs.ai/adaptive-data/create-a-dataset | — | Raw processing local-only; preprocessing quote/escrow | Primary | VERIFIED |
| P8 | Weekly challenge image (user-supplied, also S2) | event page | — | Week windows; "most tokens used" | Primary | VERIFIED |
| P9 | EY alert: CBIC notifications | ey.com/en_in/technical/alerts-hub/2025/09/… | Sep 2025 | GST rate notifications 17 Sep 2025 | Secondary | CORROBORATED |
| P10 | Business Today | businesstoday.in/…494452-2025-09-17 | 17 Sep 2025 | Effective 22 Sep 2025; 5/18 main slabs | Secondary | CORROBORATED |
| P11 | Tally: New GST rate structure | tallysolutions.com/gst/new-gst-rate-structure/ | 2025 | 5/18/40 structure | Secondary | CORROBORATED |
| P12 | Deccan Herald | deccanherald.com/…3710797 | Sep 2025 | 40% demerit rate | Secondary | CORROBORATED |
| P13 | CBIC Rule 46 | taxinformation.cbic.gov.in/…/rule46_v1.00.html | — | Mandatory invoice particulars | Primary (**not yet opened in full**) | CORROBORATED via search |
| P14 | Tally: invoice mandatory fields | tallysolutions.com/gst/gst-invoice-format-mandatory-fields-rules-and-examples-for-businesses/ | — | 17 fields; s.122 penalty | Secondary | CORROBORATED |
| P15 | HF: ligaments-dev/gst-india-sft; featsystems/invoices; AjitRawat/invoiceReplicated; shrey9669/sam_ocr_donut; AgamiAI/Indian-Income-Tax-Returns | huggingface.co/datasets/… | — | Existing datasets (none compliance-audit) | Search snippets | CORROBORATED (cards not opened) |
| P16 | Copyright Act 1957 s.52(1)(q) | copyright.gov.in/Exceptions.aspx; indiacode.nic.in | — | Reproduction of Gazette matter | Primary + secondary | CORROBORATED |
| P17 | Qwen3.5-4B licence | huggingface.co/Qwen/Qwen3.5-4B; ollama.com/library/qwen3.5:4b | — | Apache-2.0; Ollama availability | Mirrors + official repo listing | CORROBORATED |
| P18 | Local machine | `sysctl`, `df` | 2026-11-23 | M4, 16 GB, 17 GB free disk | Primary | VERIFIED |

## UNKNOWN register (Phase 2)
- Weekly metric definition.
- AutoScientist price.
- Visualize price.
- Free-plan output licence.
- Credit grant breakdown (+50 unexplained).
- Official CBIC rate notification text (not yet opened).
- Base-model headroom.
