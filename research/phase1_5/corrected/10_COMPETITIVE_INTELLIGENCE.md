> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/10_COMPETITIVE_INTELLIGENCE.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Leaderboard URL /auto-scientist-leaderboard; 12,789 runs, 516 ranked (#18).
> - Metric semantics partly resolved (#19).
> - PolyChart details expanded (#29); see phase1_5/06.

---

# 10 — Competitive Intelligence

## Sources
- Hugging Face API searches (tags "autoscientist" and "adaption")
- adaptionlabs.ai/leaderboard
- carsonrodrigues.com/adaption-autoscientist
- hackindia.org challenge page
- Adaption blog (challenge announcements)
- HackCulture event page (registration count)

All accessed 2026-11-20. Counts are snapshots.

## 1. Field size
- HackCulture: **7 registrations, 165 impressions** on 2026-11-20 (VERIFIED, page). The final field is UNKNOWN. Past Adaption challenges on HackIndia drew far more. With 27 days left, expect many more registrations, but a small fraction usually submits (INFERRED from typical hackathon patterns).
- Single theme and individual-only entries mean every entrant competes directly against everyone else.

## 2. What already exists publicly (prior Adaption challenge outputs)

| Cluster | Examples (HF, tagged) | Typical pattern | Weakness observed |
|---|---|---|---|
| Finance QA | several "autoscientist" finance models/datasets | Invent/adapt → AutoScientist → LoRA upload | Thin model cards; no independent eval; low downloads |
| Chart / data-viz QA | PolyChart (winner), others | Programmatic labels | Strong when labels are computed |
| Medical | medical QA adapters | Invent medical subdomain | Correctness unverified; safety risk |
| Legal | contract / legal QA | Invent legal | Same |
| General instruction | Alpaca-style adapters | Runbook copy | No originality |

Snapshot: about 23 HF models and 36+ datasets tagged "autoscientist", and 40+ tagged "adaption". Most have under 100 downloads. Many cards show only the platform win rate. (CORROBORATED by spot-checking; exact numbers move daily.)

## 3. Leaderboard (adaptionlabs.ai/leaderboard)
- About 479 runs. Metrics: Domain Win Rate, Task Win Rate, Normalised Score, Percentile. **Definitions not published.**
- Top runs: large models (Mixtral-8x7B, Nemotron Super 120B, Llama-3.3-70B) with 10k–60k rows. Normalised score is about +1.7 to +2.4.
- An Indian participant ("Carson") appears near the top.
- Implication: if judges look at platform metrics, large models with lots of rows dominate. But the HackCulture rules ask for **measurable improvement over baseline**, which we can demonstrate on our own test set with a small model. (INFERRED)

## 4. Winner case study — PolyChart (Carson Rodrigues)
**Result:** AutoScientist Challenge Part 2, 1st place in Data & Visualization, $4K.

| Element | What they did | Why it likely won (INFERRED) |
|---|---|---|
| Problem | "How much does this chart lie?" Predict the lie factor of misleading charts | Concrete, memorable, socially relevant |
| Labels | Computed **programmatically and exactly** (Tufte's lie factor), not judged by an LLM | Ground truth judges can trust |
| Real-world set | "Deception Atlas": 20 real misleading charts | Shows real-world applicability beyond synthetic data |
| Volume of experimentation | 200+ fine-tunes via an open-source headless client | Technical depth, tooling contribution |
| Release | Kaggle notebooks, live demo, LinkedIn/X posts | Open-release quality and visibility |
| Community | Became an Adaption ambassador | Recognised by Adaption; likely a returning competitor here |

**Pattern to learn from (not copy):** verifiable labels + real-world test set + very visible release + tooling that helps others.

## 5. Typical weaknesses of competitors (our openings)
1. Reporting only AutoScientist's self-referential win rate.
2. No held-out test set; train and test drawn from the same generator.
3. No ablation showing the dataset caused the improvement.
4. Thin or template model cards; LoRA uploaded without loading instructions.
5. No use of Visualize (it is app-only, so few will document it).
6. Generic domains (finance QA, medical QA) with no clear user.
7. No error analysis or failure taxonomy.
8. No demo; judges cannot try the model.
9. Credits spent early on a large run, leaving none for corrections.

## 6. Likely strong rivals
- Returning winners and ambassadors (e.g., Carson): they already know the tooling well, have headless clients, and have audiences.
- ML professionals (the event is "aimed at working professionals").
- Anyone with academic access to GPU compute.

## 7. Differentiation levers (descriptive, no choice made)

| Lever | Evidence it matters |
|---|---|
| Independent, pre-registered evaluation | Rules C1; Adaption's own research emphasises held-out sets |
| Dataset science (diversity, correctness, ablation) | Rules C2; Invent and agentic-checklist research |
| Clear real-world user and impact | Rules C3; PolyChart's Deception Atlas |
| Deep and documented use of all three pillars, including Visualize | Rules C4 explicitly names Visualize |
| Release excellence (model card, notebook, demo Space) | Rules C5; PolyChart |
| Small model beats larger one at lower cost | Hooker's "Slow Death of Scaling"; Tiny AutoScientist |
