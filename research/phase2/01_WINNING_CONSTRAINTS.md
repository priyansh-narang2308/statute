# 01 — Winning Constraints

**Precedence when sources conflict:** event page (S1) > OpenAPI spec (S6) > docs (S7) > app pages (S5) > vendor blogs > third-party sources. Every conflict-resolution decision is noted inline.

## A. Hard rules (submission is invalid or penalised without these)

| # | Constraint | Source | Class |
|---|---|---|---|
| H1 | Submit by **17 Dec 2026 23:59 IST (2026-12-17T18:29Z)**. The window opens 10 Dec 18:00 IST. **Submissions are immutable.** | S1 (phase1_5/01) | VERIFIED |
| H2 | Deliverables: idea, **Kaggle link + Hugging Face link**, open weights, model card, documentation, reproducibility details | S1 | VERIFIED |
| H3 | Individual participation | S1 | VERIFIED |
| H4 | Build "through Adaption's full adaptive intelligence system, from data to release" (Adaptive Data → AutoScientist → Visualize → release) | S1 "The Challenge" | VERIFIED |
| H5 | "Aim for a measurable performance improvement over a baseline" | S1 highlights | VERIFIED |

## B. Judging reality
- Five criteria with no published weights.
- Top 10 are announced "with their evaluation scores".
- Top 3 are picked "based on its evaluation metrics".
- No live presentation is stated.
- **Consequence:** the written evidence must stand on its own (VERIFIED, phase1_5/01).

## C. Self-imposed constraints (from the user's directives)

| # | Constraint |
|---|---|
| Z1 | **Zero new cash.** No purchases, top-ups, upgrades, paid APIs, paid hosting or paid tools. **No payment method may be added to Adaption.** |
| Z2 | Credits are spent only after a per-operation proposal is approved (fields listed in 02 §5) |
| Z3 | The hidden test set stays **local**. It is never uploaded to Adaption or sent to any hosted model. |
| Z4 | Upload only self-authored, non-sensitive or properly licensed data. ToS §9 gives Adaption a perpetual, sublicensable licence to anything uploaded. |
| Z5 | No fabricated metrics. No claim of improvement without measured results. |
| Z6 | Week-1 giveaway activity must also advance the main project |

## D. Technical constraints (platform)

| # | Constraint | Source | Class |
|---|---|---|---|
| T1 | Supported AutoScientist bases: 19 listed, including Qwen3.5-4B / 9B / 0.8B, Gemma-3-4B, Llama-3.2-3B, Llama-3.3-70B, gpt-oss-20B/120B, and others | docs "Supported models" (S7 §2547) | VERIFIED (planning reference; the runtime list is authoritative) |
| T2 | Minimum rows: 1,000 for small models, 10,000 for some large ones. **DPO needs ≥ 12,000 rows.** | S7 | VERIFIED |
| T3 | No cost estimate for AutoScientist. Adapt, augment, Invent and Forge can be quoted (`estimate=true`). | S6 | VERIFIED |
| T4 | Raw (non-adapted) training data is allowed for **local file uploads only** | S7 "Create a dataset" | VERIFIED |
| T5 | Free plan includes Adaptive Data, AutoScientist (instruction + preference tuning, custom rubric evaluations), deploy and public export | /app/plans | VERIFIED |
| T6 | About 5 concurrent fine-tunes; displayed win rate is measured on the training dataset; held-out domain eval is separate | third-party (Carson) | CORROBORATED |

## E. Hardware constraints (verified on this machine, 2026-11-23)
- Apple **M4, 16 GB unified memory**, macOS 27.2.1.
- **Free disk: 17 GB (97% used).**
- No CUDA.
- Ollama, Python 3.13 and Homebrew are installed. The Ollama server was not running, and no local models were checked.
- **Implications:**
  - Only ≈3–9B models at 4-bit quantization can run locally.
  - Disk space limits us to about 2–3 local models at once.
  - 70B-class models can only be evaluated through hosted inference.

## F. Conflict decisions
1. **Credits: 1,000 vs "1,000 + 250"** (event page). Resolved by observation: the balance rose by exactly 250 today (2,300 → 2,550). The "+250" is real. The extra 1,300 has no recorded source.
2. **"Tokens" (weekly image) vs "credit usage" (prizes text).** **Unresolved.** Ask the organizers (see 02).
3. **ToS "empty" (Phase 1/1.5) vs present.** Present: it loads inside a Termly iframe, and Phase 1.5 was corrected.
