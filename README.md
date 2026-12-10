# Statute

**A fine-tuned 4B model that audits Indian GST invoices, fully offline.**
Built for the Adaption Adaptive Intelligence Challenge (Adaption × HackCulture 2026), theme *Build, Customize & Release Your Model*.

[![Tests](https://img.shields.io/badge/tests-259%20passed-2F6B4F.svg)](tests/)
[![Kaggle](https://img.shields.io/badge/Kaggle-live%20demo%20notebook-1F4D3A.svg)](https://www.kaggle.com/code/priyanshnarang/statute-indian-gst-audit-compliance-demo)
[![HF Models](https://img.shields.io/badge/Hugging%20Face-5%20models-2F6B4F.svg)](https://huggingface.co/priyansh2308)
[![HF Dataset](https://img.shields.io/badge/Hugging%20Face-SFT%20dataset-1F4D3A.svg)](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft)
[![License](https://img.shields.io/badge/license-Apache%202.0-6B6152.svg)](LICENSE)

| | Fine-tuned 4B (A4) | Regex rules (A0) |
|---|---|---|
| **600 fresh unseen invoices**, exact label | **85.7%** | 22.3% |
| **100 invoices in 8 never-seen layouts**, exact label | **41%** | 5% |
| **Real issues missed**, on every test set | **0%** | 0% |

All test invoices are synthetic. See [Limits](#limits) before quoting these numbers.

---

## Contents

1. [The problem](#the-problem)
2. [How it works](#how-it-works)
3. [Results](#results)
4. [How it was built and measured](#how-it-was-built-and-measured)
5. [Models and data on Hugging Face](#models-and-data-on-hugging-face)
6. [How we used Adaption](#how-we-used-adaption)
7. [Quick start](#quick-start)
8. [Limits](#limits)
9. [Repository layout](#repository-layout)

---

## The problem

Indian businesses must check every B2B purchase invoice before claiming input tax credit. A single wrong tax rate, the wrong tax head (CGST + SGST instead of IGST), a bad GSTIN or a missing mandatory field can cost the credit, plus 18% interest and penalties.

The obvious shortcuts both fail:

- **Prompting a large model to audit end to end** got **0%** of invoices exactly right on our dev set (hosted Gemma-4-26B) and flagged almost every clean invoice as faulty. Models guess tax rates and arithmetic.
- **Hand-written regex** works on layouts it was written for (78.3% on dev) and collapses on new ones (22.3%).

## How it works

![How Statute audits an invoice](docs/assets/architecture.png)

Statute splits the job in two:

1. **Read (neural).** A Qwen3.5-4B model, fine-tuned with Adaption AutoScientist, turns messy invoice text into typed JSON facts: parties, GSTINs, line items, rates and totals. It runs through Ollama as a 2.7 GB GGUF on a laptop.
2. **Decide (deterministic).** A rules engine in [`src/gst_audit/`](src/gst_audit/) checks those facts against GST law. The model never decides tax law, so it cannot invent a rate.

The engine covers:

| Area | Provision |
|---|---|
| Mandatory invoice particulars, invoice numbering | CGST Rules, Rule 46 |
| Intra-state (CGST + SGST) vs inter-state (IGST) | IGST Act s.7, 8, 10(1) |
| Which rate applies when rates change, incl. the 4-working-day bank-credit proviso | CGST Act s.12, 14 |
| Reverse charge declarations | CGST Act s.9(3), 9(4) |
| GSTIN structure and Mod-36 checksum, state codes | GSTIN format |
| Rates by HSN and date | Source-cited CBIC tables in [`rules/`](rules/) |

Anything outside these rules returns `NEEDS_REVIEW` or `OUT_OF_SCOPE` instead of a guess. Every finding cites the rule it comes from.

## Results

The fine-tuned reader (**A4**) and the regex baseline (**A0**) feed the same rules engine on the same invoices. "Exact" means the whole audit label matches: verdict plus every finding code.

| Test set | n | A4 exact | A0 exact | Gain (95% paired CI) | A4 verdict | A4 missed issues |
|---|---|---|---|---|---|---|
| **Fresh unseen invoices** (`hidden_v2`) | 600 | **85.7%** | 22.3% | **+63.3 pp** (+59.2, +67.5) | 92.2% | 0% |
| **8 never-seen layouts** (`ood_layouts`) | 100 | **41%** | 5% | **+36 pp** (+26, +46) | 67% | 0% |
| Frozen dev subset | 120 | 91.7% | 78.3% | +13.3 pp (+4.2, +22.5) | 95.8% | 0% |

![Benchmark delta](docs/assets/benchmark_delta.png)

- **`hidden_v2`** is 600 newly generated invoices with reserved layouts and state pairs (seed 4242), never used for training or tuning. Field accuracy: 99.4%.
- **`ood_layouts`** uses 8 text layouts that appear in no other split: marketplace table, ERP grid, e-invoice-style print, services letter, key=value export, two-column, Hindi-English bilingual and bill summary. Field accuracy is 96.4% vs 47.9%, but blank units or totals on unfamiliar layouts cause false "missing field" flags (false-positive rate 68.6%). This is our main weakness.
- CIs are paired bootstrap, 10,000 resamples ([`src/evaluation/paired_ci.py`](src/evaluation/paired_ci.py)). Raw files: [`results/stage1/`](results/stage1/).

**Negative result we kept:** forcing the model's output into a strict JSON schema at decode time made every raw output valid but cut accuracy, so Statute uses normal decoding plus a deterministic repair step. Details are in the [submission report](docs/SUBMISSION_REPORT.md).

## How it was built and measured

![How Statute was built and measured](docs/assets/process.png)

- **Two independent programs.** Generator A ([`src/gen/`](src/gen/)) makes invoices with known defects. Verifier B ([`src/verify/`](src/verify/)) re-derives every label without importing the engine. They agree 1.0 on every split, and [`tests/test_independence.py`](tests/test_independence.py) enforces the separation.
- **Test sets stay local.** `hidden_v2` and `ood_layouts` are gitignored, never uploaded, and never used for training. A guard test blocks committing their outputs.
- **Reproducible.** [`scripts/build_datasets.py`](scripts/build_datasets.py) and [`scripts/build_ood_layouts.py`](scripts/build_ood_layouts.py) rebuild every split from seeds.

## Models and data on Hugging Face

| Model | Size | Training rows | LoRA recipe | AutoScientist win rate¹ | Repository |
|---|---|---|---|---|---|
| **Qwen3.5-4B** (A4, used for all results above) | 4B dense | 3,939 | r=48, α=96, all-linear | 86.87% | [gst-audit-qwen3.5-4b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora) |
| Qwen3.5-9B | 9B dense | 8,933 | r=64, α=128, all-linear | 55.52% | [gst-audit-qwen3.5-9b-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora) |
| Qwen3.6-35B-A3B | 35B MoE, 3B active | 13,920 | r=8, α=8, q/v_proj | 42.08% | [gst-audit-qwen3.6-35b-moe-lora](https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora) |
| Gemma-4-31B-it | 31B dense | 55,348 | r=32, α=64, all-linear | 36.55% | [gst-audit-gemma-4-31b-lora](https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora) |
| Llama-3.3-70B | 70B dense | 53,794 | r=32, α=64, all-linear | 42.28% | [gst-audit-llama-3.3-70b-lora](https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora) |

¹ Reported by Adaption AutoScientist against each run's own evaluation data, not our test sets. They are not comparable across runs and are not our accuracy metric. Only the 4B model was benchmarked on our test sets.

**Dataset:** [priyansh2308/statute-indian-gst-sft](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft), with 3,939 train pairs and 1,000 `train_dev` pairs. Test splits are not included.

## How we used Adaption

| Feature | What we did |
|---|---|
| **AutoScientist** | 5 LoRA fine-tuning runs, 4B to 70B. The 4B adapter is the shipped model. |
| **Datasets: adapt, augment, localize** | Grew 3,939 verified seed rows into corpora up to 55,348 rows, including 6 Indian languages (hi, ta, mr, kn, te, gu). |
| **Datasets: invent** | Generated 14,000 dispute and audit rows: 10k statutory audit, 4k Section 132 fraud and circular trading. |
| **Custom evals** | LLM-judge rubric scores of 3.88/10 vs 3.26/10 base on the 13.9k corpus, and 3.08 vs 2.83 on the 55k corpus. These are low in absolute terms, so we treat them as exploratory. |
| **Responses API** | An exploratory, anecdotal comparison of 6 hosted models on 9 handwritten cases. It is not a benchmark. |

![AutoScientist runs across architectures](docs/assets/scaling_laws.png)

## Quick start

**Try it without installing anything:** open the [Kaggle notebook](https://www.kaggle.com/code/priyanshnarang/statute-indian-gst-audit-compliance-demo). It clones this repo and audits 5 sample invoices, and you can paste your own.

**Run locally:**

```bash
pip install -r requirements.txt
PYTHONPATH=src pytest                      # 259 tests, about 10 s
```

**Run the web app** (needs [Ollama](https://ollama.com) with the `gst-audit-a4` model for the neural reader; the regex reader works without it):

```bash
ollama serve                               # in one terminal
bash scripts/run_app.sh                    # then open http://127.0.0.1:8765
```

The app shows regex and the model side by side, a rupee exposure card (ITC disallowance, tax shortfall, 18% interest, penalties) and a one-click Form GST DRC-01A draft. Invoices never leave your machine.

**Rebuild the data and re-run the benchmark:**

```bash
PYTHONPATH=src python scripts/build_datasets.py
PYTHONPATH=src python -m evaluation.run_headroom --split data/hidden/hidden_v2 --arm A4 --out results/stage1/A4_hidden_v2
PYTHONPATH=src python -m evaluation.paired_ci results/stage1/A0_rules_hidden_v2 results/stage1/A4_hidden_v2
```

## Limits

- **All test invoices are synthetic.** We have not yet measured Statute on real invoices. [docs/REAL_INVOICES.md](docs/REAL_INVOICES.md) describes the tooling for anonymising and labelling them.
- **Unfamiliar layouts are the weak spot:** 41% exact on never-seen layouts, against 85.7% on held-out layouts from the training family. More layout variety in training is the next step.
- **About 30% of raw model outputs** need a small automatic repair before the engine reads them.
- **Speed:** about 30 s per invoice on a laptop. That suits batch pre-audit, not real time.
- **Rule coverage is a defined subset of GST.** Everything else abstains.
- **Data incident, disclosed:** on 27 Nov 2026, per-item regex outputs for the original hidden split were committed by mistake. They were removed on 2 Dec and purged from git history on 3 Dec, and a guard test now blocks this. The headline numbers use the fresh `hidden_v2` split built afterwards.

Statute is an analytical aid. Its findings cite statutory provisions but are not legal or tax advice.

## Repository layout

```
src/gst_audit/   deterministic GST rules engine, rate tables, schema
src/gen/         Generator A: synthetic invoices and 8 unseen layouts
src/verify/      Verifier B: independent label check
src/evaluation/  benchmark harness, metrics, paired CIs, Ollama client
src/app/         offline web app (FastAPI, 127.0.0.1:8765)
tests/           259 tests: legal golden cases, independence, leakage guards, API
rules/           source-cited CBIC rate tables
scripts/         dataset builders, charts, diagrams, notebook generator
kaggle/          Kaggle notebooks (demo, merge + quantise)
results/         aggregate metrics and CIs (no test-set text)
docs/            submission report, rules sources, assets
```

**More detail:** [submission report](docs/SUBMISSION_REPORT.md) · [model fleet benchmark](research/phase3/03_FINAL_FLEET_BENCHMARK.md)

Licensed under Apache 2.0.
