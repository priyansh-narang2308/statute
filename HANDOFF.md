# GST-Audit — Handoff (for Antigravity or any new agent)

Written 2026-11-26. Read this first, then `README.md`, then `research/phase3/02_GATE_AND_NEXT_STAGE.md` (the live spend and status log).

---

## 1. What this project is

**GST-Audit** checks Indian GST invoices. It is our entry to the **Adaption Adaptive Intelligence Challenge** (Adaption × HackCulture).

How it works:
1. A **reader** turns invoice text into a structured JSON extraction. The reader is either regex rules or an LLM.
2. A deterministic **rules engine** (`src/gst_audit/`) audits that extraction. It checks:
   - GSTIN checksum
   - place of supply (IGST vs CGST+SGST)
   - time of supply
   - HSN rate on the invoice date
   - arithmetic
   - Rule 46 fields
   - bank / SEZ exceptions
3. It returns one of four verdicts: `PASS_CHECKED_SUBSET`, `ISSUES_FOUND`, `NEEDS_REVIEW` or `OUT_OF_SCOPE`. Each finding cites its rule.

**Core idea:** the LLM only reads the invoice and the engine decides. The engine is verified: gold extractions reproduce every gold label, an agreement of 1.0. That means every model error is an *extraction* error, which is exactly what fine-tuning fixes.

---

## 2. Competition facts

Source: `research/01_COMPETITION_FORENSICS.md`. Every fact there is verified unless it is marked otherwise.

**Dates (IST):**

| Event | Dates |
|---|---|
| Submission window | 10 Dec 18:00 → 17 Dec 23:59 |
| Judging and shortlist | 18–19 Dec |
| Finalists present live | 19 Dec, 11:00–18:00 |

**Judging criteria:**
1. Measurable improvement over baseline.
2. Quality and originality of the adapted dataset.
3. Real-world impact.
4. Use of Adaptive Data, AutoScientist and Visualize.
5. Open release quality (model card, docs, reproducibility) and submission on **Kaggle and HF**.

**Prizes:** $1,500 / $1,000 / $500.

**Weekly giveaways:**

| Week | Dates | Winner announced | Prize |
|---|---|---|---|
| 1 | 23–28 Nov | Sat 28 Nov | Logitech MX Keypad |
| 2 | 29 Nov–5 Dec | Sat 5 Dec | Logitech MX Master 4 |
| 3 | 6–12 Dec | Sat 12 Dec | Marshall speaker |

- Winners are picked by "top usage". The page says **tokens** in one place and **credits** in another, so this is **CONFLICTING and unresolved**.
- A LinkedIn post is part of the giveaway. Bonus credits for social posts are also CONFLICTING: assume none.
- **Do not assume that spending more credits wins.** Ask the organisers (HackCulture/Discord) which metric counts before burning credits for the giveaway.

---

## 3. Hard rules from the user (verbatim intent, must be obeyed)

- **No new money.** No upgrades, top-ups, paid APIs, paid datasets, paid hosting or paid downloads.
- **No Adaption credit-consuming operation without the user's explicit approval for that exact operation.** Always quote the cost first.
- **The hidden eval set (`data/hidden/`) stays local and gitignored.** Never upload it anywhere, including Adaption and any external API.
- **Never fabricate** a source, API feature, benchmark, cost or judging requirement.
- **Account and competition actions are off limits.** Do not modify the Adaption account, create API keys, submit to the competition, publish model weights or publish a LinkedIn post without approval.
- **Stop and ask before:**
  - downloading another model
  - deleting cached models or any file
  - spending credits
  - uploading datasets
  - starting training
- **The Mac (16 GB RAM, about 17 GB free disk) froze once.** Loading Qwen3.5-4B in bf16 and merging the LoRA caused about 5 GB of swap.
  - Never run full-precision 4B work locally.
  - Before anything heavy, state the disk and RAM needs.
  - Keep at least 4 GB of disk and 6 GB of RAM free.
- **Commit and push rules:**
  - Use Conventional Commits.
  - **Never add a Co-Authored-By or AI trailer.**
  - No "Phase N:" subjects.
  - Do not push unless asked.
- **Sign-ins:** never type passwords. The user signs in themselves.

---

## 4. Adaption account state

- Credits used: **40**, about **2,510 left**.
- **AutoScientist training is DONE** and cost 0 credits, under the free-month voucher.

| Item | Value |
|---|---|
| Model | `adaption_qwen3_5_4b_indian_gst_invoice_extra_5f7ec2d2` |
| finetune_job_id | `738c1546-58ec-4f2c-b8f9-eca046671e69` |
| experiment | `5f7ec2d2-8129-4a29-b02e-57b99191120f` |
| Recipe | Qwen/Qwen3.5-4B, LoRA r48 / alpha96, 5 epochs, lr 1e-5 cosine, 215 steps |
| App-reported win rate | 87 vs 13; domain 70 vs 40 |
| Final eval loss | 0.0010 |

- Those win rates come from Adaption's own evals, which are derived from the training data. **They are NOT our metric.** Our metric is M4 on `data/hidden`.
- **Adaption cannot host the fine-tuned model.** The Responses API serves catalog models only. Prices are in `research/phase3/02_GATE_AND_NEXT_STAGE.md`. The cheapest are deepseek-v4-flash at $0.045 / $0.14 per 1M tokens and qwen3.8-27b.
- **The adapter was downloaded** to `models/a4_adapter/` (262 MB, gitignored).

| File | sha256 |
|---|---|
| `adapter_model.safetensors` | `0fe29fd18c3bc5d1779f536213ba6eee7fc9bff8f8e8df8d61656b740801c995` |
| `adapter_config.json` | `831c97c6837567421e2bf8e81139446903e5dfe93d0ece60c18180b41b5eb066` |

  - Its config points to the private `togethercomputer/Qwen3.5-4B`. Use the public `Qwen/Qwen3.5-4B` at revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` (apache-2.0).
  - The original tgz is also in `~/Downloads/`. Ask before deleting it.
- **Training prompt format** (this must match at inference):
  ```
  <|im_start|>user\n{SFT_SYSTEM}\n\nINVOICE TEXT:\n{text}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n
  ```
  This is a single user turn with `enable_thinking=False`. `tests/test_sft_export.py` guards it.

---

## 5. Results so far

Dev subset, Stage 0. Full table in `research/phase3/01_STAGE0_RESULTS.md`.

| Arm | What | M4 exact |
|---|---|---|
| A0 | regex rules → engine | **0.808** (full dev), 0.783 (subset) |
| A3v2 | gemma4:e2b (Ollama) + prompt v2 → engine | 0.258 |
| **A4** | fine-tuned Qwen3.5-4B LoRA → engine | **not yet measured** ← the key missing number |

To win criterion 1, A4 must beat A0, especially on heavy noise (A0 scores 0.61 there) and on the hidden split's unseen templates.

---

## 6. Repo map

| Path | What |
|---|---|
| `src/gst_audit/` | rules engine (`engine.py`, `pos.py`, `tos.py`, `rates.py`, `gstin.py`, `schema.py`) |
| `rules/rate_table.csv`, `rules/sources/` | rate table and cited legal sources |
| `src/gen/` | synthetic invoice generator and noise/rendering |
| `data/` | `train`, `train_dev`, `prompt_dev`, `dev`, `hidden` (**local only**), `sft`, `MANIFEST.json` |
| `src/evaluation/` | `run_headroom.py` (eval arms), `metrics.py`, `prompts.py` (`SFT_SYSTEM`), `llm.py` (Ollama), `rules_parser.py` |
| `src/evaluation/hf_local.py`, `scripts/smoke_a4.py` | **HEAVY, these froze the Mac.** Do not run. To be retired. |
| `src/app/` | local FastAPI web app (`scripts/run_app.sh`, port 8765), with 10 synthetic samples and plain-language explanations |
| `tests/` | 229 tests, all passing (`PYTHONPATH=src pytest -q`) |
| `research/` | research, the risk register and the source ledger. `phase3/02_GATE_AND_NEXT_STAGE.md` is the live log. |
| `docs/` | `RULES.md`, `DATASET.md`, `SETUP.md`, schemas |

---

## 7. Next steps, in priority order

1. **Kaggle notebook: merge and quantize, off the Mac.**
   - Write `kaggle/a4_merge_quantize.ipynb`, ideally generated by a script.
   - **The user** uploads `models/a4_adapter` as a **private** Kaggle dataset. The notebook needs Internet on; a GPU is optional.
   - Notebook steps:
     1. `pip install transformers==5.16.1 peft==0.22.0`
     2. Download `Qwen/Qwen3.5-4B` at the pinned revision.
     3. Verify the adapter sha256 values.
     4. Merge on CPU (about 30 GB RAM) and save.
     5. Sanity-check on 2 **train** invoices. Never use dev or hidden ones.
     6. Clone llama.cpp and run `convert_hf_to_gguf.py --outtype f16`. **Don't** install its requirements, which may downgrade torch.
     7. Build `llama-quantize`, quantize to **Q4_K_M** (about 2.7 GB) and test with `llama-server`.
     8. Write a manifest JSON with hashes, revisions and the llama.cpp commit.
   - **Risk:** llama.cpp support for the `Qwen3_5ForConditionalGeneration` hybrid (linear + full attention) is unverified. If conversion fails, report it honestly and do not fake it.
2. **Local Ollama import (light, about 3.5 GB RAM).**
   - Write a Modelfile: `FROM ./gst-audit-a4-q4_k_m.gguf`, a TEMPLATE reproducing the training format above, `PARAMETER stop <|im_end|>` and `temperature 0`.
   - Then run `ollama create gst-audit-a4`.
   - Write `scripts/import_a4_ollama.sh` with sha256, disk and RAM checks.
3. **Switch the A4 arm to Ollama.**
   - In `run_headroom.py`, use `gst-audit-a4:latest` with a single user message, and add it to `llm.ALLOWED_MODELS`.
   - Retire `hf_local.py` and `smoke_a4.py`.
   - The app already lists `gst-audit-a4:latest` as a reader.
4. **Evaluation.**
   - Run A4 on dev, then on **hidden** (local only).
   - Compare against A0 and A3v2 with 95% CIs.
   - Update the results docs. Claim nothing until this is measured.
5. **Release** (judging criterion 5; each publish needs the user's approval): model card, Kaggle and HF upload of weights and dataset (never the hidden split), README and a demo video for the 19 Dec presentation.
6. **Optional credit use** (each operation needs the user's yes plus a cost quote):
   - a hosted reference arm, e.g. deepseek-v4-flash or qwen3.8-27b on **dev only**
   - Adaptive Data / Visualize usage for criterion 4
   - This doubles as giveaway usage *if* the metric is credits or tokens.
7. **LinkedIn draft for the giveaway:** draft it only and never post it. It can say the app runs locally. It must make no A4 claims until the hidden eval is done.

---

## 8. Known gotchas

- httpx 0.28 is incompatible with the bundled starlette TestClient. The tests use `httpx.ASGITransport`; don't "fix" this by upgrading.
- The Adaption export is **zstd**, not gzip. Unpack it with `tar -xf`.
- For HF downloads, set `HF_HUB_DISABLE_XET=1` and resume with a retry loop.
- A token or cookie-based fetch to the Adaption download endpoint was blocked by the safety classifier. Use the app's UI buttons with the user instead.
