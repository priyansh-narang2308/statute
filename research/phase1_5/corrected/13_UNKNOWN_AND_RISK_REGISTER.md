> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/13_UNKNOWN_AND_RISK_REGISTER.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - U1 budget resolved (2,300). U9 prize currency resolved. U11 presentation: no longer stated. U13 partly resolved. U15 paper read. Spec not 404 (#11). ToS: empty page, not iframe (#23).

---

# 13 — Unknowns & Risk Register

## A. Critical unknowns

| ID | Unknown | Impact if wrong | How to resolve | Cost |
|---|---|---|---|---|
| U1 | Exact credit balance (1,000 vs 1,250) | Budget plan | Any `estimate=True` call returns `available_credits` | Free (needs API key) |
| U2 | AutoScientist run cost per model and row count | Number of runs, ablation feasibility | App order summary, then cancel before confirming | Free |
| U3 | Invent price per row (provisional) | Dataset size | `invent(estimate=True)` | Free |
| U4 | Judging weights across C1–C5 | Where to invest effort | Ask at AMA 1 (3 Dec) / email | Free |
| U5 | Must the **dataset** also be published, or only weights? | Release scope | Ask the organizers; publish both regardless (safe) | Free |
| U6 | Is a LoRA adapter acceptable as "open weights", or are merged weights expected? | Release format | Ask; plan to provide both if the license allows | Free |
| U7 | Visualize capabilities and evidence export | C4 score | Log into the app and inspect it (read-only) | Free |
| U8 | Weekly challenge metric (tokens vs credits; does inference count?) | Giveaway strategy vs budget | Ask the organizers | Free |
| U9 | Prize currency ($3K vs ₹3,00,000) | None on strategy | Ask | Free |
| U10 | Bonus credits for social posts: yes or no? | Budget | Ask | Free |
| U11 | Finalist presentation format and length (19 Dec) | Demo prep | Ask | Free |
| U12 | Whether `get_evaluation` / `custom_evals` run on invented datasets | Use of the platform's quality evidence | Small pilot or ask | Small |
| U13 | Leaderboard metric definitions | Whether to cite them | Ask at AMA | Free |
| U14 | Terms of Service content (page not readable by static fetch or the browser iframe) | IP / licensing obligations | Read manually in a browser | Free |
| U15 | Invent paper methodology (alphaxiv PDF not opened) | How to evaluate Invent data credibly | Read the paper in Phase 2 | Free |
| U16 | Base-model licenses (Llama and Gemma custom; Qwen Apache-2.0 INFERRED) | Redistribution of merged weights | Read the HF model cards | Free |
| U17 | Kaggle model upload process (account and phone verification likely — INFERRED) | Submission blocker | Verify the account early | Free |
| U18 | Queue time for AutoScientist runs near the deadline | Time risk | Run early; monitor | — |
| U19 | Plan per-launch row caps (invent / augment) | Dataset size | 400 error message or docs | Free |
| U20 | Whether judges re-run anything | Reproducibility effort | Ask | Free |

## B. Risk register

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Credits run out before the final run | Med | **Critical** | Estimates first; ≥12% reserve; one pilot before scaling |
| R2 | AutoScientist "succeeded" but no real improvement on independent test | Med | High | Frozen independent test; prompt-engineering baseline; report honestly |
| R3 | Small model gives flat win rate (app warning) | Med | High | Pilot on small row count; have a 7–9B fallback |
| R4 | Invent output has wrong labels / schema drift | High | High | Programmatic validation, recomputed labels, checklist filter |
| R5 | Test leakage (same generator, near-dups) | Med | High | Independent test source; dedupe checks; report counts |
| R6 | Late-run queue delays or failures near 17 Dec | Med | **Critical** | Final training done by ~13 Dec; submission drafted by 15 Dec |
| R7 | Immutable submission with mistakes | Low | High | Pre-submission checklist; submit about 24h early |
| R8 | Kaggle/HF upload problems (size, verification, license gating) | Med | High | Dry-run uploads early with a dummy private repo |
| R9 | Base-model license forbids redistributing merged weights | Low–Med | Med | Prefer Apache-2.0 base models or ship adapter-only with instructions |
| R10 | Docs inconsistencies cause 400s after acceptance (batch size, HP ranges) | Med | Med | Use `recommend_hyperparams`; batch_size "max"; avoid custom HPs unless needed |
| R11 | Weekly-challenge spending drains the main budget | Med | Med | Count only project-useful spend; confirm the metric first |
| R12 | Strong returning competitors (past winners, ambassadors) | High | Med | Differentiate on rigor, real users, Visualize, release quality |
| R13 | Overclaiming, so judges distrust the results | Low | High | Evidence labels, CIs, threats-to-validity section |
| R14 | Free GPU limits block local evaluation | Low–Med | High | Keep the model ≤9B; quantize; budget Kaggle hours |
| R15 | Rate limiting (429) during bulk operations | Low | Low | Backoff; idempotency keys |
| R16 | API key leak in a public notebook | Low | High | Env vars / Kaggle secrets; scan before publishing |

## C. Questions for the organizers (AMA 1 on 3 Dec, or support@hackculture.in)
1. Is the prize pool $3,000 or ₹3,00,000?
2. Is the allocation 1,000 or 1,250 credits? Are bonus credits available for social posts?
3. Must the training **dataset** be published on HF/Kaggle as well as the weights?
4. Is a LoRA adapter acceptable as "open weights", or are merged weights expected?
5. How are the five judging criteria weighted?
6. What evidence of Visualize use do judges expect (screenshots, exported charts)?
7. For weekly challenges: is the metric tokens or credits, and does Responses API inference count?
8. What is the finalist presentation format (live demo? slides? minutes)?
9. Will judges run our models or rely on our reported evaluation?
10. Can participants get an AutoScientist voucher or extra credits if a run fails for platform reasons?

## D. Pages that could not be accessed
| Page | Reason |
|---|---|
| adaptionlabs.ai Terms of Service | Content in an iframe / JS-rendered; static fetch returned under 120 bytes; browser innerText 54 chars |
| adaptionlabs.ai/pricing | 404 |
| docs sitemap.xml, openapi.json | 404 |
| github.com/Numi-Labs/adaption-python | 404 (private) |
| Invent paper (alphaxiv) | Not opened in Phase 1 (time budget) |
| External coverage of the HackCulture event | None found by web search |
