> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/08_GRANTS_AND_CREDIT_ECONOMICS.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Budget is 2,300 credits (user dashboard), superseding 1,000/1,250 (#5).
> - Inference example ≈0.11 credits ≈ $0.11 (#26).

---

# 08 — Grants & Credit Economics

Accessed 2026-11-20. **The 1,250-credit figure is user-provided evidence (screenshot: "1,000 credits + 250 credits"), not a verified balance.** It can be verified at zero cost with any `estimate=True` call, which returns `available_credits`.

## 1. Credit sources

| Source | Amount | Evidence | Label |
|---|---|---|---|
| Hackathon allocation | 1,000 | Event page, participation guidelines | VERIFIED (page) |
| Bonus | +250 | Screenshot text; event page also says "No additional credits will be provided" | CONFLICTING |
| Social-post bonus | unspecified | Event page FAQ mentions credits for posting | CONFLICTING with the line above |
| Monthly top-up | "each month new credits are added" | Docs FAQ | VERIFIED wording; amount and plan UNKNOWN |
| Voucher on AutoScientist create | `voucher` parameter exists | API reference | VERIFIED (field); none known to have been issued for this event — UNKNOWN |
| Expiry | Credits never expire | Docs FAQ | VERIFIED |

## 2. Grant & support programs

| Program | Who qualifies | What it gives | Fit for this challenge |
|---|---|---|---|
| Research Grant Program | Academics / researchers worldwide, rolling; work must be open science or lead to publication | Free platform access (size UNKNOWN) | Low within 4 weeks. Approval time UNKNOWN. A participant who is not an academic likely does not qualify (INFERRED). |
| Public-sector grant | Governments / public institutions | Access | Not applicable |
| Adaption for Startups | Early-stage startups | Credits/support (amount UNKNOWN) | Only if the user has a startup. Applying solely for the challenge may breach the spirit of the event — ask the organizers. |
| Ambassador program | Community advocates (e.g., Carson Rodrigues) | Perks UNKNOWN | Long-term only |

**Recommendation:** do not plan around extra credits. Ask at AMA 1 (3 Dec) whether hackathon participants can get more credits or a voucher.

## 3. Price knowledge

| Operation | Price | Status |
|---|---|---|
| Expand block inside `adapt` | 1 credit / 100 rows, rounded up per block | VERIFIED (the only explicit unit price in the docs) |
| `augment` domain/general/similar | "billed on rows retrieved"; similar = "same rate" | Rate UNKNOWN; estimate mode exists |
| translate / localize | billed on output rows | Rate UNKNOWN; estimate mode exists |
| adapt (rephrase / completions / reasoning) | per row, depends on recipe | UNKNOWN; estimate mode exists |
| invent | "provisional", returns `estimated_credits` | UNKNOWN; estimate mode exists |
| extend_trajectories | billed like adapt | UNKNOWN; estimate mode exists |
| Forge | per page, exact quote before launch | UNKNOWN until quoted |
| custom_evals | — | UNKNOWN; no estimate documented |
| get_evaluation (automatic) | appears to be included with adapt | INFERRED |
| AutoScientist create | — | **UNKNOWN. No API estimate.** The app order summary shows the exact cost before you confirm. |
| Inference (Responses API), per 1M tokens in / out | deepseek-v4-flash 0.045 / 0.14; gemma-4-31b-it 0.09 / 0.34; qwen3.5-397b 0.55 / 3.5; glm-5.2 1.40 / 4.40 | VERIFIED (docs models page) |
| Reads (list/get/status/download/models/recommend-hyperparams) | free | INFERRED (no billing mentioned) |

### Worked inference example (documentation-derived)
An LLM-judge pass over 1,000 test items at about 1,500 input and 300 output tokens each:
- On deepseek-v4-flash: 1.5M × 0.045 + 0.3M × 0.14 ≈ **0.11 credits**.
- On glm-5.2: ≈ 3.4 credits.

**Implication:** inference for judging or verification is effectively free compared with dataset and training operations. That makes heavy use of LLM-verifier and judge passes feasible.

## 4. Zero-spend price discovery plan (for Phase 2, requires your OK to create an API key)

1. `datasets.invent(estimate=True)` at 500 / 2,000 / 10,000 / 20,000 rows → price curve and `available_credits` (verifies the balance).
2. Same with `translate` at sample_rate 0.3 → marginal cost of multilingual.
3. `augment(estimate=True)` with domain/general rows → cost of padding toward 20k.
4. `adapt(estimate=True)` with and without reasoning_traces → cost of reasoning traces.
5. App: start an AutoScientist order, read the order summary, then **cancel before confirming**. This gives exact training cost for a small model at 1k / 5k / 20k rows.
6. `recommend_hyperparams` (free) to see what recipe is chosen per size.

## 5. Budget framework (schematic — numbers filled in after step 4)

```mermaid
pie title Suggested allocation of ~1,250 credits (planning shares, not prices)
  "Final dataset creation" : 30
  "Final AutoScientist run" : 30
  "Ablation / baseline run" : 20
  "Pilots & schema checks" : 8
  "Reserve for failure/retry" : 12
```

| Rule | Why |
|---|---|
| Never launch without an estimate (or an app order summary) | No surprises; 402 errors waste time |
| Pilot with 100–200 rows before any large invent | Catch schema/correctness problems cheaply |
| Keep ≥10–15% in reserve until submission | A failed run late in the window is the top time risk |
| One ablation is worth more than a second "bigger" run | C1/C2 need causal evidence, not scale |
| Use idempotency keys on every launch | Prevents double-billing on network retries |
| Use cheap hosted models for judging/verification | Costs about 1% or less of the budget |

## 6. Conflict: weekly challenges vs credit conservation

Weekly winners are chosen by **most tokens or credits used**. The page uses both words: CONFLICTING. This pulls directly against saving credits for the main prize.
- If **tokens** count and Responses API inference counts, the cheapest model (deepseek-v4-flash) costs about 0.045–0.14 credits per 1M tokens. High token volume would then be almost free. INFERRED, and it needs the organizers to confirm the metric.
- If **credits** count, any spend toward weekly prizes reduces the main project budget.
- Possible alignment (INFERRED): spend that is genuinely part of the project (dataset creation, verification passes, ablations) counts toward both goals. Wasteful spend just to rank should be avoided.
- **Open question for the organizers:** which metric counts, does inference count, and is the bonus 250 credits separate from the main budget?
