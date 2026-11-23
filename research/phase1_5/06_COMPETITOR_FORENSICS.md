# 06 — Competitor Forensics

**Sources:**
- AutoScientist leaderboard, https://adaptionlabs.ai/auto-scientist-leaderboard, scraped from the DOM 2026-11-23. Read-only, public, no login.
- HF model cards for competitors.
- The PolyChart author's client repo and model cards.

Structured dataset: [data/leaderboard_top50_2026-11-23.psv](data/leaderboard_top50_2026-11-23.psv)

**Caution:**
- The leaderboard covers **all** AutoScientist community runs since May 2026, not this challenge's entrants.
- The challenge submission window opens 10 Dec, so **no entrant for this challenge is identifiable yet**.
- The leaderboard is a proxy for what the platform rewards and who is skilled. It is not a list of challenge rivals.

## 1. Leaderboard headline facts (VERIFIED, 2026-11-23)
- 12,789 submitted runs, 40 domains, 70,757,325 data artifacts.
- **516 ranked entries** in "All Domains".
- Domain entry counts: General 143, Science 39, Medical 34, Code 33, Legal 31, Math 26, Agriculture 25, Personal finance 24, Language 15, Market analysis 15, and 30 more.
- Columns: Name, Country, Model, Dataset size (orig → final), Dataset, Alignment, Task Win %, Domain Win %, Normalised Score, Percentile.
- **No metric definitions are published on the page.**

## 2. Top-50 analysis (computed from the dataset)

| Statistic | Value |
|---|---|
| Base model mix | Nemotron-3-Super 19, Llama-3.3-70B 15, Llama-4-Scout 5, **Qwen3-4B-base 5**, Mixtral 4, Qwen3.5-0.8B 1, Qwen3.5-4B 1 |
| Most-represented person | Carson: **13 of top 50** (ranks 3, 7, 10, 13, 14, 18, 19, 21, 31, 32, 36, 41, 43) |
| Augmented (orig → final) | 29 / 50 |
| Final rows median | ≈19.9K; 27/50 ≥19K |
| Median Task Win / Domain Win | 84.9% / 83.8% |
| Correlation of normalised score with Task Win / Domain Win | 0.20 / 0.37 |
| Alignment = Yes | 1 / 50 (rank 4) |
| Rows with HF/Kaggle links | **4 / 50** (ranks 16, 27, 48, 49). Phase 1.5's earlier note of "7" counted link labels, not rows. |
| Country | India 24, US 10, UK 4, Canada 4, Kenya 4, Austria 2, Nigeria 2 |

**INFERENCES (label: INFERRED):**
1. **The normalised score is not a simple function of either displayed win rate.**
   - The correlations are weak, and a Task Win of 50% still scores +1.19 (rank 42).
   - It is most likely a within-domain standardized score (z-score versus peers in the same domain).
   - So **an uncrowded domain can rank highly with modest win rates.**
   - The domain is chosen by the platform, not by us (finding from Carson's README).
   - Confidence: medium.
2. **Augmentation to about 20–30K rows is the modal top-50 recipe.** This matches Carson's paired study (+14 pts held-out) and Adaption's "+16 from crossing 20K".
3. **Small base models can rank** when heavily augmented (qwen3_4b_base at ranks 6, 8, 20, 22, 37). But the Invent paper shows a strong small *instruct* model (Qwen3.5-9B) can lose to its own base. Base-vs-instruct headroom matters.
4. **Task Win near 99% is common and uninformative.** Carson's 99.5% entries rank around 31–32. This is consistent with the on-dataset number being easy to saturate.
5. **Publication quality is the open gap:** only 4/50 link to HF or Kaggle.

## 3. Inspected public artifacts

| Artifact | What it shows | Strengths | Weaknesses |
|---|---|---|---|
| lonewolf07/adaption_embedded_systems_qa (HF) | Auto-generated card; AutoScientist config JSON (lora_r 64, alpha 128, 3 epochs, LR 1e-4, cosine, batch "max", train_on_inputs false); 27,536 rows; 2 downloads | Reproducible config | No independent eval; boilerplate card |
| jadhavmanasi70/adaption_chart_misleading_patterns (HF; leaderboard rank 49 "Mansi") | Llama-4-Scout 4-bit; 7-class closed taxonomy with hard-negative twins; labels by construction; on-dataset 37→63, category win 18→82; quality grade D→B | Programmatic labels; hard negatives | Imitates PolyChart; relies on platform metrics; no external test |
| vinod-anbalagan translation (HF, rank 16) | Translation pairs 572 → 9K; Domain Win 96.9% | High domain win | Card details thin (see hf/ scratch) |
| **PolyChart** (rodriguescarson/polychart-*; challenge winner, Data & Visualization, AutoScientist Challenge Part 2, 18 Aug 2026) | Llama-3.3-70B LoRA r64, 3 epochs, 2,129 rows, **failure-weighted composition** (base scored cell-by-cell; data weighted to hard cells; severity 27%); continuous Lie-Factor target; **verifier shares no code with the generator**; held-out 78 vs on-dataset 85 (submitted adapter held-out 85.9); **public retraction**; paired augmentation study, 13/13 seeds, +14, p=0.0002 | Scientific rigor, independence, honesty, measurement | Heavy engineering (176 jobs); used the earlier free-launch period |

## 4. Carson Rodrigues: likely strongest rival (INFERRED)
- Won a prior Adaption challenge.
- Holds 13 of the top 50 on the leaderboard.
- Wrote a reverse-engineered client with platform-level findings.
- Has Zenodo preprints (10.5281/zenodo.21939799, 21939874) and multiple arXiv papers (2606.21641, 2606.21666, 2606.30317, 2607.16292, 2608.20371).
- Based in India (leaderboard).
- **Whether he enters this challenge is UNKNOWN.**
- If he enters, his expected entry has:
  - rigorous held-out measurement
  - paired statistics
  - verifier independence
  - an excellent write-up
- **To beat it we cannot win on rigor alone. We need rigor plus a more novel or useful problem plus better external validation.** INFERRED.

## 5. Gap analysis: what the field typically does NOT do (from inspected artifacts)

| Gap | Prevalence in sample | Opportunity |
|---|---|---|
| Independent external test set (not platform-generated) | Rare (PolyChart only) | High |
| Base and prompt-only baselines | Rare | High (Invent paper shows they can win) |
| Held-out vs displayed win-rate reporting | Rare (Carson) | High |
| Decontamination / leakage audit | Not seen | High |
| Published dataset + datasheet | 4/50 link anything | High (C5) |
| Visualize-based data diagnosis | Not seen | Medium-high (C4) |
| Negative results reported | Carson only | Medium (credibility) |
| Cost-per-gain reporting | Not seen | Medium |

## 6. Limitations
- The top 50 only. 466 ranked entries were not scraped (the "Show more" cap was not exhausted).
- No per-domain pages scraped.
- Names are display names; identities are not verified.
- Leaderboard ≠ challenge entrants.
