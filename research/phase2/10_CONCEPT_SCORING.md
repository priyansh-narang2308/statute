# 10 — Concept Scoring

- **Scale:** 1–5 on the 11 required dimensions. Totals are computed by script.
- **Basis:** judgement informed by files 04–09. **Headroom scores are hypotheses until E1.**
- **Confidence:** medium-low for all cells (no experiments run yet).

**Column key:**
- Sig — significance
- Orig — originality
- Data — dataset potential
- Head — headroom
- GT — ground truth
- Integ — Adaption integration
- Eval — evaluation quality
- Feas — feasibility
- Demo — demonstration
- Lic — licence / release
- Zero — zero-cash

| Concept | Sig | Orig | Data | Head | GT | Integ | Eval | Feas | Demo | Lic | Zero | **Total /55** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **C01 GST invoice auditor** | 5 | 4 | 5 | 4? | 5 | 4 | 5 | 4 | 5 | 5 | 5 | **51** |
| C02 Claim-vs-table checker | 4 | 3 | 4 | 4? | 5 | 4 | 5 | 4 | 4 | 4 | 5 | 46 |
| C04 Unit-consistency checker | 3 | 3 | 5 | 4? | 5 | 3 | 5 | 4 | 3 | 5 | 5 | 45 |
| C12 Limitation-deadline calculator | 3 | 4 | 4 | 4? | 5 | 3 | 5 | 4 | 3 | 5 | 5 | 45 |
| C03 Scheme eligibility reasoner | 5 | 5 | 3 | 4? | 3 | 4 | 3 | 3 | 5 | 4 | 5 | 44 |
| C05 Stat-reporting checker | 4 | 4 | 4 | 4? | 5 | 3 | 5 | 4 | 3 | 3 | 5 | 44 |
| C06 Text-to-SQL | 3 | 1 | 4 | 3 | 5 | 3 | 5 | 4 | 3 | 4 | 5 | 40 |
| C07 IaC policy explainer | 3 | 2 | 4 | 3 | 5 | 3 | 4 | 4 | 3 | 4 | 5 | 40 |
| C10 Bank statement reconcile | 3 | 2 | 4 | 3 | 4 | 3 | 4 | 4 | 3 | 4 | 5 | 39 |
| C13 Abstention QA | 4 | 2 | 4 | 3 | 4 | 3 | 4 | 4 | 2 | 4 | 5 | 39 |
| C08 Plain-language notices | 4 | 3 | 3 | 3 | 2 | 4 | 2 | 4 | 4 | 4 | 5 | 38 |
| C11 Trial eligibility logic | 4 | 4 | 3 | 4 | 2 | 3 | 2 | 2 | 3 | 5 | 5 | 37 |
| C09 Hinglish scam detector | 5 | 3 | 2 | 3 | 2 | 4 | 2 | 3 | 4 | 3 | 5 | 36 |

## Sensitivity (script output)

| Weighting | Top 5 |
|---|---|
| Equal | C01 51 · C02 46 · C04 45 · C12 45 · C03 44 |
| Evidence ×2 (Head, GT, Eval) | C01 65 · C02 60 · C04 59 · C12 59 · C05 58 |
| Story ×2 (Sig, Orig, Demo) | C01 65 · **C03 59** · C02 57 · C05 55 · C12 55 |
| Feasibility ×2 (Feas, Lic, Zero) | C01 65 · C02 59 · C04 59 · C12 59 · C03 56 |

**Result:**
- **C01 ranks first under all four weightings, by a 5–6 point margin.**
- C02 is second in three of the four.
- C03 is second when story is weighted.

**Shortlist:**
- **C01** (primary candidate)
- **C02** (fallback: the same verifier-first methodology, lowest risk)
- **C03** (alternative: highest impact/story, highest risk)

**Caveat:** the "?" headroom cells could change everything. A strong base result in E1 would lower C01 by 2–3 points.
