"""Publish fine-tuned AutoScientist LoRA adapters to Hugging Face Model Hub.
Supports:
  - meta-llama/Llama-3.3-70B-Instruct-Reference -> priyansh2308/gst-audit-llama-3.3-70b-lora
  - google/gemma-4-31B-it -> priyansh2308/gst-audit-gemma-4-31b-lora
  - Qwen/Qwen3.6-35B-A3B -> priyansh2308/gst-audit-qwen3.6-35b-moe-lora (already live)
  - Qwen/Qwen3.5-9B -> priyansh2308/gst-audit-qwen3.5-9b-lora
  - Qwen/Qwen3.5-4B -> priyansh2308/gst-audit-qwen3.5-4b-lora
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import huggingface_hub

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

FLEET_CONFIGS = {
    "1d138bc8-9364-4e4b-8529-1b2d3488d95b": {
        "model_name": "meta-llama/Llama-3.3-70B-Instruct-Reference",
        "repo_id": "priyansh2308/gst-audit-llama-3.3-70b-lora",
        "archive_name": "adaption_llama3_3_70b_1d138bc8.tgz",
        "rank": 32,
        "alpha": 64,
        "win_rate": "42.28%",
        "rows": 53794,
        "pipeline_tag": "text-generation",
        "base_model": "meta-llama/Llama-3.3-70B-Instruct",
    },
    "e3f9c575-1b00-4a89-83fb-665066b586ad": {
        "model_name": "google/gemma-4-31B-it",
        "repo_id": "priyansh2308/gst-audit-gemma-4-31b-lora",
        "archive_name": "adaption_gemma4_31b_e3f9c575.tgz",
        "rank": 32,
        "alpha": 64,
        "win_rate": "36.55%",
        "rows": 55348,
        "pipeline_tag": "text-generation",
        "base_model": "google/gemma-4-31B-it",
    },
    "2356ca73-1d64-4bfd-a5aa-d554071ce6d2": {
        "model_name": "Qwen/Qwen3.5-9B",
        "repo_id": "priyansh2308/gst-audit-qwen3.5-9b-lora",
        "archive_name": "adaption_qwen3_5_9b_2356ca73.tgz",
        "rank": 64,
        "alpha": 128,
        "win_rate": "55.52%",
        "rows": 8933,
        "pipeline_tag": "text-generation",
        "base_model": "Qwen/Qwen3.5-9B",
    },
    "5f7ec2d2-8129-4a29-b02e-57b99191120f": {
        "model_name": "Qwen/Qwen3.5-4B",
        "repo_id": "priyansh2308/gst-audit-qwen3.5-4b-lora",
        "archive_name": "adaption_qwen3_5_4b_5f7ec2d2.tgz",
        "rank": 48,
        "alpha": 96,
        "win_rate": "86.87%",
        "rows": 3939,
        "pipeline_tag": "text-generation",
        "base_model": "Qwen/Qwen3.5-4B",
    },
}

def publish_model(run_id: str, cfg: dict):
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise ValueError("HF_TOKEN is missing in environment.")

    repo_id = cfg["repo_id"]
    archive_path = ROOT / "models" / "adapters" / cfg["archive_name"]
    staging_dir = ROOT / "models" / f"hf_staging_{run_id[:8]}"

    if not archive_path.exists():
        print(f"Skipping {repo_id}: archive {archive_path.name} does not exist yet.")
        return

    print(f"\n==================================================")
    print(f"Publishing {cfg['model_name']} to {repo_id}")
    print(f"==================================================")

    api = huggingface_hub.HfApi(token=token)

    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    staging_dir.mkdir(parents=True, exist_ok=True)

    print(f"Unpacking {archive_path.name} into {staging_dir.name}...")
    subprocess.run(["tar", "-xf", str(archive_path), "-C", str(staging_dir)], check=True)

    target_dir = staging_dir
    unpacked_files = list(staging_dir.iterdir())
    if len(unpacked_files) == 1 and unpacked_files[0].is_dir():
        target_dir = unpacked_files[0]

    readme_path = target_dir / "README.md"
    readme_content = f"""---
language:
- en
- hi
- kn
- te
- gu
- mr
- ta
license: apache-2.0
tags:
- gst
- tax-audit
- legal-ai
- statutory-compliance
- invoice-extraction
- peft
- lora
base_model: {cfg['base_model']}
pipeline_tag: {cfg['pipeline_tag']}
---

# GST-Audit {cfg['model_name']} (LoRA Adapter)

## Overview
This repository contains the fine-tuned PEFT LoRA adapter for **`{cfg['model_name']}`**, trained for statutory Indian Goods and Services Tax (GST) invoice extraction, reverse charge identification, and compliance verification.

- **Base Model:** `{cfg['base_model']}`
- **Training Framework:** Adaption AutoScientist (Bayesian Hyperparameter Sweep across 8x H100 GPU cluster)
- **Training Rows:** {cfg['rows']:,} statutory Indian B2B invoice pairs (augmented and localized across 6 Indian vernacular languages).
- **AutoScientist Run ID:** `{run_id}`
- **Win Rate vs Base:** {cfg['win_rate']}

## Hyperparameters
- **Training Type:** LoRA
- **LoRA Rank ($r$):** {cfg['rank']}
- **LoRA Alpha ($\alpha$):** {cfg['alpha']}
- **Target Modules:** all-linear projection matrices

## Verification & Intended Use
Used as the neural extraction layer in the Sovereign GST Audit System. Extracts strict JSON schema conforming to statutory specifications (CGST Act Sections 7, 8, 9, 10, 16, 31, and Rule 46).

## Authors & Competition
Developed for the **Adaption Adaptive Intelligence Challenge** (Adaption x HackCulture).
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    print(f"Creating Hugging Face repo: {repo_id}...")
    api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True)

    print(f"Uploading files to {repo_id}...")
    api.upload_folder(
        folder_path=str(target_dir),
        repo_id=repo_id,
        repo_type="model",
        commit_message=f"feat(model): publish domain-adapted {cfg['model_name']} LoRA adapter"
    )

    print(f"SUCCESS: Published to https://huggingface.co/{repo_id}")

    # Clean up staging to preserve local disk space
    shutil.rmtree(staging_dir)
    print("Cleaned up staging folder.")

if __name__ == "__main__":
    import sys
    run_id_arg = sys.argv[1] if len(sys.argv) > 1 else None
    if run_id_arg and run_id_arg in FLEET_CONFIGS:
        publish_model(run_id_arg, FLEET_CONFIGS[run_id_arg])
    else:
        for rid, cfg in FLEET_CONFIGS.items():
            publish_model(rid, cfg)
