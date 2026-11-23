# 11 — Opportunity Scoring (ranked landscape; **no winning project declared**)

Opportunities O1–O7 are defined in [07](07_PROBLEM_OPPORTUNITY_LANDSCAPE.md). They are **problem families**, not projects.

**Scoring:**
- Scores run 1–5 on the 10 dimensions required by Mission 12.
- Weights are equal by default because judging weights are UNKNOWN (file 01 §2).
- Totals and sensitivities are computed by script, not by hand.
- **Confidence:** H = directly evidence-backed; M = partly inferred; L = mainly judgement.
- **Usefulness and originality are scored separately** ("Real-world impact" vs "Novelty"), so an impressive-sounding idea does not score high on impact by default.

## 1. Dimension definitions and evidence basis

| Dimension | Question | Main sources |
|---|---|---|
| Novelty | Meaningfully different from the field? | Leaderboard dataset (06), domain counts |
| Real-world impact | Solves a genuine problem someone has? | Rubric (Phase 1, S1); judgement |
| Dataset potential | Can we create exceptional, verifiable training data? | PolyChart (S14), Invent paper (S8), checklists (S16) |
| Measurability | Can we prove improvement over base and prompt baselines? | Invent Qwen-9B result (S8); Carson held-out finding (S13); file 09 |
| Adaption integration | All three pillars used meaningfully (Adaptive Data/Invent, AutoScientist, Visualize)? | Rubric C3/C4; 04; 05 |
| Scientific credibility | Can every result be defended against the 5 threats in 09? | 09 |
| Model feasibility | Can the model be trained (platform supports format) and evaluated (we can run it)? | 04 unknowns; spec (S6) |
| Demonstration | Will judges understand the value immediately from documents (no live pitch stated)? | S1 (top-10 by scores) |
| Release quality | Can we publish a complete, usable model + dataset on HF and Kaggle? | Rules §3; licences |
| Time and credits | Finishable within the 10–17 Dec window and the 2,300 credits, with reserves? | 10 |

## 2. Scores

| Opp | Nov | Impact | Data | Meas | Integ | Cred | Feas | Demo | Release | Time | **Total /50** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **O1** Programmatically verifiable domain task | 3 M | 4 M | 5 H | 5 H | 4 M | 5 H | 4 M | 4 M | 4 M | 4 M | **42** |
| **O2** Spec-adherent Invent pipeline (checklist + verifier around Invent) | 4 M | 3 L | 4 M | 4 M | 5 H | 4 M | 4 M | 3 M | 4 M | 3 M | **38** |
| **O7** Failure-weighted data in a new domain | 2 M | 4 M | 4 H | 4 H | 4 M | 4 M | 4 M | 4 M | 4 M | 4 M | **38** |
| **O6** Small on-device specialist (base model with proven headroom) | 3 M | 4 M | 3 M | 4 M | 3 M | 4 M | 3 H | 4 M | 5 M | 4 M | **37** |
| **O3** Indic / code-mixed domain assistant | 5 M | 5 M | 3 M | 2 M | 4 M | 2 M | 3 M | 5 M | 4 M | 3 L | **36** |
| **O5** Domain preference / alignment model | 4 H | 3 L | 3 M | 3 M | 4 M | 3 M | 2 M | 3 L | 4 M | 3 L | **32** |
| **O4** Agentic / tool-use trajectories | 5 M | 4 M | 3 L | 2 M | 3 L | 2 L | 1 M | 4 L | 3 L | 2 L | **29** |

### Sensitivity (script-computed)

| Weighting | Ranking |
|---|---|
| Equal | O1 42 · O2 38 · O7 38 · O6 37 · O3 36 · O5 32 · O4 29 |
| Rigor ×2 (Measurability, Credibility) | O1 52 · O2 46 · O7 46 · O6 45 · O3 40 · O5 38 · O4 33 |
| Story ×2 (Novelty, Impact, Demonstration) | O1 53 · **O3 51** · O2 48 · O7 48 · O6 48 · O5 42 · O4 42 |
| Feasibility ×2 (Feasibility, Time) | O1 50 · O7 46 · O2 45 · O6 44 · O3 42 · O5 37 · O4 32 |

**Reading:**
- **O1 leads under every weighting**, but it is a family, not a project. Its novelty depends entirely on which domain is chosen.
- O2, O7 and O6 are close behind and swap places.
- O3 rises to second when story is weighted, and falls when rigor is.
- O4 and O5 are last under all weightings.
- Margins of 1–4 points are within the judgement error of these scores. **Do not treat the order of O2/O7/O6/O3 as decisive.**

## 3. Justifications and invalidating assumptions

| Opp | Why these scores (key evidence) | Assumptions that would invalidate it |
|---|---|---|
| O1 | Code-checked labels make data and evaluation exact (PolyChart pattern, S14; Verification-Limits, S24). The primary metric can be programmatic, which removes judge overfitting. | (a) Chosen domain is already well handled by the base (no headroom). (b) The platform assigns it to "General" (143 entries) and normalized score suffers. (c) The domain is too narrow for judges to see impact. |
| O2 | Targets Invent's documented weakness: relevance 7.47 vs 8.86 (S8 Fig 6b). Uses Adaption's own checklist method (S16), so integration is maximal. | (a) Adaptive Data already runs checklist filtering internally (S16 says "as part of Adaptive Data"), shrinking our marginal gain. (b) Invent per-row price is high. (c) Judges see a pipeline but no useful model, so it must be paired with a real task. |
| O7 | Proven winning recipe (failure-weighted composition, PolyChart). Strong measurability. | (a) Judges view it as a PolyChart copy (novelty 2). (b) Per-cell base scoring requires running the base at scale, which costs time and inference. |
| O6 | Small models do rank (qwen3_4b_base at ranks 6, 8, 20, 22, 37, S12). Easiest to evaluate locally and to release usable weights. | (a) Qwen3.5-9B negative result generalizes: fine-tune < base (S8). (b) Small models get lower absolute quality, and judges prefer big-model results. Mitigation: E1 headroom test. |
| O3 | Research-backed (Art of Asking, S25). Uncrowded: one Hindi dataset in the top 50. High impact and story. | (a) LLM judges and verifiers are unreliable in Indic/code-mixed text, so measurability collapses. (b) No authoritative reference answers. (c) Invent multilingual quality in the target language is unverified (paper reports only Hindi drift at 0.15%). |
| O5 | Alignment used in 1/50 top entries (S12), so it is novel. A runbook exists (S9). | (a) Pair quality is hard to verify. (b) The platform's alignment win-rate semantics are unknown. (c) Augmentation formula differences in the runbook (12,000 − N). |
| O4 | Invent has no tool traces (S8 limitations), so the gap is real. Extend trajectories exists (S6). | (a) AutoScientist support for multi-turn tool formats is UNKNOWN. (b) Needs an executable evaluation environment. (c) Highest time risk in a 7-day window. |

## 4. Combination note (not a decision)
- O1 can be combined with O2 (verifiable task, data built through a spec-adherent Invent pipeline), with O7 (failure-weighting), and with O6 (small base) if E1 shows headroom.
- Whether to combine is a **Phase 2 architecture decision**.

## 5. What would change the ranking
1. **E1 base-headroom results** could move O6 up or down substantially.
2. **The organizer answer on "evaluation metrics"** (Q2): if platform domain win dominates, Measurability and Time & Credits weigh more.
3. **AutoScientist unit price:** if it is above about 150 credits per run, every multi-run design (O2, O7, O5) drops on Time & Credits.
4. **Confirmed multi-turn tool support** would raise O4's Feasibility.
5. **The Visualize hands-on test (E0):** if it ingests evaluation results, Integration improves for every family.
