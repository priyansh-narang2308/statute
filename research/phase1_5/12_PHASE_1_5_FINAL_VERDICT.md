# 12 — Phase 1.5 Final Verdict

Date: 2026-11-23.

**Spend: 0 credits.**
- No dataset, training, submission, account change, API key or API call.
- No credentials entered.
- Phase 1 originals preserved; corrected copies are in [corrected/](corrected/).

## 1. How accurate was Phase 1?
- **Mechanics: mostly accurate.** API surface, the absence of an AutoScientist estimate, publish = 501, deliverables, deadline value and rubric wording all held up.
- **Logistics: materially stale or wrong.**
  - Prize currency.
  - Finalist presentation.
  - Field size (7 → 474).
  - Budget (→ 2,300).
  - The event page changed on 20 Nov, which explains part of this.
- **Research: one critical gap.** The Invent paper was unread and its negative result was missed.

Of 32 audited items:
- 9 INCORRECT (2 since resolved by page changes)
- 9 missed details
- 5 outdated
- 3 overstated or mis-cited
- the rest held up

Details: [00](00_PHASE1_FORENSIC_AUDIT.md).

## 2. What claims needed correction?
The highest-impact corrections:
1. **No live finalist presentation is stated.** The top 10 are announced with evaluation scores; Adaption picks the top 3 "based on its evaluation metrics".
2. **Budget is 2,300 credits.**
3. **"Invent wins 54%" is a Llama-70B-only result.** On Qwen3.5-9B the untuned base beat the Invent fine-tune (44% vs 38%).
4. **The OpenAPI spec exists** (GitHub) and resolves the HP conflicts. `constant` scheduler is invalid; epochs run 1–20.
5. **Leaderboard:** URL `/auto-scientist-leaderboard`; 12,789 runs; 516 ranked.
6. **MLCR is not fine-tuning evidence** (weights unchanged).
7. **New gates:** 403 plan gate on fine-tuning; 5-concurrent cap; 1,000-row minimum (third-party).

## 3. What did the original Invent research reveal?
See [02](02_INVENT_PAPER_FORENSIC_ANALYSIS.md).
- Invent's strengths:
  - best diversity
  - 0% exact duplicates (baselines 6–19%)
  - a big downstream win on Llama-70B (54% vs base 25%)
- Invent's weakest dimension is **relevance / spec adherence** (7.47 vs 8.86).
- **Synthetic fine-tunes can underperform a strong base** (Qwen 9B, and every other generator on Gemma and Llama).
- Internals are undisclosed. The evaluation is one domain (medical), and the test-set size is undisclosed.

## 4. What capabilities does Adaption actually provide?
VERIFIED from the spec and docs ([04](04_ADAPTION_IMPLEMENTATION_AUDIT.md)):
- **Data:**
  - upload / HF import
  - Forge document extraction (quoted, escrowed)
  - Adapt (quoted)
  - Expand at 1 credit / 100 rows
  - **Augment from a curated pool** (quoted, with a recommended fill)
  - translate / localize
  - extend-trajectories
  - Invent (quoted, provisional pricing)
- **Training:** AutoScientist with HP control, augmentation (≤40K domain / ≤50K general), `max_iterations` 1–5, `target_win_rate`, alignment (DPO-family). **No cost estimate.**
- **Evaluation:** a dataset-quality evaluation and custom LLM-judge evals. **Not** an independent model evaluation.
- **Inference:** Responses API across 9 hosted models (0.039–1.40 input / 0.14–4.40 output credits per 1M tokens), with hosted web_search, code_execution and MCP tools.
- **Not available:** dataset publish (501); Visualize via API.

## 5. What does Visualize genuinely offer?
**Unverified hands-on** (no login). Per the vendor blog ([05](05_VISUALIZE_FORENSIC_AUDIT.md)):
- NL → interactive charts over text and tabular data
- row-level drill-down
- highlight-and-ask
- describe-to-edit charts
- save and share
- manual hand-off to Adaptive Data

No API, export format, limits or price are documented.

## 6. What can we learn from previous winning submissions?
The PolyChart winner ([06](06_COMPETITOR_FORENSICS.md)) shows:
- programmatic ground truth
- a verifier independent of the generator
- failure-weighted data composition
- held-out vs displayed metrics reported separately
- paired statistics with a sign test
- a public retraction of a wrong claim

The leaderboard top 50 adds:
- augmentation to about 20–30K is the modal recipe
- small base models can rank
- 99% task win rates are uninformative
- **only 4/50 publish to HF or Kaggle**

## 7. Which problem families have the greatest potential?
Equal weights ([11](11_OPPORTUNITY_SCORING.md)):
- O1 verifiable-domain task: 42
- O2 spec-adherent Invent pipeline: 38
- O7 failure-weighted data: 38
- O6 small specialist: 37
- O3 Indic / code-mixed: 36

O1 leads under all four weightings. The rest are within judgement error.

## 8. Which approaches are technically feasible?
- **Feasible now:** O1, O2, O7. These need text SFT, verifiers in code, and an external test.
- **Conditionally feasible:**
  - O6 (needs E1 headroom).
  - O3 (needs an evaluation method that works in the language).
  - O5 (needs pair verification).
- All depend on two unresolved gates: the plan permitting fine-tuning (403) and the AutoScientist unit price.

## 9. Which approaches are too risky?
- **O4 (agentic / tool trajectories):** format support unknown, evaluation environment needed, 7-day window.
- **Any design that optimizes only the platform's displayed win rate.**
- **Any small strong instruct base without a headroom test.**
- **Weekly-challenge spending for its own sake.**

## 10. Strongest scientific evaluation strategy
See [09](09_EVALUATION_AND_BENCHMARK_STRATEGY.md).
- An external test set (n ≥ 300) built first, frozen and hashed, with programmatic scoring.
- Pre-registration.
- Baselines:
  - untuned base
  - best prompt / few-shot
  - random-data fine-tune at equal N
- A paired design with bootstrap CI and a McNemar or sign test.
- A decontamination report.
- A cross-family LLM judge only as a secondary metric, with a human-agreement check.
- Report the platform's displayed and held-out metrics side by side.
- A full run ledger, including negative results, and cost per point.

## 11. How should we preserve credits?
See [10](10_RESOURCE_AND_CREDIT_STRATEGY.md).
- **Protect up front:**
  - 700 for final training
  - 150 for independent evaluation
  - 425 contingency (untouchable until 15 Dec)
- **Exploration ≤ 700.**
- **Price discovery ≤ 75.**
- Quote every quotable operation and log every charge.
- Approve spend per batch.
- Stop-loss and re-plan if one AutoScientist run is above about 150 credits.
- Run the zero-cost experiments (E0 app inspection, E1 base headroom, E2 quotes) before any paid run.

## 12. What information must we still obtain from organizers?
See [01 §6](01_COMPETITION_VERIFICATION.md):
- student eligibility (if applicable)
- what "evaluation metrics" select the top 3
- whether any presentation happens
- whether an adapter counts as "open weights"
- whether dataset publication is required
- base-model/licence constraints
- whether pre-window training counts
- the weekly metric
- the 250-credit bonus
- fine-tuning plan availability

**None have been sent.** Your approval is needed.

## 13. Are we ready to begin Phase 2?
**Conditionally yes, for zero-spend concept development. Not yet for paid operations.**

> **Update (same day, after the read-only app inspection, file 14):**
> - Balance of 2,300 is VERIFIED.
> - The Free plan lists AutoScientist training, so the plan gate looks open.
> - Visualize needs a dataset that has finished processing.
> - The AutoScientist cost screen can't be reached without adapting a dataset first, so the training price can only be found by a paid probe (E3) or by asking the organizers.
> - New risk: the plans page lists the "Commercial licence for model checkpoints and data" only under Enterprise. Ask whether the competition's open release is covered.

Blocking items before any spend:
1. **E0:** a read-only look inside the Adaption app. Needs your login in the browser pane. Covers the plan gate, AutoScientist cost display and Visualize.
2. Answers to organizer questions Q1 (if you are a student) and Q2.
3. A base-model licence check for the shortlisted bases.

## 14. Which opportunity areas deserve serious concept development?
**O1, O2 and O7** (ranks 1–3 under equal and rigor weightings), plus **O6 as a conditional modifier** pending the E1 headroom test.
- O3 merits one concept sketch only if an evaluation method that holds up in the target language can be found.
- O4 and O5 are not recommended for development.

This is a shortlist for concept work, **not a project selection.**

---

## Confidence assessment

| Area | Confidence | Why |
|---|---|---|
| Competition logistics and timeline | High | Primary page, machine timestamps, re-checked 2026-11-23. The page changes, so re-check before 10 Dec. |
| Judging mechanics | **Low–medium** | "Evaluation metrics" undefined; weights unknown |
| API capabilities and limits | High | Official OpenAPI spec |
| Costs | **Low** for training; high for inference | No AutoScientist price |
| Invent research | High | Full paper read; limited by undisclosed internals |
| Visualize | **Low** | Vendor blog only |
| Competitor landscape | Medium | Leaderboard ≠ challenge entrants; top 50 only |
| Opportunity scores | Medium–low | Judgement-heavy; margins small |

## Coverage calculation (transparent)
Scoring: ✅ = 1, ◐ = 0.5, ❌ = 0. The 35 Phase 1 items plus 5 new ones.

| # | Item | Status | # | Item | Status |
|---|---|---|---|---|---|
| 1 | Event rules | ✅ | 21 | Plugin skills | ✅ |
| 2 | Event FAQs | ✅ | 22 | Runbooks (code) | ✅ |
| 3 | Schedule & timezone | ✅ | 23 | Research blog posts | ✅ |
| 4 | Judging criteria (wording) | ✅ | 24 | **Invent paper** | ✅ |
| 5 | Weekly challenges | ✅ | 25 | Other papers | ◐ abstracts only |
| 6 | Terms (HackCulture ✅ / Adaption empty) | ◐ | 26 | Grants & programs | ◐ not revisited |
| 7 | Docs guide pages | ✅ | 27 | Leaderboard | ◐ top 50 scraped; normalized score undefined |
| 8 | Full API reference (OpenAPI) | ✅ | 28 | HF competitor scan | ✅ |
| 9 | AutoScientist API | ✅ | 29 | Past-winner case study | ✅ |
| 10 | Invent API | ✅ | 30 | Prior Adaption challenges | ✅ |
| 11 | Forge | ✅ | 31 | Kaggle upload process | ◐ third-party note only |
| 12 | Expand / translate / localize / augment | ✅ | 32 | Base-model licences | ❌ |
| 13 | Extend trajectories | ✅ | 33 | Community (WhatsApp/Discord) | ❌ not joined |
| 14 | Evaluation + custom evals | ✅ | 34 | Pricing page | ❌ 404 |
| 15 | Inference pricing | ✅ | 35 | Company context | ✅ |
| 16 | Dataset op pricing | ◐ mechanisms, few unit prices | 36 | OpenAPI spec (new) | ✅ |
| 17 | AutoScientist pricing | ❌ | 37 | HackCulture T&C (new) | ✅ |
| 18 | Visualize | ◐ blog only | 38 | App read-only inspection (new) | ◐ plans/build/Visualize/AutoScientist pages read; flows gated (file 14) |
| 19 | SDK package | ✅ | 39 | Zenodo preprints (new) | ❌ not opened |
| 20 | MCP + plugin | ✅ | 40 | PolyChart client repo (new) | ✅ |

**Calculation:**
- **Coverage = (27 × 1 + 8 × 0.5 + 5 × 0) / 40 = 31 / 40 = 78%.** It was 76% before the app inspection; Phase 1 was 71% on 35 items.
- Excluding the 3 items that need a paid step, a group membership, or do not exist (17, 33, 34): **31 / 37 = 84%** of reachable items.

**Coverage is not 100%.** The largest decision-relevant gaps are:
- AutoScientist price
- Visualize hands-on
- judging metric definition
- base-model licences

---

**Phase 1.5 is complete. Stopping here.** Phase 2 needs your explicit authorization, and any paid operation needs separate approval.
