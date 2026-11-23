# 07 — Model & Training Feasibility

**Sources:**
- docs "Supported models" (S7, re-fetched 2026-11-23). The runtime `autoscientist.list_models()` is authoritative, but calling it needs an API key, and none has been created.
- HF/Ollama listings.

## 1. Candidate bases (small enough to evaluate locally on M4 16 GB)

| Model (AutoScientist ID) | Size | Methods | Reasoning training | Min rows | Max LoRA r | Licence | Local run (4-bit) | Notes |
|---|---|---|---|---|---|---|---|---|
| **Qwen/Qwen3.5-4B** | 4B (≈4.7B per a third-party listing) | SFT, DPO (LoRA) | **true** | 1,000 | 64 | **Apache-2.0** (CORROBORATED by mirrors; official LICENSE file present, tag not seen) | Yes: `qwen3.5:4b` is in the Ollama library; MLX-4bit conversions exist | Multimodal row in the docs table, text works. **Primary candidate.** |
| google/gemma-3-4b-it | 4B | SFT, DPO (LoRA, full) | false | 1,000 | 64 | Gemma Terms of Use (redistribution allowed with terms; VERIFY) | Yes | Strong multilingual. Fallback. |
| meta-llama/Llama-3.2-3B-Instruct | 3B | SFT, DPO (LoRA, full) | false | 1,000 | 64 | Llama 3.2 Community Licence (attribution, AUP; VERIFY) | Yes | Older cutoff, so likely more headroom on GST 2.0 |
| Qwen/Qwen3.5-9B | 9B | SFT, DPO | false | 1,000 | 64 | Apache-2.0 (INFERRED) | Tight (≈6 GB at 4-bit) | **Invent paper: base beat the synthetic fine-tune.** Avoid unless E1 shows headroom. |
| Qwen/Qwen3.5-0.8B | 0.8B | SFT, DPO | false | 1,000 | 64 | Apache-2.0 (INFERRED) | Trivial | May lack the capacity for JSON + arithmetic |
| Llama-3.3-70B / gpt-oss-120B / Nemotron-Super | 70–120B | — | — | 1,000–10,000 | 64 | Various | **No.** Hosted evaluation only. | Breaks independent local evaluation under zero cash |

**Model decision rule (to apply after E1, not yet):**
1. Pick the smallest model whose **base score is low enough to leave headroom**: e.g. finding-F1 < 0.6 on the dev set.
2. It must also produce **parseable JSON in ≥80% of cases with a prompt**, so it has the capacity to learn.

## 2. Headroom: not yet measured
- **Status:** UNKNOWN. No result is claimed.
- **Plan:** experiment **E1** (file 09). Run Qwen3.5-4B, Gemma-3-4B and Llama-3.2-3B locally via Ollama on 200 dev invoices with zero-shot and few-shot prompts.
- **Cost:** 0 credits; about 3 GB disk per model (17 GB free, so pull one at a time and remove after).
- **Downloading model weights needs your approval** (several GB from ollama.com).
- **Hypotheses (UNTESTED):**
  - Small models will fail on: date-dependent post-22-Sep-2025 rates, inter- vs intra-state determination from GSTIN prefixes, multi-line arithmetic, Indian amount-in-words, and calibrated "clean invoice" verdicts.

## 3. Training path on Adaption
1. **Upload our verified JSONL as a local file with `processing_mode="raw"`.** Raw passthrough is allowed only for local uploads (VERIFIED). This avoids Adapt rewriting labels.
2. AutoScientist SFT on Qwen3.5-4B, LoRA:
   - `train_on_inputs=false`
   - `data_format="chat"`
   - `max_iterations` 1–2
   - **domain augmentation 0 vs N as an ablation**: augmentation retrieves unverified rows, which is risky for label fidelity
   - general augmentation: small, to limit forgetting
3. Optional DPO (≥12,000 rows required):
   - chosen = verified audit
   - rejected = the **base model's own wrong audit**, collected locally in E1/E3 (failure-weighted preference pairs)
4. Download the LoRA tgz, merge into the base locally (peft on CPU/MPS; ~8 GB RAM for 4B in bf16, feasible), quantize, evaluate locally.

**Unknowns:**
- per-run credit cost
- whether the platform's automatic eval suits JSON outputs
- domain assignment
- LoRA format (competitor cards suggest standard PEFT adapters)

## 4. Release feasibility
- **Apache-2.0 base + our adapter/merged weights:** releasable on HF and Kaggle.
- **Synthetic dataset:** releasable under CC-BY-4.0 (our choice).
- **Open item:** the plans page lists a "Commercial licence for model checkpoints and data" only for Enterprise, while the ToS is silent on outputs. Organizer question 11 (phase1_5/01).
- **Mitigation:** release under a non-commercial-compatible licence if the answer is restrictive, e.g. CC-BY-NC for data, with the adapter licence matching the base's terms.
