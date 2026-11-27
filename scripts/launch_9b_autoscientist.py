"""Launch AutoScientist training run on Qwen/Qwen3.5-9B using the 13,920-row augmented dataset."""
from __future__ import annotations

import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption

def main():
    client = adaption.Adaption()
    dataset_id = "087d7f9a-9eb5-4b74-817d-5971ae4741df"
    target_model = "Qwen/Qwen3.5-9B"

    print(f"[1/3] Verifying dataset {dataset_id}...")
    dataset = client.datasets.get(dataset_id)
    print(f"  Dataset Name: {getattr(dataset, 'name', 'N/A')}")
    print(f"  Total Rows:   {getattr(dataset, 'num_rows', getattr(dataset, 'effective_rows', 'N/A'))}")
    print(f"  Status:       {getattr(dataset, 'status', 'N/A')}")

    print(f"\n[2/3] Requesting Recommended Hyperparameters for {target_model}...")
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
    print("SUCCESS: AutoScientist Qwen 9B Training Launched!")
    print(f"Run ID:         {run_obj.id}")
    print(f"Model:          {run_obj.model}")
    print(f"Status:         {run_obj.status}")
    print(f"Dataset ID:     {run_obj.dataset_id}")
    print("=" * 60)
    return run_obj

if __name__ == "__main__":
    main()
