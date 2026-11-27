"""Publish domain-adapted Qwen3.6-35B-A3B MoE LoRA adapter to Hugging Face Model Hub.
"""
from __future__ import annotations

import os
import shutil
import tarfile
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import huggingface_hub

def main():
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise ValueError("HF_TOKEN environment variable is missing.")

    repo_id = "priyansh2308/gst-audit-qwen3.6-35b-moe-lora"
    archive_path = ROOT / "models" / "adapters" / "adaption_qwen3_6_35b_a3b_aa60178b.tgz"
    staging_dir = ROOT / "models" / "hf_35b_staging"

    if not archive_path.exists():
        raise FileNotFoundError(f"Adapter archive not found: {archive_path}")

    print(f"[1/4] Authenticating with Hugging Face...")
    api = huggingface_hub.HfApi(token=token)
    user = api.whoami()["name"]
    print(f"  Logged in as: {user}")

    print(f"\n[2/4] Unpacking adapter archive into staging directory: {staging_dir}")
    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    staging_dir.mkdir(parents=True, exist_ok=True)

    import subprocess
    subprocess.run(["tar", "-xf", str(archive_path), "-C", str(staging_dir)], check=True)

    # Locate actual unpacked dir (tar might contain './' or subfolder)
    target_dir = staging_dir
    unpacked_files = list(staging_dir.iterdir())
    if len(unpacked_files) == 1 and unpacked_files[0].is_dir():
        target_dir = unpacked_files[0]

    print("  Files staged:")
    for f in target_dir.iterdir():
        print(f"    - {f.name} ({f.stat().st_size:,} bytes)")

    # Prepare README.md with Hugging Face Model Card metadata
    readme_path = target_dir / "README.md"
    readme_content = f"""---
language:
- en
license: apache-2.0
tags:
- gst
- tax-audit
- legal-ai
- invoice-extraction
- qwen
- qwen3.6
- moe
- peft
- lora
base_model: Qwen/Qwen3.6-35B-A3B
pipeline_tag: text-generation
---

# GST-Audit Qwen3.6-35B-A3B MoE (LoRA Adapter)

## Overview
This repository contains the fine-tuned PEFT LoRA adapter for **`Qwen/Qwen3.6-35B-A3B`** (35B Mixture-of-Experts, 3B active parameters per token), trained for statutory Indian Goods and Services Tax (GST) invoice extraction and compliance auditing.

- **Base Model:** `Qwen/Qwen3.6-35B-A3B`
- **Training Framework:** Adaption AutoScientist (Automated Bayesian Hyperparameter Sweep across 8× H100 GPU cluster)
- **Training Dataset:** 13,920 augmented statutory Indian B2B invoice pairs (covering CGST/SGST/IGST Act, Section 7/8 place of supply, Rule 46 mandatory clauses, and reverse charge mechanisms).
- **Run ID:** `aa60178b-5e46-470b-b1a9-56047419b0d3`
- **Best Win Rate vs Base:** 42.08% win rate certified by automated LLM evaluation.

## Discovered Optimal Hyperparameters
- **Training Type:** LoRA
- **LoRA Rank ($r$):** 8
- **LoRA Alpha ($\alpha$):** 8
- **Target Modules:** `q_proj, v_proj`
- **Learning Rate:** `1e-4` (Cosine schedule, warmup 0.1)
- **Batch Size:** Max

## Intended Use
Used as the neural extraction arm for unformatted and noisy Indian tax invoices, outputting strongly-typed JSON conforming to `extraction.v2` which feeds into a deterministic statutory rules engine.

## Usage with PEFT / Transformers

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

base_model_id = "Qwen/Qwen3.6-35B-A3B"
adapter_id = "{repo_id}"

tokenizer = AutoTokenizer.from_pretrained(base_model_id)
model = AutoModelForCausalLM.from_pretrained(
    base_model_id,
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
model = PeftModel.from_pretrained(model, adapter_id)

prompt = "Extract statutory particulars from: Invoice INV-2024-001..."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(**inputs, max_new_tokens=512)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

## Authors & Competition
Developed for the **Adaption Adaptive Intelligence Challenge** (Adaption × HackCulture).
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    print(f"\n[3/4] Creating Hugging Face repository {repo_id}...")
    api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True)
    print("  Repository verified/created.")

    print(f"\n[4/4] Uploading files to {repo_id}...")
    api.upload_folder(
        folder_path=str(target_dir),
        repo_id=repo_id,
        repo_type="model",
        commit_message="feat(model): publish domain-adapted Qwen3.6-35B-A3B MoE LoRA adapter"
    )
    print("\n" + "=" * 60)
    print(f"SUCCESS: Model published to Hugging Face!")
    print(f"URL: https://huggingface.co/{repo_id}")
    print("=" * 60)

    # Cleanup staging directory
    shutil.rmtree(staging_dir)
    print("Cleaned up staging files. Local disk space intact.")

if __name__ == "__main__":
    main()
