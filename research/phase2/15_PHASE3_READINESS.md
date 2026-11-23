# 15 — Phase 3 Readiness

## Status: READY to start zero-cash implementation once you approve C01. NOT yet ready for any paid operation.

## Approvals needed from you

| # | Decision | Cost |
|---|---|---|
| A1 | Approve C01 as primary (C02 fallback, C03 alternative), subject to gate G1 | 0 |
| A2 | Approve the zero-cash build (spec, generator, verifier, dev/test sets) in a new `project/` folder | 0 |
| A3 | Approve local model downloads for E1 (Ollama: qwen3.5:4b, gemma3:4b, llama3.2:3b; ~3 GB each, one at a time; 17 GB disk free) | 0 credits |
| A4 | You create an Adaption API key in the app (Settings → API keys) and place it in `.env`. I must not create keys. | 0 |
| A5 | Approve sending the organizer questions: weekly metric (02 §4) + eligibility/licence/metrics (phase1_5/01 §6, Q1–Q11) | 0 |
| A6 | Per-operation approvals for E2 (≈3 credits) and E3 (≤60 credits) | ≤63 credits |
| A7 | Approve Post A text | 0 |

## Credit plan to the finish (proposal; balance 2,550)

| Bucket | Credits |
|---|---|
| Week 1 (E2, E3, Visualize) | ≤150 |
| Price discovery: first AutoScientist SFT (E4) | as quoted by the first run; cap 200 |
| Ablations (E5) + DPO (E6) + seed rerun (E7) | ≤700 |
| Final training | ≤300 |
| Evaluation extras (custom rubric eval, hosted judges) | ≤50 |
| **Reserve (untouchable until 15 Dec)** | **≥1,150** |

## Open unknowns (by impact)
1. **Headroom** (E1). Decides the go/no-go.
2. **AutoScientist cost per run.**
3. **Weekly "tokens" definition.**
4. **Output licence on the Free plan.**
5. What the judges' "evaluation metrics" are.
6. Official CBIC notification text for the rate table. Must be read before generating labels.
