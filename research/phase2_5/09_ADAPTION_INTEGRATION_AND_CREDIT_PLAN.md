# 09 — Adaption Integration & Credit Plan

**Nothing in this file is approved.** Each line is a proposal that needs your explicit "yes" for that exact operation. Balance at last check: **2,550 credits** (no payment method on file). Phase 2.5 used **0 credits**.

Facts used (from the docs and app, Phase 1.5/2):
- AutoScientist supports Qwen3.5-4B with SFT/LoRA, min 1,000 rows (DPO needs ≥12,000).
- Raw processing only for local file uploads.
- Expand is quoted at 1 credit / 100 rows.
- Preprocessing gives a quote and escrow before charging.
- Responses API prices are per 1M tokens (gemma-4-31b-it 0.09 in / 0.34 out; qwen3.5-397b 0.55 / 3.50).
- **AutoScientist price: no estimate available in docs (UNKNOWN).**

## 1. Where Adaption fits (and where it doesn't)

```mermaid
flowchart LR
  G[Local generator + verifier] --> D[(train/dev JSONL\nfictional, verified)]
  D -->|upload — approval P2| AD[Adaption dataset]
  AD -->|optional quality eval — P3| Q[Dataset quality report]
  AD -->|AutoScientist SFT Qwen3.5-4B — P4| M[Fine-tuned model]
  M -->|download weights — free?| L[Local eval on hidden test]
  D -.->|Visualize: import dataset — P5| VZ[Distribution charts]
  DEV[dev set only] -->|Responses API — P1| H[A5 hosted baseline]
  HID[(hidden test)] -. never leaves machine .- L
```

## 2. Proposed operations (each needs separate approval)

| ID | Operation | Objective | Est. credits | Expected output | Why needed | Free alternative? | Counts for weekly challenge? |
|---|---|---|---|---|---|---|---|
| P1 | Responses API: A5 baseline, gemma-4-31b-it, 600 dev items (≈1.2M in / 0.5M out tokens) | Large-model reference | **≈0.3** (arithmetic from the published price; token count is an estimate) | dev predictions JSON | Shows whether size alone solves it | Partly: a local 2B/4B only (not a large model) | UNKNOWN: the metric is "tokens used"; tokens ≠ credits; organizer not asked yet |
| P1b | Same on qwen3.5-397b | Strongest reference | **≈2.4** | same | Upper bound | No | UNKNOWN |
| P2 | Upload train + dev JSONL (≤6,600 rows) | Prerequisite for training | UNKNOWN (upload itself likely free; preprocessing quote shown before charge) | dataset id | Required for AutoScientist | No | UNKNOWN |
| P3 | Dataset quality evaluation | Third-party quality signal for judges | UNKNOWN (quote first) | quality report | Uses an Adaption pillar honestly | Our own verifier already gives 100% arithmetic agreement | UNKNOWN |
| P4 | AutoScientist SFT, Qwen3.5-4B, LoRA, extraction target | **The core experiment (A4)** | **UNKNOWN**: no estimate in docs. Proposed cap: **stop and ask if the UI shows > 300** | fine-tuned model + metrics | The ML contribution | Local LoRA on M4 via MLX is possible but slow and untested; it would weaken the "built on Adaption" story | UNKNOWN |
| P5 | Visualize: import dataset | Distribution charts for the write-up | UNKNOWN | charts | Interfaces pillar | matplotlib locally (free) | UNKNOWN |
| P6 | Invent probe (≤100 rows of invoice vocabulary) | Test whether Invent adds realistic surface variety | UNKNOWN (quote first) | rows + measured spec adherence | Adaptive Data pillar | Hand-written templates | UNKNOWN |

**Proposed ceiling for all of Phase 3:** ≤ 1,400 credits; reserve ≥ 1,150 (unchanged from Phase 2). **Week 1 ceiling: ≤ 10 credits** (P1 only, if approved), because headroom must pass before any training spend.

## 3. Pre-flight checklist per operation (shown to you each time)
1. Exact operation and parameters.
2. Objective.
3. Quote or estimate (from the UI/API quote endpoint where available).
4. Expected output.
5. Why it is necessary.
6. Balance before → after.
7. Whether it counts toward the weekly challenge (currently UNKNOWN).
8. Free alternative.
9. Data being sent (train/dev only; never hidden).

## 4. Open questions for organizers (drafted, **not sent**)
1. Is the weekly "most tokens used" metric counted in tokens, credits, or API calls? Does AutoScientist training count?
2. Do Free-plan participants get a licence to publish fine-tuned weights on Hugging Face? (Plans page lists "commercial licence for model checkpoints" under Enterprise only.)
3. ~~Can fine-tuned weights be downloaded?~~ **Answered by the docs.** "Download the model" (docs.adaptionlabs.ai/autoscientist): `client.autoscientist.download(run.id)` streams a `.tgz` of the best checkpoint. For LoRA runs it contains `adapter_config.json` + `adapter_model.safetensors` + tokenizer.

## 5. Disk consequence (new, important)
Running A4 locally means merging the LoRA adapter into the **full-precision Qwen3.5-4B base**, then converting to GGUF/MLX.
- Size: roughly 8 GB in bf16 for 4B parameters (estimate: 4B × 2 bytes), plus a quantised copy of a few GB.
- With **17 GB free**, this is tight. Plan: delete nothing automatically. Before Stage 1, ask whether the unused `gemma4:e2b` (7.16 GB, cached twice under two tags but stored once) can be removed to free space.
- Alternative: run the adapter with MLX directly on a 4-bit base, which avoids the bf16 copy. This needs a test.
