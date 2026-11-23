> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/07_ADAPTION_RESEARCH_ANALYSIS.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - MLCR is NOT fine-tuning evidence: weights unchanged (#21).
> - Invent 54% caveat and Qwen 9B negative result (#7).
> - Augmentation evidence: 13/13 seeds +14 pts (third-party) (#28).

---

# 07 — Adaption Research Analysis

Sources: https://adaptionlabs.ai/research (+ research.md), research/blog posts listed below. Accessed 2026-11-20. Note: I read Adaption's **blog summaries in full**; the underlying papers were **not** opened in this phase (see 13 for the list). All results below are vendor-reported.

## Publications / research posts

| Title | Authors | Date | Objective & method | Results (claimed) | Limitations noted | Implication for us |
|---|---|---|---|---|---|---|
| Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data (paper: alphaxiv 2609.invent-a-dataset-zero-seed) | S. Singh, A. Djurisic, S. Hooker, G. Onilude, S. Roy | 2026-10-01 | Compare Invent API vs Anthropic/Google/OpenAI/DeepSeek/Zai on dataset requests across tasks, domains, languages; 200–20k samples; measure diversity & quality; train on 20k from each and rank answers head-to-head | 19–55% more diverse; ~17% higher quality; +58% diversity under constraints; Invent-trained model won 54% outright | Vendor-run; quality judge unspecified in blog | Adaption values **diversity + quality jointly** and **downstream model gains**. Use DCScore + quality rubric + downstream eval the same way. |
| Automated Data Quality Control With Agentic Checklists | W.-Y. Ko, S. Hooker | 2026-10-08 | Discovery agent mines critiques from past AutoScientist runs → domain-tagged yes/no requirements (164: 16 prompt, 148 completion; easy/medium/hard); verification agent (reasoning mode) removes any example failing an applicable requirement, ranks the rest per domain | +9.4–13.2% relative win rate, 10k filtered vs 10k random from 70k pool; general/medical/legal/tech | Requires big pool to filter from | **Filtering > volume.** We can replicate the idea: write a domain checklist and filter Invent output (using cheap hosted inference as the verifier). Shows judges' taste for principled QC. |
| A Better Harness Can Unlock Smaller Models | D. Naik, S. Roy | 2026-09-09 | Harvey LAB, Qwen3.6-27B; analyze trajectories, fix harness (bounded reads, actionable tool errors, compaction state, delivery validation); 140 held-out tasks | 67.10% → 85.92% (harness) → 88.03% (post-training) | Single benchmark | Decompose gains honestly (what came from data vs model vs harness). Held-out non-overlapping tasks. |
| Self-Improving Intelligence for Long-Context Medical Reasoning | W. Marcilio Junior, S. Roy | 2026-10-29 | AutoScientist auto-configures stacks for Wisedocs MLCR | 58.1% → 75.2%; 5–15.4× cheaper than Claude Opus 5.5 | Partner benchmark | Cost-per-quality framing resonates with Adaption. |
| AutoScientist launch | Adaption Research Staff | 2026-05-13 | vs researcher-configured training, 8 verticals, 5k–100k, Together AI models | +35% relative; 48%→64% win rate | in-house evals | Baseline = "researcher config" not just base model; we could mirror with a manual-recipe baseline only if budget allows. |
| AI Singapore pilot | S. Roy, D. Liu | 2026-08-04 | Localize SEA languages; AutoScientist HPO | ~1.05M samples enhanced, +~750k localized, 7→11 languages; 56 eng-hours saved | Preliminary | Sovereign/low-resource-language narrative is a company priority. |
| AI100 report "AI Goes Mainstream" (SSRN 5877662) | (Hooker contributor) | — | Policy/landscape | — | — | Context only |
| The AI Observatory | — | — | Public dataset of real AI conversations, 7 sources, common labels | — | — | Possible real-world eval source (UNKNOWN availability) |
| The Slow Death of Scaling (Hooker) | S. Hooker | — | Essay: compute/data/energy constraints undermine brute scaling | — | — | **Small model + better data** thesis = strong alignment with judges' worldview |
| Open-world evaluations (cruxevals.com) | — | — | Case for long, messy, real-world tasks to evaluate agents | — | — | Judges likely sympathetic to realistic, messy evaluation over toy benchmarks |
| Agent memory write-time (blog) | — | — | memory design | — | — | Low |

Dataset artifact: **adaptionlabs/preference-pairs** on Hugging Face — 140,582 preference pairs, 6 languages, 8 domains, each chosen response with a reasoning trace, from 13 public datasets filtered to HARD/MEDIUM (VERIFIED, HF API description). Potential source of general/preference data and a reference for dataset-card quality.

## Technique relevance map

| Technique | Why useful | Adaption support | Extra infra | Validation evidence needed | Failure modes |
|---|---|---|---|---|---|
| Synthetic data (zero-seed) | Fast coverage of new behavior | Invent ✅ | Validators | Correctness audit + downstream gain | Hallucinated labels, collapse |
| Data filtering/QC (checklists) | Quality over quantity | Internal; we can emulate | Cheap LLM verifier (Responses API) | Ablation filtered vs unfiltered | Over-filtering, judge bias |
| Preference optimization (DPO/SimPO/RPO) | Sharper behavior boundaries | ✅ alignment, ≥12k pairs | — | Pairwise eval | Cost; likelihood displacement |
| Reasoning-trace SFT | Better multi-step tasks | ✅ recipe + models w/ reasoning | — | Accuracy on reasoning tasks | Longer outputs, cost |
| Evaluation-driven training | Objective-aligned optimization | AutoScientist win-rate (opaque) | Our harness | Independent test | Goodhart on judge |
| Continual learning | Company thesis | Not exposed (future) | — | — | Not demonstrable in 4 weeks with API (INFERRED) |
| Multilingual localization | Reach; company priority | ✅ 242 langs | Native-speaker checks or back-translation | Per-language eval | MT artifacts |
| Multi-turn context dependence | Known frontier weakness | ✅ extend_trajectories | Multi-turn eval harness | MultiChallenge-style tests | Synthetic turn unnaturalness |
| Small-model efficiency | Cost/latency/edge | ✅ Tiny models | Local inference | Quality-per-cost table | Capacity limits ("use ≥7–8B" advice) |
| Harness/agent optimization | Large gains | Inference stacks, not training | Agent framework | Held-out tasks | Scope creep beyond "train a model" |
