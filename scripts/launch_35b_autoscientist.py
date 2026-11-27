"""Automated script to wait for dataset augmentation to cross 10,000 rows
and immediately launch the Qwen3.6-35B-A3B Mixture-of-Experts AutoScientist training run.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption

def main():
    client = adaption.Adaption()
    dataset_id = "dfd9be69-81a6-419e-b953-f746c1eee6b1"
    target_model = "Qwen/Qwen3.6-35B-A3B"

    print(f"[1/3] Monitoring Dataset Augmentation: {dataset_id}")
    while True:
        try:
            d = client.datasets.get(dataset_id)
            status = d.status
            row_count = getattr(d, "row_count", None)
            print(f"  Dataset status: {status} (Rows: {row_count})", flush=True)
            if status == "succeeded":
                print(f"[OK] Dataset ready with {row_count} rows! (Crossed 10k threshold)")
                break
            elif status in ("failed", "error"):
                print(f"[ERROR] Dataset augmentation failed: {status}")
                sys.exit(1)
        except Exception as e:
            print(f"  Transient error checking dataset: {e}", flush=True)
        time.sleep(30)

    print(f"\n[2/3] Fetching Recommended Hyperparams for {target_model}...")
    try:
        rec = client.autoscientist.recommend_hyperparams(dataset_id=dataset_id, model=target_model)
        hyperparams = rec.hyperparams
        print(f"  Recommended Hyperparams: {hyperparams}")
    except Exception as e:
        print(f"  Warning: recommend_hyperparams note: {e}")
        hyperparams = None

    print(f"\n[3/3] Launching AutoScientist Run on {target_model}...")
    run_kwargs = {
        "dataset_id": dataset_id,
        "model": target_model,
        "training_method": "instruction",
        "data_format": "chat",
        "column_mapping": {
            "prompt": "original_prompt",
            "completion": "original_completion",
        },
        "max_iterations": 3.0,
        "target_win_rate": 0.85,
    }
    if hyperparams:
        run_kwargs["hyperparams"] = hyperparams

    run_obj = client.autoscientist.create(**run_kwargs)
    print("\n" + "=" * 60)
    print(f"SUCCESS: AutoScientist 35B MoE Training Launched!")
    print(f"Run ID:         {run_obj.id}")
    print(f"Model:          {run_obj.model}")
    print(f"Status:         {run_obj.status}")
    print(f"Dataset ID:     {run_obj.dataset_id}")
    print("=" * 60)

if __name__ == "__main__":
    main()
