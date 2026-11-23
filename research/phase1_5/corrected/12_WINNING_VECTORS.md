> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/12_WINNING_VECTORS.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Rescore under 2,300 credits and Qwen-9B/5-concurrent findings; superseded by phase1_5/11 (#5, #7, #17, #27).

---

# 12 — Winning Vectors (opportunity areas, NOT a project selection)

These are **families** of opportunity. Each is scored 1–5, where 5 is best. For Time Risk and Credit Efficiency, 5 means low risk or low cost. Scores are my judgment, based on files 01–11. Every score is INFERRED, and its confidence is shown separately. **No winner is chosen. Phase 2 decides.**

**Scored dimensions:**
- **Feas** — technical feasibility in 27 days, solo
- **Orig** — originality vs the existing field
- **Data** — feasibility of building a high-quality dataset with Invent/Adapt
- **Meas** — ability to show measurable improvement objectively
- **Integ** — depth of integration with Adaptive Data + AutoScientist + Visualize
- **Demo** — demo potential
- **Mem** — memorability for judges
- **Cred** — credit efficiency
- **Time** — time risk

## Scoring matrix

| # | Vector | Feas | Orig | Data | Meas | Integ | Demo | Mem | Cred | Time | Total /45 | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | **Verifiable-label tasks**: labels computed by code, so the test is exact | 5 | 3 | 4 | 5 | 3 | 4 | 4 | 4 | 4 | 36 | High |
| V2 | **Small model beats a big one** (Tiny AutoScientist; quality per credit) | 4 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 34 | Med-High |
| V3 | **Multilingual / low-resource language** (translate/localize; India-relevant) | 3 | 4 | 3 | 3 | 4 | 4 | 5 | 3 | 3 | 32 | Medium |
| V4 | **Multi-turn context retention** (Extend Trajectories) | 3 | 5 | 3 | 3 | 4 | 3 | 4 | 3 | 2 | 30 | Medium |
| V5 | **Documents → structured JSON extraction** (Forge + Blueprint + schema validation) | 4 | 3 | 4 | 5 | 5 | 4 | 3 | 3 | 3 | 34 | Med-High |
| V6 | **Spec / policy compliance** (Blueprint as a behavioral contract; checker-scored) | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 4 | 4 | 34 | Medium |
| V7 | **Rigorous dataset science** (ablation, checklist filtering, diversity metrics) — an overlay on any task | 4 | 4 | 4 | 5 | 4 | 3 | 4 | 3 | 3 | 34 | High |
| V8 | **Calibrated abstention / "I don't know"** (refusal precision, calibration) | 3 | 5 | 3 | 4 | 3 | 4 | 4 | 4 | 3 | 33 | Medium |
| V9 | **Release excellence** (model card, Kaggle notebook, HF Space demo, merged weights) — an overlay | 5 | 2 | – | – | 2 | 5 | 4 | 5 | 4 | n/a (overlay) | High |
| V10 | **Visualize genuinely in the loop** (coverage/imbalance → corrective expansion) — an overlay | 3 | 4 | 4 | 2 | 5 | 4 | 4 | 4 | 3 | n/a (overlay) | Low-Med (app-only, capabilities known only from the blog) |
| V11 | **Cheap hosted LLM verifiers/judges** (Responses API) for filtering and evaluation — an overlay | 5 | 3 | 4 | 3 | 4 | 2 | 2 | 5 | 4 | n/a (overlay) | Med-High |

## Notes per vector

- **V1 Verifiable labels.** This is the proven winning pattern (PolyChart). It turns C1 into a clean, exact metric. Originality depends entirely on the domain chosen. Risk: if Invent produces the labels, they may be wrong, so recompute labels in code.
- **V2 Small beats big.** Matches Hooker's thesis and Tiny AutoScientist. It can be evaluated on free GPUs. But the app warns that small models can show flat win rates, so tension exists.
- **V3 Multilingual.** A company priority (AI Singapore, 242 languages) and an earlier challenge criterion ("under-resourced language"). Evaluation is hard without native speakers, and machine-translation artifacts are a risk.
- **V4 Multi-turn.** Extend Trajectories is API-only and underexplored, so originality is likely. Evaluation harness and data shaping are harder, so time risk is high.
- **V5 Documents → JSON.** The deepest pillar integration (Forge → Adapt/Blueprint → AutoScientist). Schema-validity and field-F1 are objective. Forge cost is per page and unknown. Many enterprise users need this.
- **V6 Spec compliance.** Blueprint as a contract is measurable with checkers. Risk: judges see it as generic.
- **V7 Dataset science.** Directly targets C1 and C2. It can stack on V1, V2, V5 or V6. Its cost is one extra AutoScientist run for the ablation.
- **V8 Calibrated abstention.** High originality and real-world value (hallucination). Needs careful metrics: selective accuracy and coverage curves.
- **V9 Release excellence.** Required for C5. It differentiates because many competitors do it poorly. Cheap.
- **V10 Visualize.** C4 names it explicitly, and most competitors will skip it. Unknowns: what it can export as evidence (screenshots?) and whether it changes data or only shows it.
- **V11 Hosted verifiers.** Very cheap. Enables checklist-style filtering like Adaption's research. May also help the weekly token challenge, if inference counts (UNKNOWN).

## How vectors combine (observation, not a decision)

```mermaid
flowchart LR
  subgraph Core task options
    V1[V1 verifiable labels]
    V2[V2 small beats big]
    V3[V3 multilingual]
    V4[V4 multi-turn]
    V5[V5 doc→JSON]
    V6[V6 spec compliance]
    V8[V8 abstention]
  end
  subgraph Overlays applicable to any core
    V7[V7 dataset science / ablation]
    V9[V9 release excellence]
    V10[V10 Visualize in loop]
    V11[V11 hosted verifiers]
  end
  V1 & V2 & V3 & V4 & V5 & V6 & V8 --> V7 --> V9
  V10 --> V7
  V11 --> V7
```

The highest-scoring pattern is structural rather than tied to one domain:
1. One core task with an objective metric (V1, V5 or V6).
2. On a small, evaluable model (V2).
3. With all overlays applied (V7, V9, V10, V11).
4. Optionally with a multilingual dimension (V3) for memorability.

**Phase 2 must choose the domain and the user** — this file does not.

## Questions that decide between vectors in Phase 2
1. What does a free estimate say Invent costs at 2k / 10k / 20k rows? This bounds dataset size, and therefore which models are viable.
2. What is the AutoScientist cost for a ≤9B model (from the app's order summary)? This bounds the number of runs, and therefore whether the ablation (V7) is possible.
3. Which domain lets us compute labels or verify outputs in code?
4. Who is the real user, and can we get 20–100 real-world test examples?
5. Does Visualize export anything we can show as evidence?
