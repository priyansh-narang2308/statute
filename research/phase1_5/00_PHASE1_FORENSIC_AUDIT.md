# 00 — Phase 1 Forensic Audit

Audit date: 2026-11-23. Method:
- Each Phase 1 claim was re-checked against primary sources fetched again on 2026-11-23:
  - the rendered event page (in a real browser), including its JSON-LD and meta tags
  - the HackCulture T&C
  - the official OpenAPI spec in `github.com/adaptionlabs/adaption-api-docs/spec/openapi.json` (v0.1.28, commit 2026-11-22)
  - the docs `llms-full.txt`, re-fetched
  - the original Invent paper (arXiv:2610.01674)
  - the live leaderboard
  - official repos: runbooks (notebook code), Claude plugin (skills, `.mcp.json`)
  - competitor model cards and the PolyChart author's client repo
- The original Phase 1 reports are preserved unchanged in `research/`.
- Corrected copies of the most-affected reports are in `research/phase1_5/corrected/`.
- The change log is in [13_SOURCE_LEDGER_AND_CHANGELOG.md](13_SOURCE_LEDGER_AND_CHANGELOG.md).

**Classes:** VERIFIED · CORROBORATED · INFERRED · UNKNOWN · CONFLICTING · INCORRECT.
**Severity:**
- **Critical** — would mislead a project decision
- **High** — wrong fact in a decision-relevant area
- **Medium** — wrong or missing detail
- **Low** — cosmetic or stale

## A. Findings table

| # | Existing report | Finding | Class | Severity | Evidence | Required correction |
|---|---|---|---|---|---|---|
| 1 | 01 §1.1 row 13; 01 §1.3; 13 U11; 15 | "Finalists present live to Adaption's judges on 19 Dec" — the current page **does not say this**. 19 Dec is now titled "Announcement of Top 10 Performers": top 10 announced "with their evaluation scores made available for review. From these, Adaption will select the top 3 winners **based on its evaluation metrics**." | INCORRECT (now) | **Critical** | Rendered event page, Schedule, 2026-11-23 (page `article:modified_time` 2026-11-20T18:52Z, after the Phase 1 capture) | Remove "live presentation" as a known requirement. Top-3 selection is metric-based; the format of "evaluation metrics" is UNKNOWN. Ask the organizers. |
| 2 | 01 row 20, discrepancy table; 13 U9 | Prize "$1,500/$1,000/$500, $3K" vs ₹3,00,000. The page now shows **₹1,50,000 / ₹1,00,000 / ₹50,000 cash, "₹3L prize pool"**, and the dollar figures are gone. | INCORRECT (now resolved) | High | Event page, Prizes section and sidebar "Total Prizes ₹ 3,00,000" | Prize currency = INR |
| 3 | 01 row 10 | The timezone proof cited `2026-12-21T18:29:00Z ↔ "21 Dec 11:59 PM"` next to the 17 Dec deadline. That timestamp is the schema.org **Event `endDate`** (overall event end, after winner day), **not the submission deadline**. The deadline **17 Dec 2026 23:59 IST = 2026-12-17T18:29Z** comes from the rendered text plus the +05:30 offset, which is proven by `startDate 2026-11-19T12:30:00Z` ↔ "19 Nov 2026, 06:00 PM". | Mis-cited (conclusion correct) | High | JSON-LD Event, `event:end_time` meta, schedule text | Separate event end from submission deadline (done in 01_COMPETITION_VERIFICATION) |
| 4 | 01 sidebar; 10 §1 | "7 registrations, 165 impressions". Now **474 registrations, 2,613 impressions**. | Outdated | High | Event page sidebar, 2026-11-23 | The field is large. Competitive-density assumptions must change. |
| 5 | 08; 12; 13 U1; 15 | Budget planned for 1,000–1,250 credits. The user now reports the dashboard shows **2,300 credits, 1 credit = $1, never expire**. | Outdated | **Critical** | User-provided dashboard evidence, 2026-11-23 (not independently viewed) | Re-plan the budget (10_RESOURCE_AND_CREDIT_STRATEGY) |
| 6 | 04, 07, 13 U15, 14 | The Invent paper was cited as `alphaxiv.org/abs/2609.invent-a-dataset-zero-seed` and marked unread. The original is **arXiv:2610.01674** (v2, 18 Oct 2026); the alphaXiv link is the blog's mirror link. | Missing primary source | **Critical** | arxiv.org/abs/2610.01674 | Read in full → 02_INVENT_PAPER_FORENSIC_ANALYSIS |
| 7 | 04 §5, 07, 00 | "Models trained on 20k Invent rows won 54%" presented as general | INCORRECT generalization | **Critical** | Paper §3.5, A.6, Fig. 10: 54% is **Llama-3.3-70B only**; Gemma-4-31B 41%; **Qwen3.5-9B: untuned base 44% > Invent fine-tune 38%**. Other generators' fine-tunes lost to the base on Gemma and Llama. | Add caveat: fine-tuning on synthetic data can underperform the base |
| 8 | 04 §6; 08 | DCScore settings: "runbook uses all-mpnet-base-v2, τ=0.1". True for the runbook, but the paper uses the **Qwen-3-4B embedding** model (τ = 0.05 in Fig 1, 0.1 elsewhere). Numbers are not comparable. | Incomplete | Medium | Paper §2.2 | Note the discrepancy |
| 9 | 04 §1 | "Invent is retrieval + generation" | INFERRED (unchanged) | Low | API spec: `dataset_prompt` "Drives the semantic search that selects rows". The paper discloses **no** mechanism. | Keep INFERRED; add that the paper is silent |
| 10 | 04 / 07 | Missed: the paper reports Invent is **weakest on relevance / spec adherence** (7.47 vs Claude Opus 5 8.86, GLM-5.3 8.66) | Missed detail | High | Paper §3.4, Fig. 6b | Spec-adherence verification becomes a hard requirement |
| 11 | 06 §B; 13 D | "openapi.json — 404, not published" | INCORRECT | High | The full spec is public in `adaptionlabs/adaption-api-docs/spec/openapi.json` (288 KB, v0.1.28) plus `openapi.stainless.yml`. Only the docs-site path 404s. | Use the spec as the authoritative contract |
| 12 | 05 §3, 06 §E, 13 R10 | Hyperparameter-range conflict "docs 1–5 epochs vs skill 1–20" left unresolved | Resolved | High | OpenAPI `PublicAutoScientistHyperparamsDto`: `n_epochs` 1–20, `learning_rate` 1e-8–1e-2, `lr_scheduler_type` ∈ {linear, cosine} (**no `constant`**), `scheduler_num_cycles` 0–4, `dpo_beta` 0.05–0.9, `rpo_alpha` and `simpo_gamma` mutually exclusive | Docs-page ranges are recommendations. The plugin skill's `constant` is stale or invalid. |
| 13 | 02, 05 §3 | "Batch size must be 'max'; other integers fail after acceptance" | CONFLICTING | Medium | The spec allows "'max' or an integer of 1 or more", with a range dependent on model, LoRA/full and SFT/DPO. The docs guide says only one valid value. | Use `"max"` (safe) and treat integers as risky |
| 14 | 06 §B | Forge launch path given as `POST /datasets/{id}/preprocessing` | INCORRECT | Medium | Spec: `POST /api/v1/datasets/{dataset_id}/launch-preprocessing` | Fix |
| 15 | 05, 06, 13 | Missed: **HTTP 403 "Fine-tuning is not available on your current plan"** on AutoScientist create | Missed | High | Spec, `POST /autoscientist` responses | Verify that the plan permits training before Phase 2 (free: app UI or ask the organizers) |
| 16 | 05 | Missed: augmentation caps — `augmentation_domain_rows` ≤ **40,000**, `augmentation_general_rows` ≤ **50,000** | Missed | Medium | Spec | Add |
| 17 | 05; 13 | Missed: **5 concurrent fine-tunes** cap; launching onto a busy dataset returns the existing job; `eval_failed` reads as in-flight | Missed (third-party) | Medium | Carson Rodrigues' client README (2026-08-18), observed at volume. Not official. | Add as CORROBORATED-by-third-party |
| 18 | 10 §3, 14 | Leaderboard URL given as `adaptionlabs.ai/leaderboard`; "~479 runs" | INCORRECT | High | Correct URL `/auto-scientist-leaderboard`. It shows **12,789 submitted runs, 40 domains, 516 ranked entries** (2026-11-23). "479" was probably a misread of the ranked count at the time. | Fix |
| 19 | 05 §5, 10 §3, 13 U13 | "Leaderboard metric definitions UNKNOWN" | Partly resolved | High | (a) The agentic-checklist blog says models were "scored on win rate… using the **domain-specific test sets from the AutoScientist Leaderboard**". (b) The PolyChart client README: the platform computes an on-dataset (displayed) win rate **and** a separate held-out category win rate (`domain_eval`), and **they can move in opposite directions**. | Domain Win % ≈ held-out domain test set (CORROBORATED). Task Win % ≈ on-dataset win rate (INFERRED). Normalised score still UNKNOWN. |
| 20 | 01 §1.2, 11 | "No held-out test set from Adaption in this challenge" | Still VERIFIED for the rules, but incomplete | High | The platform runs held-out domain evals internally (finding 19). The judging page now says Adaption selects winners "based on its evaluation metrics". | Platform held-out metrics may matter in judging (INFERRED). Ask. |
| 21 | 07, 05 §5 | MLCR (58.1→75.2%) presented as an AutoScientist result with "stack auto-configuration, not only fine-tuning" | INCORRECT | Medium | MLCR blog: "we restrict AutoScientist optimization solely to… everything **except the model weights**" | MLCR is **not** evidence for fine-tuning gains |
| 22 | 09 §3 | Plugin skills "enforce estimate-first, confirmation before spend" | Overstated | Low | Skills say "estimate first" (invent, dataset). The training skill says only "Training runs consume credits". No explicit user-confirmation step. | Correct wording; our own process must enforce confirmation |
| 23 | 13 D, 14 | ToS "content in an iframe / JS-rendered" | INCORRECT explanation | Low | Browser 2026-11-23: no iframe, no content requests; the page renders only the nav (54 chars) | Still unreadable; the cause is an empty page, not an iframe |
| 24 | 01 discrepancy "Eligibility" | "Probably open to all (INFERRED)" | Re-graded UNKNOWN | High (if the user is a student) | Page: "aimed at working professionals" (no exclusion stated). JSON-LD audience: "Developers, Students, Professionals, Innovators" (platform template, low weight). HackCulture T&C: 18+, or 13–18 with consent. No explicit student exclusion found. | Do not infer. Ask the organizers if relevant. |
| 25 | 06 §B, 02 | Responses API: "Web search and code execution are upcoming" | Outdated | Medium | Docs re-fetched 2026-11-23: hosted `web_search` and `code_execution` (Python/JS/TS/Bash sandbox, no network) are now live | Update. Useful for verification pipelines; billing UNKNOWN. |
| 26 | 08 §3 | Inference example "≈0.11 credits for 1,000 judged items" | VERIFIED arithmetic | — | 1.5M×0.045 + 0.3M×0.14 = 0.0675+0.042 = 0.1095 | Now ≈ $0.11 given 1 credit = $1 |
| 27 | 05 §4, 11 | Suggested evaluating ≤9B models locally as the default plan | Incomplete | High | Leaderboard top-50: dominated by Llama-4-Scout (109B MoE), Nemotron Super, Llama-3.3-70B, Mixtral. Small models (Qwen3-4B-base) do appear at ranks 6, 8, 20, 22. The Invent paper shows small strong bases may not improve. | Model choice is a real trade-off. See 11_OPPORTUNITY_SCORING. |
| 28 | 07 | Missed: augmentation evidence. Third-party paired study: augmentation improved held-out category on **13/13 seeds, mean +14 pts (sign test p=0.0002)**; Adaption's "+16 from crossing 20k" reproduced at +17.4 | Missed | High | PolyChart model card plus client README; Zenodo preprint 10.5281/zenodo.21939799 (not opened) | Add. Augmentation to about 20k is evidence-backed on platform metrics. |
| 29 | 10 §4 | PolyChart summarized as "200+ fine-tunes, 20-chart Deception Atlas" | Incomplete | Medium | The cards show **failure-weighted composition** (base scored cell-by-cell, data weighted to hard cells), an **independent verifier sharing no code with the generator**, a **public retraction** of a wrong claim, and held-out vs on-dataset reporting | Expand in 06_COMPETITOR_FORENSICS |
| 30 | 12 V11; 08 §6 | Weekly winner metric (tokens vs credits) | Still CONFLICTING | Medium | Image "Most tokens used"; Prizes text "top Adaption credit usage" | Unchanged; Week 1 is live now (23–28 Nov) |
| 31 | 01 discrepancy "AMA 1" | "held just after the submission window opens" (Dec 3, while the window opens Dec 10) | Still CONFLICTING | Low | Event page | Unchanged |
| 32 | 00 coverage | 71% coverage; the Invent paper was the largest gap | VERIFIED method; now superseded | — | — | New coverage in 12_PHASE_1_5_FINAL_VERDICT |

## B. Claims that survived re-verification (sample)
- Submission deadline: **17 Dec 2026 23:59 IST**.
- The submission window opens 10 Dec 18:00 IST.
- Submissions are immutable.
- Kaggle and HF links are required; GitHub is optional.
- Rules §3: open weights on both platforms, plus a model card, documentation and reproducibility.
- The five criteria, with wording unchanged.
- Individual participation.
- Dataset `publish` → 501. The spec still lists `501 Publishing is not yet available`.
- AutoScientist has **no estimate**: the spec request has no `estimate` field.
- `target_win_rate` 0.5–1; `max_iterations` 1–5.
- Invent `estimate=true` returns `estimated_credits` and `available_credits`; "Invent pricing is still provisional".
- Expand inside adapt costs 1 credit per 100 rows (docs).
- The runbooks never evaluate the trained model independently. Their notebooks stop at `best_win_rate` and download (VERIFIED from code).

## C. Overall accuracy judgment
- Phase 1 was **broadly accurate on platform mechanics**, and strong on the API surface.
- It was **materially wrong or stale on competition logistics** (prize currency, presentation format, field size, budget). The event page itself changed on 20 Nov, which explains part of this.
- It had **one critical research gap**: the Invent paper was unread, and its key negative result was missed.
- Of 32 audited items:
  - 9 were INCORRECT (2 of them now resolved by page changes)
  - 9 were missed details
  - 5 were outdated
  - 3 were overstated or mis-cited
  - the rest held up

Details are in the corrected copies and the change log.
