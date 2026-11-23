> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/00_MASTER_RESEARCH_INDEX.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Coverage 71% superseded (see phase1_5/12).
> - Key finding 1: live presentation no longer on page; top-3 chosen 'based on its evaluation metrics' (audit #1).
> - Key finding 4: Invent retrieval is INFERRED from spec only; paper silent (#9).
> - Key finding 3/2: platform also runs a held-out domain eval (#19, #20).
> - Key finding 10: prize currency now resolved to INR (#2).

---

# 00 — Master Research Index: Adaptive Intelligence Challenge (Phase 1)

Prepared 2026-11-20. Phase 1 only: no project selected, no credits spent, nothing installed, no paid or mutating API calls.

**Evidence labels:**
- **VERIFIED** — read in a primary source
- **CORROBORATED** — two or more consistent sources
- **INFERRED** — reasoned from evidence
- **UNKNOWN** — not found
- **CONFLICTING** — sources disagree

## Files

| File | Contents |
|---|---|
| [01_COMPETITION_FORENSICS](01_COMPETITION_FORENSICS.md) | Rules, schedule (IST), deliverables, criteria, discrepancies, weekly challenges |
| [02_ADAPTION_PLATFORM_ARCHITECTURE](02_ADAPTION_PLATFORM_ARCHITECTURE.md) | Company, pillars, App/SDK/MCP availability matrix |
| [03_ADAPTIVE_DATA_DEEP_DIVE](03_ADAPTIVE_DATA_DEEP_DIVE.md) | Forge, Blueprint, Expand, Adapt, Extend, Combine, Evaluate |
| [04_INVENT_DATASET_TECHNICAL_AUDIT](04_INVENT_DATASET_TECHNICAL_AUDIT.md) | Invent mechanics (retrieval + generation), limits, quality-proof methods |
| [05_AUTOSCIENTIST_DEEP_DIVE](05_AUTOSCIENTIST_DEEP_DIVE.md) | Lifecycle, status semantics, constraints, models, experiment design |
| [06_API_AND_DOCUMENTATION_CATALOG](06_API_AND_DOCUMENTATION_CATALOG.md) | All docs pages, all endpoints, errors, doc inconsistencies |
| [07_ADAPTION_RESEARCH_ANALYSIS](07_ADAPTION_RESEARCH_ANALYSIS.md) | Papers and research posts, implications |
| [08_GRANTS_AND_CREDIT_ECONOMICS](08_GRANTS_AND_CREDIT_ECONOMICS.md) | Credits, grants, known/unknown prices, zero-spend discovery, budget rules |
| [09_CLAUDE_CODE_INTEGRATION](09_CLAUDE_CODE_INTEGRATION.md) | Plugin, MCP tools, skills, safe operating model |
| [10_COMPETITIVE_INTELLIGENCE](10_COMPETITIVE_INTELLIGENCE.md) | Field, leaderboard, PolyChart winner pattern, competitor weaknesses |
| [11_SCIENTIFIC_EVALUATION_FRAMEWORK](11_SCIENTIFIC_EVALUATION_FRAMEWORK.md) | Evidence ladder, protocol, statistics, report template |
| [12_WINNING_VECTORS](12_WINNING_VECTORS.md) | 11 opportunity areas scored on 9 dimensions (no choice made) |
| [13_UNKNOWN_AND_RISK_REGISTER](13_UNKNOWN_AND_RISK_REGISTER.md) | 20 unknowns, 16 risks, organizer questions, inaccessible pages |
| [14_SOURCE_LEDGER](14_SOURCE_LEDGER.md) | 28 sources with access status |
| [15_PHASE_2_READINESS_REPORT](15_PHASE_2_READINESS_REPORT.md) | Readiness, decision process, timeline, what's needed from you |

## Research coverage checklist

Scoring: ✅ = 1, ◐ = 0.5, ❌ = 0.

| # | Item | Status |
|---|---|---|
| 1 | Event page rules | ✅ |
| 2 | Event FAQs (expanded) | ✅ |
| 3 | Schedule and timezone verification | ✅ |
| 4 | Judging criteria | ✅ |
| 5 | Weekly challenges | ✅ |
| 6 | Terms of Service | ❌ unreadable |
| 7 | All docs guide pages | ✅ |
| 8 | Full API reference | ✅ |
| 9 | AutoScientist API | ✅ |
| 10 | Invent API | ✅ |
| 11 | Forge | ✅ |
| 12 | Expand / translate / localize | ✅ |
| 13 | Extend trajectories | ✅ |
| 14 | Evaluation + custom evals | ✅ |
| 15 | Inference pricing | ✅ |
| 16 | Dataset operation pricing | ◐ one unit price only |
| 17 | AutoScientist pricing | ❌ requires account |
| 18 | Visualize | ◐ blog only |
| 19 | SDK package | ✅ |
| 20 | MCP + Claude plugin | ✅ |
| 21 | Plugin skills | ✅ |
| 22 | Runbooks | ◐ doc versions read, notebooks skimmed |
| 23 | Research blog posts | ✅ |
| 24 | Invent paper | ❌ not opened |
| 25 | Other papers | ◐ listings only |
| 26 | Grants and programs | ◐ amounts unknown |
| 27 | Leaderboard | ◐ metric definitions unknown |
| 28 | HF competitor scan | ✅ |
| 29 | Past-winner case study | ✅ |
| 30 | Prior Adaption challenges | ✅ |
| 31 | Kaggle model upload process | ❌ |
| 32 | Base-model licenses | ❌ |
| 33 | Discord / community | ❌ requires joining |
| 34 | Pricing page | ❌ 404 |
| 35 | Company context | ✅ |

**Coverage = (22 × 1 + 6 × 0.5) / 35 = 25 / 35 = 71%** of all items.

If we exclude the 3 items that need an account or don't exist publicly (17, 33, 34), coverage is **25 / 32 = 78%** of publicly reachable items.

## Ten key findings
1. **Deliverables:** idea + **Kaggle link + HF link**, open weights, model card, documentation, reproducibility details. The submission is **immutable**. The deadline is **17 Dec 23:59 IST**.
2. **No organizer test set exists for this challenge.** We must prove improvement ourselves, so evaluation design is a competitive weapon.
3. AutoScientist "succeeded" ≠ improved. Its win rate is measured on evaluations derived from **our own dataset**.
4. Invent is **retrieval + generation** (the prompt drives a semantic search). There is no schema enforcement and no seed, so we must validate.
5. The API's dataset `publish` returns **501**. Releasing to Kaggle/HF is manual, and AutoScientist produces a **LoRA adapter**.
6. **Visualize is app-only** and absent from the docs, yet judging criterion C4 names it. Few competitors will use it well.
7. Inference via the Responses API is **extremely cheap** (as low as 0.045 / 0.14 credits per 1M tokens), so LLM verifiers and judges are affordable.
8. **AutoScientist cost is not estimable via the API.** The app's order summary is the zero-spend route.
9. **Past-winner pattern (PolyChart):** programmatic ground-truth labels, a real-world test set, heavy experimentation, and an excellent public release.
10. The event page has **7+ internal contradictions** (prize currency, credits, bonus, AMA date, weekly metric). Ask the organizers.
