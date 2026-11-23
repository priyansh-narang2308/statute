# 03 — Research Paper & Post Analysis

All items were retrieved 2026-11-23. Invent has its own file: [02](02_INVENT_PAPER_FORENSIC_ANALYSIS.md).

**Important:**
- Apart from Invent (arXiv:2610.01674), **every Adaption "research" item is a blog post, not a peer-reviewed or arXiv paper.**
- Their numbers come from in-house evals and are **not independently reproduced**. Treat them as CORROBORATED-by-vendor at best.
- External AI summaries (e.g. alphaXiv overviews) are secondary and were not relied on.

Each item is analysed on the same 10 points:
1. Claim
2. Method
3. Data
4. Models
5. Evaluation
6. Headline numbers
7. Caveats
8. Reproducibility
9. Relevance
10. Actionable lesson

---

## 1. Agentic Checklists (Ko & Hooker, blog, 2026-10-08)
1. **Claim:** Agent-mined requirement checklists filter training data better than random selection.
2. **Method:**
   - A discovery agent mines AutoScientist critiques into **164 requirements** (16 prompt-side, 148 completion-side; 47 easy / 73 medium / 44 hard).
   - A verification agent in reasoning mode drops rows that fail any applicable requirement.
   - It then scores the rest per domain with a per-domain cutoff.
3. **Data:** Adaptive Data pools. Exp 1: 50K rows. Exp 2: 70K pool.
4. **Models:** Gemma-4-31B (Exp 1), Llama-3.3-70B (Exp 2).
5. **Evaluation:**
   - Win rate vs the untuned base on the **domain-specific test sets of the AutoScientist Leaderboard**.
   - Exp 1: 10 runs.
6. **Numbers:**
   - Exp 1, dropping the lowest 30%: medical **+12.1%**, corporate **+8%** (relative).
   - Exp 2, 10K filtered vs 10K random: +11.4 / 10.1 / 9.4 / 13.2% relative across four domains.
7. **Caveats:**
   - Gains are relative, not absolute pp.
   - The verifier model is unnamed.
   - Per-domain cutoff tuning may overfit the same test sets used to report results.
   - No variance reported for Exp 2.
8. **Reproducibility:**
   - Low. The checklist is not released, but the method is describable.
   - The post states it runs "as part of Adaptive Data", so we may get it implicitly.
9. **Relevance:** High.
   - It shows what Adaption values: requirement-based data verification, measured on held-out domain sets.
   - It confirms that leaderboard domain test sets exist.
10. **Lesson:**
    - Build an explicit, published requirement checklist for our data.
    - Filter on it, and report filtered-vs-random under equal row counts.
    - This is a cheap, rubric-aligned ablation.

## 2. Agent harness post-training (Naik & Roy, blog, 2026-09-09)
1. **Claim:** Harness/agent configuration plus post-training lifts legal agent performance.
2. **Method:** AutoScientist searches harness configurations, then post-trains.
3. **Data:** Harvey LAB (legal agent benchmark).
4. **Models:** Qwen-family (named) and GLM-5.2.
5. **Evaluation:** 140 held-out tasks.
6. **Numbers:**
   - 67.10 → 85.92 (harness) → 88.03 (post-trained).
   - All-criteria pass rate 5.67 → 9.22%.
   - GLM-5.2: 88.39 → 90.64.
   - Qwen used 54% fewer tokens than "Prime Agent".
7. **Caveats:**
   - **Most of the gain comes from the harness, not the weights** (+18.8 vs +2.1).
   - The pass rate stays below 10%.
8. **Reproducibility:** Low; Harvey LAB access is restricted.
9. **Relevance:** Medium. It shows that **attribution between harness and weights** matters to Adaption.
10. **Lesson:** Any claimed gain must separate the prompt/harness effect from the fine-tune effect. A prompt-only baseline is mandatory.

## 3. MLCR (blog, 2026-10-29)
1. **Claim:** AutoScientist can configure the inference stack to make cheap models competitive.
2. **Method:** Optimization "solely to… everything **except the model weights**".
3. **Data:** 246 questions.
4. **Models:** DeepSeek V4 Flash vs Claude Opus 5.5, among others.
5. **Evaluation:** A three-model jury.
6. **Numbers:**
   - +2.5 to +17.1 pp.
   - DS V4 Flash 75.6% clean / 74.4% with filler, vs Opus 5.5 80.1%.
   - 15.4× cheaper.
7. **Caveats:**
   - Small n (246).
   - An LLM-jury.
   - **Not a fine-tuning result.** Phase 1 misclassified it.
8. **Reproducibility:** Low.
9. **Relevance:** Low–medium for a fine-tuning competition. It is relevant only as a cost/quality framing.
10. **Lesson:** Cost-per-quality reporting is an Adaption value. Report credits spent per point gained.

## 4. AutoScientist launch (blog, 2026-05-13)
1. **Claim:** Automated fine-tune configuration beats researcher-chosen configs.
2. **Method:** HP and data search with an LLM judge.
3. **Data:** 8 verticals.
4. **Models:** Catalog models.
5. **Evaluation:** In-house.
6. **Numbers:** 48 → 64% win rate vs researcher configs.
7. **Caveats:**
   - In-house evals.
   - Win rate measured against configs, not absolute quality.
   - It was free for 30 days at launch, which is history and irrelevant now.
8. **Reproducibility:** None.
9. **Relevance:** Defines what "win rate" means on the platform.
10. **Lesson:** Do not hand-tune HPs against AutoScientist's own search. Spend effort on data and evaluation instead.

## 5. Tiny AutoScientist (blog, 2026-06-10)
1. **Claim:** AutoScientist works for models under 10B (0.8–8B).
2. **Method / data / evaluation:** In-house.
3. **Caveats:**
   - This sits in tension with the Invent paper's Qwen3.5-9B result (fine-tune < base).
   - Small strong instruct models may have little headroom.
4. **Lesson:**
   - If we pick a small model, measure base-model headroom first.
   - Small base models (not instruct) do appear in the top-10 on the leaderboard (qwen3_4b_base, ranks 6 and 8).

## 6. "Why fine-tuning fails" (blog, 2026-09-21)
1. **Claim:** Failures come from data:
   - duplicates
   - label noise
   - long tail
   - stale data
   - mixed objectives without cohort labels
2. **Lesson:** This is effectively Adaption's own checklist of what judges will look for in "data quality". Report each of these explicitly (dedup rate, label-noise audit, coverage, freshness, objective separation).

## 7. Related arXiv papers (Adaption-affiliated or cited)

| Paper | Key point | Relevance |
|---|---|---|
| Open-World Evaluations (arXiv:2605.20520; Kapoor et al., 18 authors including Hooker; "CRUX") | Argues for evaluations outside fixed benchmarks | Supports building a novel, real-world eval set |
| Verification Limits Code LLM Training (arXiv:2509.20837) | Richer test-based verification improves training data; relaxing thresholds gives +2–4 | Verifier strictness is a tunable trade-off. Report it. |
| The Art of Asking (arXiv:2510.19806) | For multilingual data, prompt-space naturalness, cultural adaptation and difficulty beat translation-only (+4.7 Global-MMLU) | Relevant if a multilingual or Indic angle is chosen |
| Tiny Aya (arXiv:2603.11510) | Small multilingual models | Context on Hooker's interest in small multilingual models |

- These were read at abstract or summary level only, except where numbers are cited from the abstract.
- **Coverage: partial (◐).**

## 8. Cross-cutting conclusions
1. Adaption's own research consistently values:
   - (a) verified, requirement-checked data
   - (b) held-out, domain-specific evaluation
   - (c) attribution (harness vs weights; filtered vs random)
   - (d) cost-efficiency
2. The only peer-review-style evidence (Invent) contains a **negative result** (Qwen 9B). Honest reporting of negative results is in-culture; Carson's public retraction was well received (he won).
3. None of the posts provides a recipe that guarantees wins. Every number is vendor-measured.
