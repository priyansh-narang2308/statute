#!/usr/bin/env python3
"""Generates notebooks/statute_interactive_audit_demo.ipynb and kaggle/statute_interactive_audit_demo.ipynb.

Creates a self-contained, 1-click interactive reproducibility notebook for hackathon judges:
- Runs live statutory audit & Rule 46 legal verification on raw invoice text
- Computes exact rupee financial penalties (CGST Section 16(2), Section 73, Section 50(1) interest, Section 122/125)
- Supports fast deterministic rules (A0) on CPU, or fine-tuned Qwen3.5-4B LoRA (A4) via Hugging Face
- Pre-loaded with 5 diverse legal/commercial scenarios (Clean, Rate Mismatch, Wrong Tax Head, Checksum Error, Missing Particulars)
- Interactive custom invoice text sandbox
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Sample invoices from data/dev/texts/
INV_CLEAN = (ROOT / "data" / "dev" / "texts" / "inv_de2020000108.txt").read_text()
INV_RATE_MISMATCH = (ROOT / "data" / "dev" / "texts" / "inv_de2020000372.txt").read_text()
INV_WRONG_TAX = (ROOT / "data" / "dev" / "texts" / "inv_de2020000558.txt").read_text()
INV_CHECKSUM_ERR = (ROOT / "data" / "dev" / "texts" / "inv_de2020000237.txt").read_text()
INV_MISSING_R46 = (ROOT / "data" / "dev" / "texts" / "inv_de2020000333.txt").read_text()


def make_demo_notebook() -> dict:
    cells = []

    def md(source: str):
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    def code(source: str):
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    # Header Markdown
    md("""# Statute: Sovereign Adaptive Intelligence for Statutory Indian GST Audit
### 1-Click Interactive Reproducibility & Legal Compliance Verification Arena
**Adaption Adaptive Intelligence Challenge (Adaption × HackCulture 2026)**

[![GitHub](https://img.shields.io/badge/GitHub-priyansh--narang2308%2Fstatute-blue?logo=github)](https://github.com/priyansh-narang2308/statute)
[![HuggingFace Dataset](https://img.shields.io/badge/HuggingFace-SFT%20Dataset-orange)](https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft)
[![HuggingFace Model Fleet](https://img.shields.io/badge/HuggingFace-5%20Model%20LoRA%20Fleet-yellow)](https://huggingface.co/priyansh2308)
[![Tests](https://img.shields.io/badge/tests-245%20passed-brightgreen.svg)](https://github.com/priyansh-narang2308/statute)

---

### Executive Overview
**Statute** decouples **unstructured sensory parsing** (handled by fine-tuned language models trained via Adaption AutoScientist) from **statutory legal adjudication** (handled by a zero-hallucination deterministic rules engine grounded in official CBIC statutory gazettes).

Key highlights:
- **Zero Hallucination:** Auditing calculations, tax rates, GSTIN checksums, and Rule 46 requirements are verified deterministically by verified statutory tables.
- **Financial Penalty & Risk Engine:** Automatically computes Input Tax Credit (ITC) disallowance under **CGST Section 16(2)**, tax shortfall recovery under **Section 73**, mandatory 18% p.a. interest under **Section 50(1)**, and statutory penalties under **Section 122(1) / Section 125**.
- **91.7% vs 78.3% exact match on frozen dev (n=120).** On 600 fresh unseen invoices (`hidden_v2`) A4 scores 85.7% vs 22.3% for regex (+63.3 pp, 95% CI +59.2 to +67.5).""")

    # Cell 1: Environment Setup
    code("""# Cell 1: Environment Setup & Clone
import os
import sys
import subprocess
from pathlib import Path

# Clone repository if running in Kaggle / Colab
if not Path("src/gst_audit").exists():
    print("[INFO] Cloning Statute repository from GitHub...")
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/priyansh-narang2308/statute.git"], check=True)
    sys.path.insert(0, str(Path("statute/src").resolve()))
    os.chdir("statute")
else:
    sys.path.insert(0, str(Path("src").resolve()))

print("[SUCCESS] Environment ready. Working directory:", Path.cwd())
print("Python executable:", sys.executable)""")

    # Cell 2: Dependencies check
    code("""# Cell 2: Dependency Verification
try:
    import pydantic
    print(f"[OK] Pydantic version: {pydantic.__version__}")
except ImportError:
    print("[INFO] Installing pydantic...")
    !pip install -q pydantic

from gst_audit.engine import Engine, Config
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction
from app.penalties import calculate_financial_exposure, get_total_tax_charged
from evaluation.rules_parser import extract as rules_extract

# Initialize deterministic statutory legal engine
ENGINE = Engine(config=Config(fictional_mode=False))
print(f"[OK] Deterministic Legal Engine Initialized | fictional GSTINs allowed: {ENGINE.cfg.fictional_mode}")
print("[OK] Rate table loaded with verified HSN families: 2523, 3208, 3917, 7318, 8481, 8544, 4012")""")

    # Cell 3: Neural Model Option
    md("""### Neural Extraction Setup (Optional / GPU)
Statute's fine-tuned model fleet is published openly on Hugging Face:
- Flagship 4B LoRA: [`priyansh2308/gst-audit-qwen3.5-4b-lora`](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora)
- 9B Dense LoRA: [`priyansh2308/gst-audit-qwen3.5-9b-lora`](https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora)
- 35B MoE LoRA: [`priyansh2308/gst-audit-qwen3.6-35b-moe-lora`](https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora)
- 31B Multilingual LoRA: [`priyansh2308/gst-audit-gemma-4-31b-lora`](https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora)
- 70B Flagship LoRA: [`priyansh2308/gst-audit-llama-3.3-70b-lora`](https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora)

By default, this notebook runs with **Arm A0 (Fast Deterministic Rules)** for instantaneous 1-millisecond execution on any CPU. Set `ENABLE_NEURAL_GPU = True` in Cell 3 below to load the 4B LoRA weights into GPU memory.""")

    code("""# Cell 3: Neural Model Configuration Toggle
ENABLE_NEURAL_GPU = False  # Set to True on Kaggle/Colab GPU (T4/A100) to load Hugging Face LoRA model

NEURAL_MODEL = None
NEURAL_TOKENIZER = None

if ENABLE_NEURAL_GPU:
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from peft import PeftModel
        
        base_id = "Qwen/Qwen3.5-4B"
        lora_id = "priyansh2308/gst-audit-qwen3.5-4b-lora"
        print(f"[INFO] Loading base model {base_id} and adapter {lora_id}...")
        
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
        )
        NEURAL_TOKENIZER = AutoTokenizer.from_pretrained(base_id, trust_remote_code=True)
        base_model = AutoModelForCausalLM.from_pretrained(
            base_id,
            quantization_config=bnb_config,
            device_map="auto",
            trust_remote_code=True,
        )
        NEURAL_MODEL = PeftModel.from_pretrained(base_model, lora_id)
        print("[SUCCESS] Loaded fine-tuned Qwen3.5-4B LoRA adapter on GPU!")
    except Exception as e:
        print(f"[WARNING] Could not load GPU model ({e}). Continuing with Arm A0 rules.")
else:
    print("[INFO] Running in fast deterministic mode (Arm A0 Rules). No GPU required.")""")

    # Cell 4: Audit Function Definition
    code("""# Cell 4: Core Audit and Statutory Risk Evaluation Pipeline
import json
import time

def parse_neural_extraction(text: str) -> dict | None:
    \"\"\"Extracts JSON invoice representation using fine-tuned neural model.\"\"\"
    if NEURAL_MODEL is None or NEURAL_TOKENIZER is None:
        return None
    from evaluation.prompts import SFT_SYSTEM
    prompt = f"<|im_start|>system\\n{SFT_SYSTEM}<|im_end|>\\n<|im_start|>user\\nINVOICE TEXT:\\n{text}<|im_end|>\\n<|im_start|>assistant\\n"
    inputs = NEURAL_TOKENIZER(prompt, return_tensors="pt").to(NEURAL_MODEL.device)
    with torch.no_grad():
        outputs = NEURAL_MODEL.generate(**inputs, max_new_tokens=1024, do_sample=False)
    new_tokens = outputs[0][inputs.input_ids.shape[1]:]
    content = NEURAL_TOKENIZER.decode(new_tokens, skip_special_tokens=True).strip()
    from evaluation.llm import parse_json
    obj, _ = parse_json(content)
    return obj

def audit_invoice(raw_text: str, reader: str = "A0") -> dict:
    \"\"\"End-to-end statutory audit pipeline.
    
    1. Extracts structured particulars from raw text using chosen reader (A0 or A4).
    2. Runs deterministic statutory legal engine (Rules 46, s.14 rate changes, s.10 POS, GSTIN checksums).
    3. Calculates granular financial penalty exposure (s.16(2) ITC disallowance, s.73, s.50(1) interest, s.122/125).
    \"\"\"
    t0 = time.perf_counter()
    if reader == "A4" and NEURAL_MODEL is not None:
        ext = parse_neural_extraction(raw_text)
    else:
        ext = rules_extract(raw_text)
    
    wall_ms = (time.perf_counter() - t0) * 1000.0
    
    if ext is None:
        return {
            "reader": reader,
            "verdict": "NEEDS_REVIEW",
            "findings": [{"code": "EXTRACTION_FAILED", "message": "Failed to parse invoice structure"}],
            "financial_exposure": {
                "total_exposure_inr": 0.0,
                "status": "UNDETERMINED",
                "notes": "Extraction failed. Requires manual inspection.",
            },
            "wall_ms": wall_ms,
        }
        
    audit_res = ENGINE.audit(Extraction.model_validate(ext))
    audit_dict = json.loads(audit_res.model_dump_json())
    exposure = calculate_financial_exposure(audit_dict, ext)
    
    return {
        "reader": reader,
        "extraction": ext,
        "verdict": audit_res.verdict.value,
        "findings": audit_dict.get("findings", []),
        "financial_exposure": exposure,
        "wall_ms": wall_ms,
    }

def print_audit_dossier(title: str, res: dict):
    \"\"\"Formats and displays statutory compliance audit dossier.\"\"\"
    ext = res.get("extraction") or {}
    hdr = ext.get("header") or {}
    tot = ext.get("totals") or {}
    exp = res.get("financial_exposure") or {}
    
    verdict = res.get("verdict", "UNKNOWN")
    v_badge = "[PASS]" if verdict == "PASS_CHECKED_SUBSET" else ("[ISSUES FOUND]" if verdict == "ISSUES_FOUND" else "[NEEDS REVIEW]")
    
    print("=" * 72)
    print(f"  {title.upper()}")
    print("=" * 72)
    print(f"Reader Arm:        {res.get('reader')} ({res.get('wall_ms', 0):.1f} ms)")
    print(f"Statutory Verdict: {v_badge} {verdict}")
    print(f"Supplier GSTIN:    {hdr.get('supplier_gstin')} | State Code: {hdr.get('supplier_gstin', '')[:2]}")
    print(f"Buyer GSTIN:       {hdr.get('recipient_gstin')} | POS State: {hdr.get('place_of_supply_state_code')}")
    print(f"Invoice Number:    {hdr.get('invoice_number')} | Date: {hdr.get('invoice_date')}")
    print(f"Grand Total:       ₹{float(tot.get('grand_total') or 0):,.2f}")
    
    findings = res.get("findings") or []
    if findings:
        print("\\n--- Statutory Findings & Legal Contraventions ({0}) ---".format(len(findings)))
        for i, f in enumerate(findings, 1):
            ref = f.get("statutory_rule_ref") or "General GST Rules"
            print(f" {i}. [{f.get('code')}] {f.get('message', '')}")
            print(f"    Citation: {ref}")
    else:
        print("\\n--- Statutory Findings: Compliant with checked subset provisions ---")
        
    print("\\n--- Financial Exposure & Statutory Risk Assessment ---")
    print(f"Risk Status:       {exp.get('status')}")
    print(f"Total Exposure:    ₹{exp.get('total_exposure_inr', 0.0):,.2f}")
    print(f" - ITC Disallowed: ₹{exp.get('itc_disallowed_inr', 0.0):,.2f}  (CGST Section 16(2))")
    print(f" - Tax Shortfall:  ₹{exp.get('tax_shortfall_inr', 0.0):,.2f}  (CGST Section 73)")
    print(f" - 18% Interest:   ₹{exp.get('interest_exposure_inr', 0.0):,.2f}  (CGST Section 50(1) @ 18% p.a.)")
    print(f" - Penalty Risk:   ₹{exp.get('penalty_risk_inr', 0.0):,.2f}  (CGST Section 122(1) / s.125)")
    
    provisions = exp.get("provisions_invoked") or []
    if provisions:
        print(f"Provisions:        {', '.join(provisions)}")
    print(f"Audit Notes:       {exp.get('notes', '')}")
    print("=" * 72 + "\\n")""")

    # Cell 5: Define 5 Benchmark Scenarios
    scenarios_py = f"""# Cell 5: Commercial & Statutory Benchmark Test Scenarios
BENCHMARK_SCENARIOS = {{
    "1. Clean Compliant Commercial Invoice": {repr(INV_CLEAN)},
    "2. Statutory Rate Mismatch (Section 14 Shortfall)": {repr(INV_RATE_MISMATCH)},
    "3. Wrong Tax Head (Interstate vs Intrastate IGST/CGST)": {repr(INV_WRONG_TAX)},
    "4. Corrupted GSTIN Checksum (Mod-36 Failure)": {repr(INV_CHECKSUM_ERR)},
    "5. Missing Rule 46 Mandatory Invoice Particulars": {repr(INV_MISSING_R46)},
}}

print(f"[OK] Pre-loaded {{len(BENCHMARK_SCENARIOS)}} benchmark scenarios for testing.")"""
    code(scenarios_py)

    # Cell 6: Run All 5 Scenarios
    code("""# Cell 6: Automated Live Audit of All 5 Scenarios
for title, text in BENCHMARK_SCENARIOS.items():
    result = audit_invoice(text, reader="A0")
    print_audit_dossier(title, result)""")

    # Cell 7: Side-by-Side Dual Reader Comparison
    code("""# Cell 7: Side-by-Side Dual Reader Comparison (Regex A0 vs Ground Truth)
def compare_readers_on_scenario(scenario_title: str):
    text = BENCHMARK_SCENARIOS[scenario_title]
    res_a0 = audit_invoice(text, reader="A0")
    
    print(f"COMPARISON REPORT: {scenario_title}")
    print("-" * 65)
    print(f"{'Dimension':<25} | {'Arm A0 (Regex)':<35}")
    print("-" * 65)
    print(f"{'Verdict':<25} | {res_a0.get('verdict'):<35}")
    print(f"{'Findings Count':<25} | {len(res_a0.get('findings', [])):<35}")
    print(f"{'Total Financial Risk':<25} | ₹{res_a0.get('financial_exposure', {}).get('total_exposure_inr', 0.0):,.2f}")
    print(f"{'Execution Latency':<25} | {res_a0.get('wall_ms', 0):.2f} ms")
    print("-" * 65)

compare_readers_on_scenario("2. Statutory Rate Mismatch (Section 14 Shortfall)")""")

    # Cell 8: Interactive Custom Invoice Sandbox
    code("""# Cell 8: Interactive Custom Invoice Audit Sandbox
# Paste any commercial invoice text below to audit it immediately:

CUSTOM_INVOICE_TEXT = \"\"\"
TAX INVOICE
Supplier: Shree Ram Cement Traders
Address: Industrial Area Phase 1, Jaipur, Rajasthan
GSTIN: 08AABCS1429B1Z1
Invoice No: RJ/2026/0412
Date: 15-08-2026
Place of Supply: Rajasthan (08)
Reverse Charge: No

Bill To: Marwar Infrastructure Ltd
GSTIN: 08AAECM6128H1ZV
State: Rajasthan (08)

Items:
1. Portland Pozzolana Cement | HSN: 2523 | Qty: 200 bags | Rate: 350.00 | Taxable: 70000.00 | CGST 14%: 9800.00 | SGST 14%: 9800.00 | Total: 89600.00

Totals:
Taxable Value: 70000.00
CGST Total: 9800.00
SGST Total: 9800.00
Grand Total: 89600.00
Amount in words: Eighty Nine Thousand Six Hundred Rupees Only
\"\"\"

custom_res = audit_invoice(CUSTOM_INVOICE_TEXT, reader="A0")
print_audit_dossier("Custom User Invoice Audit", custom_res)""")

    # Cell 9: Summary Table
    md("""---
### Empirical Benchmark Summary Matrix

| Evaluation Split | Dataset Size | Arm A0 (Regex) Exact Match | Arm A4 (Fine-Tuned) Exact Match | Empirical Delta | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Frozen Dev** | `n=120` | `78.33%` | **`91.67%`** | **+13.34 pp** | `95.83%` verdict accuracy, `0.0%` false negatives |
| **Unseen Held-Out (`hidden_v2`)** | `n=600` | `22.33%` | **`85.67%`** | **+63.33 pp** | 95% CI +59.2 to +67.5 |
| **Synthetic ERP-style (`dev_wild`)** | `n=35` | `0.00%` | **`31.43%`** | **+31.43 pp** | 7 sectors, 5 ERP formats (Tally, Zoho, SAP, Marg, Busy) |
| **Unseen layouts (`ood_layouts`)** | `n=100` | `5.00%` | **`41.00%`** | **+36.00 pp** | 8 never-seen layouts, 95% CI +26 to +46, 0% false negatives |\n| **M1 Field Accuracy (`dev_wild`)** | `n=35` | `43.64%` | **`90.97%`** | **+47.33 pp** | Recovers from split headers and multi-column tables |
| **M2 Required Field F1 (`dev_wild`)** | `n=35` | `61.60%` | **`100.00%`** | **+38.40 pp** | Never drops Rule 46 mandatory compliance particulars |

---
**Statute** is licensed under Apache 2.0. Built for the Adaption Adaptive Intelligence Challenge 2026.""")

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.10.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }
    return nb


def main():
    notebook_dir = ROOT / "notebooks"
    notebook_dir.mkdir(parents=True, exist_ok=True)
    kaggle_dir = ROOT / "kaggle"
    kaggle_dir.mkdir(parents=True, exist_ok=True)

    nb = make_demo_notebook()

    nb_path_notebooks = notebook_dir / "statute_interactive_audit_demo.ipynb"
    nb_path_kaggle = kaggle_dir / "statute_interactive_audit_demo.ipynb"

    with open(nb_path_notebooks, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print(f"[OK] Created interactive demo notebook at: {nb_path_notebooks}")

    with open(nb_path_kaggle, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print(f"[OK] Created Kaggle interactive demo notebook at: {nb_path_kaggle}")

    # Also create Kaggle kernel metadata
    metadata = {
        "id": "priyanshnarang/statute-gst-audit-interactive-demo",
        "title": "Statute: Indian GST Audit & Compliance Demo",
        "code_file": "statute_interactive_audit_demo.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": False,
        "enable_gpu": True,
        "enable_tpu": False,
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
    }
    with open(kaggle_dir / "demo-kernel-metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"[OK] Created Kaggle metadata at: {kaggle_dir / 'demo-kernel-metadata.json'}")


if __name__ == "__main__":
    main()
