# 10 — Resource & Credit Strategy

## Basis
- **Balance: 2,300 credits, 1 credit = $1, credits do not expire.** VERIFIED on /app/plans, 2026-11-23 (Free plan). This supersedes 1,000 / 1,250.
- **Phase 1.5 spend: 0.**
- Labels used below:
  - **VERIFIED:** from docs or spec
  - **ESTIMATED:** our arithmetic from verified unit prices
  - **UNKNOWN:** no public price

## 1. Cost mechanisms by operation

| Operation | Price / mechanism | Quote available before spend? | Class |
|---|---|---|---|
| Responses API inference | Per 1M tokens, e.g. deepseek-v4-flash 0.045 in / 0.14 out; gemma-4-31b 0.09 / 0.34; qwen3.5-397b 0.55 / 3.50; glm-5.2 1.40 / 4.40 | Deterministic from tokens | VERIFIED (docs model table, re-fetched 2026-11-23) |
| Hosted `web_search` / `code_execution` tools | Not stated | No | UNKNOWN |
| Adapt (text) | Per-row; image-context rows 10 credits / 100 rows | `estimate=true` | VERIFIED (mechanism); text rate UNKNOWN until quoted |
| Expand block (inside adapt) | **1 credit / 100 rows**, rounded up; cap 100,000 | `estimate=true` | VERIFIED |
| Augment (curated-pool retrieval, `POST /datasets/{id}/augment`) | Separate operation, returns a new dataset; omitting counts returns the recommended fill **and its cost as a quote** | `estimate=true` | VERIFIED (mechanism); rate UNKNOWN |
| Translate / localize / extend-trajectories | Priced per run | `estimate=true` | VERIFIED (mechanism) |
| Invent | Billed on post-expansion rows; "pricing provisional, indicative" | `estimate=true` → `estimated_credits`, `available_credits` | VERIFIED (mechanism) |
| Forge preprocessing | Quote via `GET /preprocessing-credits`; launch **escrows** credits (`credits_escrowed`); 402 reserves nothing | Yes | VERIFIED |
| **AutoScientist training** | "uses training credits"; runtime is hours; `max_iterations` 1–5 (each iteration is a training cycle); `voucher` discount code accepted | **No `estimate` field** | Price UNKNOWN |
| Recommended hyperparameters | `recommend_autoscientist_hyperparameters` | — | Likely free (INFERRED) |
| Data-quality evaluation / custom evals | Not stated | No | UNKNOWN |
| Dataset publish | 501 (not available) | — | VERIFIED |
| Upload / download / status / leaderboard reads | No price stated | — | Free (INFERRED) |

**Key insight:** operations do **not** cost the same.
- Inference is about 4–5 orders of magnitude cheaper than any training-scale operation. For example, 0.16 credits for a full 3-model evaluation (ESTIMATED; see file 09).
- Data operations have quotes.
- Training is the only large unquoted cost.

## 2. How to discover the AutoScientist price with zero spend (for Phase 2, needs approval)
1. **App order summary: ruled out as zero-spend.** /app/autoscientist is gated behind an adapted dataset (file 14 A10). Reaching the order summary requires creating and adapting a dataset first. Adapt has a quote, so a small adapt could be priced before committing.
2. **Ask the organizers** (file 01, Q10 area) or ask in the AMA on 3 Dec.
3. **Third-party evidence:** none of the inspected sources states a per-run credit price. Carson ran during a free-launch window.
4. **A minimal probe run** (smallest valid dataset of 1,000 rows, smallest model, `max_iterations=1`, no augmentation). It costs credits and needs separate authorization. The balance delta gives the unit price. Info gain: very high.

## 3. Budget allocation (proposal, ESTIMATED; to be revised once the AutoScientist price is known)

| Bucket | Credits | % | Purpose |
|---|---|---|---|
| R0 — Price discovery probe | ≤ 75 | 3% | One minimal AutoScientist run to learn unit cost and job behaviour |
| R1 — Data construction (Invent / augment / adapt quotes) | 250 | 11% | Seed creation, augmentation to about 20K, all quoted first |
| R2 — Exploratory training (paired A/B, ≤5 concurrent) | 700 | 30% | Filtered vs random, base-model headroom, augmentation on/off |
| R3 — **Final training (protected)** | 700 | 30% | Final run(s) plus one re-run for seed variance |
| R4 — **Independent evaluation (protected)** | 150 | 7% | LLM-judge passes, hosting the tuned model if needed (price UNKNOWN), reruns |
| R5 — Contingency (untouchable until 15 Dec) | 425 | 18% | Failed jobs (`eval_failed`), re-submissions, price surprises |
| Weekly challenges | 0 dedicated | — | Only spend that is already part of R1/R2 and happens to fall in a weekly window |
| **Total** | **2,300** | 100% | |

**Rules:**
- R3 and R4 are reserved before any exploration. Exploration stops when R2 is exhausted.
- Every paid call:
  - gets a quote first (where one exists)
  - is logged in a ledger with operation, quote, actual charge, balance before and after
  - gets an explicit user approval per batch
- **Stop-loss:** if the measured AutoScientist run price is above about 150 credits per run, re-plan, because R2 then allows fewer than 5 runs and is underpowered.

## 4. Experiments ranked by expected information gain per credit (proposal)

| # | Experiment | Est. cost | What it resolves | Info gain |
|---|---|---|---|---|
| E0 | App read-only inspection (Visualize, launch dialog, plan) | 0 | Price, 403 plan gate, Visualize capability | Very high |
| E1 | Base-model headroom on our dev set via Responses API or local | <1 (ESTIMATED) | Whether fine-tuning can beat the base at all (G2) | Very high |
| E2 | Invent / augment quotes (`estimate=true`) | 0 (quotes are free, INFERRED; confirm) | Data cost | High |
| E3 | Minimal AutoScientist probe | ≤75 | Training unit cost; job/metric behaviour; whether `domain_eval` is visible | High |
| E4 | Paired filtered vs random at equal N | ~2 runs | Value of the verifier/checklist | High |
| E5 | Augmentation on/off (paired) | ~2 runs | Replicates a known effect; low marginal info | Medium-low (skip unless needed) |
| E6 | Seed-variance re-run of the final config | 1 run | Robustness claim | Medium |

## 5. Non-credit resources
- **Local compute:** this Mac. GPU class unknown/not checked. It is not suitable for 70B evaluation (INFERRED).
- **Kaggle free GPU** (T4/P100 quota): INFERRED available. Phase 1 marked it INFERRED; not verified for this account.
- **HF Hub hosting:** free for public repos.
- Kaggle uploads need the legacy 32-char API key; KGAT_ tokens are read-only (Carson's README). CORROBORATED-third-party.
