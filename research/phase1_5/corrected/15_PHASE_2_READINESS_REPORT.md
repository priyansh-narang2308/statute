> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/15_PHASE_2_READINESS_REPORT.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Timeline: remove finalist presentation (#1). Budget 2,300 (#5). Phase 2 prerequisites: E0–E3 in phase1_5/10.

---

# 15 — Phase 2 Readiness Report

## 1. Readiness by area

| Area | Ready? | Basis |
|---|---|---|
| Rules, deadline, deliverables | ✅ Ready | 01 — deadline 17 Dec 23:59 IST; immutable submission; Kaggle + HF links required |
| Platform capabilities | ✅ Ready | 02–06 — every endpoint, parameter and constraint catalogued |
| Invent mechanics | ✅ Ready (paper unread) | 04 |
| AutoScientist mechanics | ✅ Ready | 05 — note the self-referential win rate and no API cost estimate |
| Evaluation design | ✅ Ready | 11 — Level-5 evidence protocol |
| Credit economics | ⚠️ Partial | 08 — inference prices known; dataset and training prices need free estimates |
| Visualize | ⚠️ Partial | App-only; needs a read-only look in the app |
| Release logistics (Kaggle/HF) | ⚠️ Partial | Upload process and licenses not verified |
| Organizer clarifications | ❌ Open | 10 questions in 13 §C |
| Project selection | ⏸ Intentionally not done | Per directive |

**Overall: ready to begin Phase 2 decision-making.** Not ready to spend credits until the free estimate pass (08 §4) is done.

## 2. Recommended Phase 2 decision process

```mermaid
flowchart TD
  A[Step 0: Authorize API key creation<br/>read/estimate only] --> B[Step 1: Zero-spend price discovery<br/>invent/augment/adapt estimates + app order summary]
  B --> C[Step 2: Generate 8–12 candidate project ideas<br/>each = core vector + overlays]
  C --> D[Step 3: Score candidates on rubric<br/>C1–C5 weights × feasibility × cost]
  D --> E[Step 4: Kill test for top 3<br/>can we compute/verify labels? can we get real test data? does it fit budget?]
  E --> F[Step 5: You choose 1 primary + 1 fallback]
  F --> G[Step 6: Pre-register metric + build frozen test set BEFORE any paid op]
  G --> H[Step 7: 100–200 row pilot → go/no-go]
```

Candidate scoring rubric for Step 3 (weights are proposals, since judging weights are unknown):

| Criterion | Proposed weight | Reason |
|---|---|---|
| C1 Measurable improvement | 25% | Listed first; easiest to judge objectively |
| C2 Dataset quality/originality | 20% | Core of the challenge |
| C3 Real-world impact | 20% | Decisive in finalist presentations |
| C4 Use of all three tools | 15% | Explicitly named |
| C5 Release quality | 10% | Hygiene, but required |
| Feasibility × credit fit × time risk | 10% (gate) | A project that cannot finish scores 0 |

## 3. Proposed timeline (from 20 Nov; adjust in Phase 2)

| Dates | Milestone |
|---|---|
| 20–23 Nov | Phase 2: price discovery, candidates, selection |
| 23–28 Nov | Test set + pilot; Week 1 giveaway window (project spend counts) |
| 29 Nov–5 Dec | Full dataset + first AutoScientist run; AMA 1 (3 Dec) questions |
| 6–12 Dec | Ablation run, local evaluation, error analysis; Visualize evidence |
| 10 Dec | Submission window opens |
| 13–15 Dec | Model card, Kaggle notebook, HF Space demo, README; dry-run uploads |
| 16 Dec | AMA 2; final checks; **submit** (about 24h buffer) |
| 17 Dec 23:59 IST | Hard deadline |
| 19 Dec | Finalist presentations, so prepare slides and a demo |

## 4. What I need from you to start Phase 2
1. Permission to create an Adaption API key and run **estimate-only and read-only** calls (zero credit spend).
2. Permission to look inside the Adaption app (Visualize and the AutoScientist order summary), cancelling before confirming anything.
3. Your background and any domain access (industry, languages, datasets, real users). This strongly affects C3 and test-set realism.
4. Your GPU access (Kaggle / Colab / local), which bounds model size.
5. Whether to send the organizer questions in 13 §C.
