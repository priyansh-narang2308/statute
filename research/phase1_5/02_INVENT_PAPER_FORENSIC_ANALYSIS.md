# 02 — Invent Paper: Forensic Analysis

**Primary source:** Singh, Djurisic, Onilude, Roy, Hooker. *Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data.* arXiv:2610.01674 v2.
- Citation date: 2026-10-01. Online: 2026-10-18. The PDF footer says "Released as a preprint on October 20, 2026".
- 40-page PDF, downloaded from https://arxiv.org/pdf/2610.01674 and read in full on 2026-11-20, including Appendix A.1–A.9.

**Secondary source:** the Adaption blog post https://adaptionlabs.ai/blog/measuring-dataset-generation-abilities-with-zero-seed-data (2026-10-01). It links to `alphaxiv.org/abs/2609.invent-a-dataset-zero-seed`, an alphaXiv mirror page, not the original. The alphaXiv AI overview was **not** used as evidence.

Labels: VERIFIED = stated in the paper. INFERRED = my reasoning. UNKNOWN = not disclosed.

---

## 1. One-paragraph summary
This is a **technical report** comparing the Invent API with five other generators that were prompted directly through OpenRouter: Claude Opus 5, GPT-5.6 Sol, Gemini 3.1 Pro, GLM-5.3 and DeepSeek-V4-Pro.
- **Requests:** eight dataset requests (African QA, Legal QA, Serbian car ads, customer support banking, Hindi news, customer support general, medical QA, hotel reviews). Five of them also come in a "constrained" variant with a format, tone or MCQ restriction.
- **Scales:** 200 / 2K / 5K / 20K samples.
- **Metrics:** diversity (DCScore plus lexical metrics), quality and relevance (an LLM judge scoring 0–10), and downstream post-training. The downstream test uses medical QA only: LoRA SFT on 20K samples, ranked by Gemini 3.1 Pro.
- **Headline:** Invent leads on diversity and on judged quality, but **not on relevance**, where it sits mid-pack. Invent fine-tunes outrank the fine-tunes from other generators on all three base models. **On Qwen3.5-9B the untuned base model beats the Invent fine-tune.**

## 2. Answers to the 16 critical questions

| # | Question | Answer | Label |
|---|---|---|---|
| 1 | How does Invent construct datasets? | **Not disclosed.** The paper calls it only "a prompt based system to go from dataset description to realistic and large scale post-training datasets", returning the dataset "in a single call". No architecture, retrieval step, model, filtering or dedup procedure is described. | VERIFIED absence |
| 2 | What is disclosed about internal methodology? | Supports 244 languages (citing Hooker & Roy 2026). Produces instruction and preference datasets. Text only. No tool-call or agentic trajectories. | VERIFIED |
| 3 | What remains proprietary? | Everything about the generator: base model(s), retrieval, prompting, filtering, dedup, how diversity is kept as scale grows, and cost. The API docs say `dataset_prompt` "drives the semantic search that selects rows". That points to a retrieval component the paper never mentions. | VERIFIED (docs) / UNKNOWN (paper) |
| 4 | What is DCScore? | Zhu et al., 2025. An embedding-based diversity metric that treats diversity evaluation as a sample classification task, capturing mutual relationships among samples. The paper uses the **Qwen-3-4B embedding** model (multilingual, 32K context). Figure 1 uses τ = 0.05; other figures use τ = 0.1. **Note:** Adaption's public runbook uses `all-mpnet-base-v2` with τ = 0.1, so runbook numbers are **not comparable** with the paper's. | VERIFIED |
| 5 | How are quality and relevance measured? | One rubric-based LLM judge per sample produces a JSON object with `relevance_score`, `prompt_quality_score` and `completion_quality_score` (each 0–10) plus a yes/no "relevant" flag. The full prompt is in A.1. Relevance has four hard criteria with explicit caps: (A) task and topic, (B) language, (C) stated constraints (violation caps at ≤3), (D) usable standalone prompt (failure caps at ≤4). **The judge model for quality and relevance is not named.** No human validation is reported; the paper cites literature showing LLM judges correlate with humans. | VERIFIED / judge identity UNKNOWN |
| 6 | Diversity across sizes? | DCScore and lexical metrics are computed on a **fixed random 2,000-prompt sample** at each size, so sizes are comparable. Invent's diversity rises with scale (0.250 at 2K → 0.268 at 20K, unconstrained); GLM-5.3 falls (0.213 → 0.196). The gap goes from 17% to 37%. At 200 samples, all generators are on par. | VERIFIED |
| 7 | Competitor configuration | Through OpenRouter, default hyperparameters (temperature 1.0 where settable), **reasoning disabled**, a "max batch" strategy (as many samples per request as a 128K output limit allows), chosen after a pilot on the medical QA query. The pilot found one-by-one generation collapses diversity (DCScore ≤ 0.03) and max batch is most diverse. **Invent was always called once; competitors needed many calls.** | VERIFIED |
| 8 | Comparable budgets and costs? | **Not reported.** No token, dollar or credit figures for any generator. Competitors ran without reasoning and without any dedup or filter pass. No competitor ran an agentic or seeded pipeline (e.g., Self-Instruct or Evol-Instruct style); they were single prompts batched. The comparison is therefore **"Invent product vs naive direct prompting"**, not "Invent vs the best achievable pipeline on each model". | VERIFIED absence; interpretation INFERRED |
| 9 | Training configuration | LoRA SFT on **20K medical QA** samples per generator. AutoScientist ran a hyperparameter search on **one** of the medical QA variants (which one is **not stated**). That configuration was then applied unchanged to every generator's data (same optimizer, epochs and sample count). Base models: Llama-3.3-70B-Instruct, Gemma-4-31B-it, Qwen3.5-9B. | VERIFIED; variant used for HP search UNKNOWN |
| 10 | How were models evaluated? | Six responses (base plus five fine-tunes) for each held-out prompt go to **Gemini 3.1 Pro in a single call**, which returns a best-to-worst ranking. Response order is shuffled per prompt to control position bias. The rubric (A.8) puts accuracy and instruction-following as critical; a factual error must rank below all correct responses. Reported metric: **Top-1 rank share**, plus mean rank for Qwen. | VERIFIED |
| 11 | How was the held-out set built? | "In-house, held-out set of medical domain prompts… sampled from the real-world distribution of medical queries and… held out from every generator's training data." The authors explicitly avoid deriving the test set from any single generator, to prevent distribution bias. **Size, source and sampling method are not disclosed.** | VERIFIED / n UNKNOWN |
| 12 | What did they establish? | With an LLM judge: (a) Invent output is more diverse and scores higher on judged quality than naively prompted frontier models, especially at large N and under constraints. (b) Lexical duplication is ~0% for Invent vs 6–19% for the baselines. (c) Hindi language drift is lowest for Invent (0.15%). (d) In one domain (medical), Invent-data fine-tunes outrank other generators' fine-tunes on three base models. | VERIFIED (within the setup) |
| 13 | What did they NOT establish? | No confidence intervals or significance tests. No human evaluation. A single judge family. Downstream results in only **one domain**. No benchmark accuracy (no exact-match tasks). No cost comparison. No ablation of Invent's internals. No test of seeded or agentic baselines. No check of factual correctness of the generated data beyond the judge. Test-set size not given. HP search ran on one variant, which could favour that variant (UNKNOWN which). | VERIFIED absence |
| 14 | What generalizes across base models? | **Ranking among generators** generalizes: Invent beats all other generator fine-tunes on all three bases. **Improvement over the untuned base does not**: true for Llama-70B (54% vs 25%) and Gemma-31B (41% vs 21%), **false for Qwen3.5-9B** (base 44% vs Invent 38%; mean rank 2.17 vs 2.28). | VERIFIED |
| 15 | Where did Invent underperform? | (a) **Relevance:** 7.47 vs Claude Opus 5 at 8.86 and GLM-5.3 at 8.66. The authors say Invent "does not always produce the most on-specification relevant samples". (b) **Qwen3.5-9B:** below the untuned base. (c) **Diversity at 200 samples:** no advantage. (d) **Constrained n-gram diversity at 5K:** GLM-5.3 slightly ahead. (e) **Quality in Serbian/Hindi:** GPT-5.6 Sol slightly higher (≈8.05). | VERIFIED |
| 16 | Failure modes relevant to us | See §4. | — |

## 3. The Qwen3.5-9B anomaly: what the evidence supports

**Facts (VERIFIED):**
- On Qwen3.5-9B, the base model has Top-1 share 44% and mean rank 2.17. The Invent fine-tune has 38% and mean rank 2.28.
- The paper's only explanation is that Qwen3.5-9B is "an unusually strong base" / "a really strong starting point".
- The authors add that results came from "a modest 20K fine-tuning set" and that they "expect the margin… to widen further at larger data budgets". **That is a prediction, not a result.**

**A second fact that matters more (VERIFIED):** on Gemma-4-31B-it, every other generator's fine-tune lost to the untuned base (8–12% vs 21%). On Llama-70B, the Claude Opus 5 fine-tune got 9% vs the base's 25%. **Fine-tuning on synthetic data can make a capable instruction model worse.** This is the single most important lesson in the paper for us.

**Candidate explanations.** These are hypotheses, not evidence; the paper tests none of them.

| Hypothesis | What would support or refute it | Status |
|---|---|---|
| H1. Recipe transfer: AutoScientist tuned hyperparameters on one variant (base model unstated) and reused them. A recipe suited to a 70B/31B model may over-train a 9B model. | Per-model HP search vs shared recipe | UNTESTED |
| H2. Strong base: Qwen3.5-9B was already good at medical QA, leaving little headroom. SFT pushes it toward the generator's style rather than adding knowledge. | Base accuracy on the test set; check the style-vs-correctness split | UNTESTED |
| H3. Judge preference: Gemini prefers the base model's native style (length, format) over the SFT style. | Length-controlled judging; a second judge family | UNTESTED |
| H4. Capacity or forgetting: LoRA SFT on 20K long answers may disturb a smaller model's reasoning or format behavior. Qwen3.5 models have reasoning variants. | General-capability regression probe | UNTESTED |
| H5. Noise: small or unspecified n with no CIs. A 6-point difference in Top-1 share may not be significant. | n and a bootstrap CI | UNTESTED (n not disclosed) |

**Practical reading (INFERRED):** for small, strong modern models, **SFT on generic open-ended QA is not guaranteed to beat the base**, even with the best generator. Our project must:
1. Pick a task where the base model is measurably weak.
2. Measure base-model headroom **before** spending credits.
3. Include the untuned base and a prompt-engineered base in every comparison.

## 4. Practical requirements for our future dataset

| Category | Requirement | Source in paper |
|---|---|---|
| **Imitate** | A test set that does **not** come from the training generator ("real-world distribution", held out from every generator) | §2.2 |
| Imitate | Fixed HP recipe across data variants, so data is the only variable (enables a clean data ablation) | §2.1 downstream setup |
| Imitate | A relevance judge with hard caps for constraint violations (A.1 rubric is reusable as a filter) | A.1 |
| Imitate | Lexical metrics alongside semantic diversity: n-gram diversity, gzip compression ratio, exact-duplicate rate | §2.2, Table 6 |
| Imitate | Language-ID checks for multilingual data (langid) | §3.1, A.4 |
| Imitate | Shuffled response order when ranking; untuned base as a control | §2.2, A.8 |
| **Improve on** | Report n, bootstrap CIs and significance tests | Missing in paper |
| Improve on | Use **programmatic or exact-match metrics** where possible instead of LLM ranking only | Missing |
| Improve on | Use a second judge from a different family, plus a small human audit | Missing |
| Improve on | Add a prompt-engineered baseline (does fine-tuning beat a good system prompt?) | Missing |
| Improve on | Add a general-capability regression probe | Missing |
| Improve on | Report the credit cost of each data variant | Missing |
| **Independently verify** | Constraint and spec adherence of Invent output (its weakest axis per the paper) | §3.4 |
| Independently verify | Factual or label correctness (the judge's "accuracy" is not ground truth) | — |
| Independently verify | That our chosen base model has headroom on our task | §3.5, A.6 |
| Independently verify | Diversity on **our** data with **our** embedding model (paper and runbook settings differ) | §2.2 vs runbook |
| **Never assume** | That fine-tuning beats the base model | A.6, Fig. 7 |
| Never assume | That Invent's sample count is exact or its format always valid | Docs; §3.4 |
| Never assume | That vendor relative gains transfer to our domain (medical-only downstream) | §3.5 |
| Never assume | That the 54% headline applies to small models (it is Llama-70B only) | §3.5 vs blog |
| **Valuable evaluation methods** | Programmatic metric on a real-world or hand-built test set; paired base-vs-tuned with McNemar and bootstrap; data ablation at fixed recipe; rubric relevance filter; position-shuffled, length-controlled LLM ranking as a secondary signal | — |

## 5. Blog vs paper discrepancies

| Blog claim | Paper reality | Severity |
|---|---|---|
| "The model trained on Invent API's data won outright on 54% of those questions, more than double an untrained model" | True **for Llama-3.3-70B only**. Gemma 41% vs 21%. **Qwen3.5-9B: the untrained model wins (44% vs 38%).** The blog omits Qwen. | High — Phase 1 repeated the blog claim without this caveat |
| "six times better than… Claude Opus 5" | 54% vs 9%, Llama only | Medium |
| "19%-55% more diverse than every model tested" | At 5K, averaged (Figure 1 uses τ = 0.05) | Low |
| Implies better data → better models generally | One domain (medical), judge-ranked, no CIs | Medium |
| — | Blog omits the relevance result (Invent mid-pack) | Medium |

## 6. Confidence
- High confidence in the factual extraction: read from the PDF text; figure values cross-checked against the body text.
- Figure-only values (bar heights in Figures 7 and 10 beyond those quoted in the text) were not transcribed.
