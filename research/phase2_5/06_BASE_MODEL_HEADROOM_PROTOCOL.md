# 06 — Base-Model Headroom Protocol (zero credits, local only)

**Question:** can an untuned small model, with good prompting and our deterministic engine, already do the job? If it can, fine-tuning is unjustified.

## 1. Local resources (checked 23 Nov 2026)

| Item | Value |
|---|---|
| Machine | Apple M4, 16 GB unified memory |
| Free disk | **17 GB** of 460 GB (the disk is 97% used) |
| Ollama models dir | 9.5 GB total |
| Cached `qwen3.5:2b` | 2.74 GB, usable now |
| Cached `gemma4:e2b` | 7.16 GB, usable now. The tag `gemma-4-e4b-it:latest` points to the **same blob** (digest `4e30e2665218…`): it is an alias, not a 4B model. |
| Cached ~4B model | **None** |
| Ollama server | Installed, not running (start with `ollama serve`, no download) |

## 2. Download policy
- **Stage 0 (no download):** run the full protocol on `qwen3.5:2b` and `gemma4:e2b`. This is a *lower-capacity* pre-screen.
- **Stage 1 (download, needs your OK):** `qwen3.5:4b`, the same family as Adaption's Qwen3.5-4B training target.
  - **Exact size: UNKNOWN until read from the ollama.com tag page.** It must be shown to you before pulling. Expected order of magnitude: a few GB at default quantisation (unverified).
  - Disk after the pull must stay ≥ 10 GB free. If it would not, delete nothing automatically; ask.
  - RAM: a 4B model at default quantisation fits in 16 GB alongside the OS (expected, unverified).
- No model over ~6 GB is pulled. No 9B+ model.

## 3. Data used
- 600-item dev set from the generator (04), plus the 60 golden cases.
- Slices are reported separately:
  - clean
  - noise-heavy (≥3 ops)
  - NEEDS_REVIEW
  - OUT_OF_SCOPE
  - rate straddle

## 4. Arms run in this protocol (definitions in 03)
- A0 rules-only parser + engine
- A1 untuned end-to-end
- A2 prompt-engineered end-to-end (few-shot + schema + relevant rate rows in context)
- A3 untuned extraction + engine (prompt-engineered extraction)

Settings:
- Temperature 0, fixed seed, `format: json` (Ollama structured output) for A1–A3.
- The best prompt is chosen on a 100-item **prompt-dev** subset, then frozen before the 600-item run (no tuning on the reported data).

## 5. Pre-registered decision bands (replaces phase2 0.60 / 0.85)

**Primary headroom metric `H`:** invoice-level exact correctness (07 §1, M4) on the **full dev set**, for the best of {A2, A3} at the size we would train (4B). Stage 0 uses 2B as a proxy.

| Band | Condition | Decision |
|---|---|---|
| **NO-GO** | `H ≥ 0.90` **and** noise-heavy slice ≥ 0.85 **and** abstention F1 ≥ 0.85 | No headroom. Do not fine-tune GST-Audit. Go to 11 fallback. |
| **CONDITIONAL** | 0.65 ≤ `H` < 0.90 | Proceed only if ≥ 60% of A3's errors are **extraction or abstention errors** (not engine-table gaps), i.e. the kind fine-tuning can fix. Otherwise fix the engine and re-measure. |
| **GO** | `H` < 0.65, **or** JSON validity < 0.95, **or** abstention F1 < 0.70 | Clear headroom. Proceed to the Adaption SFT request (09). |

Additional kill conditions, independent of `H`:
- **A0 (no ML) ≥ 0.85 on noise-heavy:** a script solves it, so the ML contribution is not defensible → NO-GO.
- **Stage 0 shortcut:** if the 2B model already reaches the NO-GO band, the 4B will too (monotonic assumption, stated as such) → NO-GO **without downloading anything**.

Why these numbers:
- 0.90 is the level at which a human reviewer would accept a pre-check as "mostly right". It is a judgement, declared in advance.
- 0.65 leaves ≥ 25 points to gain, so a +10 pp improvement (07 §4) is plausible.
- These are **fixed now, before any measurement**, and cannot be moved afterwards without a logged deviation.

## 6. Procedure

```mermaid
sequenceDiagram
  participant U as You
  participant L as Local machine
  L->>L: build generator + engine + 600 dev + 60 golden (no network)
  L->>L: ollama serve (no pull)
  L->>L: Stage 0 — A0, A1, A2, A3 on qwen3.5:2b and gemma4:e2b
  L-->>U: report H(2B), slices, error taxonomy
  alt 2B already NO-GO
    L-->>U: recommend fallback (no download needed)
  else
    L-->>U: show exact qwen3.5:4b size + disk after pull
    U->>L: approve download (or not)
    L->>L: Stage 1 — same arms on qwen3.5:4b
    L-->>U: band decision per §5
  end
```

## 7. Outputs
- `results/headroom_<date>.json`: every metric × arm × slice, with bootstrap CIs.
- An error taxonomy of 50 sampled failures per arm: extraction / normalisation / abstention / schema / engine-gap.
- The frozen prompt files and their hashes.
