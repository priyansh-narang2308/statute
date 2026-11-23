# 13 — Week 1 Build Plan (23–28 Nov 2026, IST)

**Smallest meaningful artifact:**
> "GST-Audit v0": rule spec, generator, independent verifier, a 1,000-invoice dev set (synthetic), and the first **measured** baselines (local small models plus hosted large models). Optionally, the first Invent spec-adherence result.

This is all genuine project work, and every number in it is real.

## Daily plan

| Day | Work | Paid? | Output |
|---|---|---|---|
| **Mon 23 Nov** | Phase 2 reports (done); send organizer questions (after your approval) | No | This folder |
| **Tue 24 Nov** | Your approval of C01 + gates. Read the official CBIC notifications; build the curated HSN rate table (~150 codes) with citations. Write the spec v1. **Post A (kickoff) on LinkedIn.** | No | `spec/rules_v1.md`, `rates_v1.csv` |
| **Wed 25 Nov** | Build Generator A + Renderer + Verifier B; agreement test; produce dev 1,000 + test (local, hashed) | No | Code + dev set + test hash |
| **Thu 26 Nov** | **E1** (local Ollama, after you approve the model downloads). **E2:** hosted baselines on the dev set via Responses API (≈3 credits, needs approval + an API key you create). **E3:** Invent quote → probe (≤60 credits, needs approval). | Yes (≈3–63 credits) | Baseline table; Invent pass rate |
| **Fri 27 Nov** | Validate the artifacts; import dev-set results into **Visualize** (needs approval: dataset import, cost unknown); screenshots; G1 decision. **Post B (milestone) by 18:00 IST.** | Maybe | Charts, Post B |
| **Sat 28 Nov** | Buffer; check the weekly announcement; finalise Week 2 plan (full training data) | No | — |

## Proposed paid operations (each needs separate approval; fields per 02 §5)

| Op | Objective | Estimate | Output | Free alternative | Weekly relevance |
|---|---|---|---|---|---|
| Create an Adaption API key | Enables SDK estimates and calls | 0 | Key in `.env` | App UI | — |
| E2 Responses API baselines (4 models × 1,000 dev invoices) | Strong-model ceiling; proves the task is not trivial | ≈3 credits (ESTIMATED, range 1–8) | Baseline table | Local only (no large-model ceiling) | High if "tokens" = LLM tokens (~7.6M tokens) |
| E3 Invent probe (`estimate=true` first) | Spec-adherence rate for scenario vocabulary | Quote; cap 60 | Invented rows + pass rate | Hand-written vocabulary | Counts if credits count |
| Visualize on a dev-results import | Pillar-3 evidence | UNKNOWN (ask the app; stop if a cost appears) | Charts | matplotlib | Unknown |

**Week-1 cap: 150 credits. Balance after the cap: ≥2,400.**

**Not proposed:** AutoScientist in Week 1. The data isn't ready, and spending on it now would be activity for its own sake.
