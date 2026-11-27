"""Run hosted model baselines via Adaption SDK on a specified split (default: data/dev).
Saves raw responses, repaired extractions, audit results, and computed metrics.
Supports concurrent requests via ThreadPoolExecutor.

Usage:
    python scripts/run_hosted_baselines.py --model gemma-4-26b-a4b-it --split data/dev --out results/hosted/gemma-4-26b-a4b-it --workers 5
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import threading
import time
from pathlib import Path

from dotenv import load_dotenv

# Ensure repo root and src/ are in path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

load_dotenv(ROOT / ".env")

import adaption
from evaluation.llm import parse_json
from evaluation.metrics import aggregate, gold_label, label_of
from evaluation.prompts import SFT_SYSTEM, prompt_hash_sft
from evaluation.run_headroom import sanitize
from gst_audit import ENGINE_VERSION
from gst_audit.engine import Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction


def process_item(item_id: str, split_dir: Path, raw_dir: Path, model_name: str, client: adaption.Adaption, engine: Engine) -> dict:
    raw_path = raw_dir / f"{item_id}.json"
    txt_path = split_dir / "texts" / f"{item_id}.txt"
    meta_path = split_dir / "meta" / f"{item_id}.json"
    ext_gold_path = split_dir / "extractions" / f"{item_id}.json"

    text = txt_path.read_text(encoding="utf-8")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else None
    ext_gold = json.loads(ext_gold_path.read_text(encoding="utf-8")) if ext_gold_path.exists() else None

    cost = 0.0
    if raw_path.exists():
        saved = json.loads(raw_path.read_text(encoding="utf-8"))
        raw_text = saved.get("output_text", "")
        cost = saved.get("cost", 0.0)
    else:
        for attempt in range(3):
            try:
                resp = client.responses.create(
                    model=model_name,
                    input=f"INVOICE TEXT:\n{text}",
                    instructions=SFT_SYSTEM,
                    temperature=0,
                )
                raw_text = resp.output_text
                cost = getattr(resp.usage, "cost", 0.0) or 0.0
                raw_path.write_text(json.dumps({
                    "id": item_id,
                    "model": model_name,
                    "output_text": raw_text,
                    "cost": cost,
                    "timestamp": time.time(),
                }, indent=2), encoding="utf-8")
                break
            except Exception as e:
                if attempt == 2:
                    print(f"Error on {item_id}: {e}")
                    raw_text = ""
                time.sleep(1.0 * (attempt + 1))

    parsed, is_valid_json = parse_json(raw_text)
    repaired = sanitize(parsed or {})
    schema_errs = validate_extraction(repaired)
    schema_ok = len(schema_errs) == 0

    try:
        ext_obj = Extraction.model_validate(repaired)
        audit_obj = engine.audit(ext_obj)
        pred_lab = label_of(audit_obj.model_dump())
        audit_dump = audit_obj.model_dump()
    except Exception as e:
        pred_lab = None
        audit_dump = {"error": str(e)}

    row = None
    if meta:
        row = {
            "id": item_id,
            "gold_ext": ext_gold,
            "pred_ext": repaired if schema_ok else None,
            "gold_lab": gold_label(meta),
            "pred_lab": pred_lab,
            "valid_json": is_valid_json,
            "schema_valid": schema_ok,
            "heavy": len(meta.get("noise_ops", [])) >= 3,
        }

    return {
        "id": item_id,
        "pred": repaired,
        "audit": audit_dump,
        "row": row,
        "cost": cost,
    }


def main():
    p = argparse.ArgumentParser(description="Run Adaption hosted model baseline")
    p.add_argument("--model", required=True, help="Adaption model name")
    p.add_argument("--split", default="data/dev", help="Path to split directory")
    p.add_argument("--ids", default=None, help="Optional text file of IDs to evaluate")
    p.add_argument("--out", required=True, help="Output directory")
    p.add_argument("--limit", type=int, default=None, help="Optional limit for smoke testing")
    p.add_argument("--workers", type=int, default=5, help="Concurrent worker threads")
    args = p.parse_args()

    split_dir = Path(args.split)
    if "hidden" in str(split_dir).lower():
        raise SystemExit("REFUSED: Hard rule violation — never evaluate hosted models on hidden test data!")

    out_dir = Path(args.out)
    raw_dir = out_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    if args.ids:
        ids = [line.strip() for line in Path(args.ids).read_text().splitlines() if line.strip()]
    else:
        ids = sorted([f.stem for f in (split_dir / "texts").glob("*.txt")])

    if args.limit:
        ids = ids[:args.limit]

    print(f"=== Running Hosted Baseline: {args.model} on {split_dir} ({len(ids)} items, {args.workers} workers) ===")
    print(f"Output directory: {out_dir}")

    client = adaption.Adaption()
    engine = Engine()

    preds = {}
    audits = {}
    rows = []
    total_cost = 0.0
    start_time = time.time()
    completed = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        future_map = {
            pool.submit(process_item, item_id, split_dir, raw_dir, args.model, client, engine): item_id
            for item_id in ids
        }
        for future in concurrent.futures.as_completed(future_map):
            res = future.result()
            item_id = res["id"]
            preds[item_id] = res["pred"]
            audits[item_id] = res["audit"]
            if res["row"]:
                rows.append(res["row"])
            total_cost += res["cost"]
            completed += 1

            if completed % 25 == 0 or completed == len(ids):
                elapsed = time.time() - start_time
                print(f"  Processed {completed:3d}/{len(ids)} | Elapsed: {elapsed:5.1f}s | Spend: ~{total_cost:.5f} credits")

    # Sort rows by ID to keep deterministic ordering
    rows.sort(key=lambda r: r["id"])

    # Compute metrics
    metrics = aggregate(rows)
    metrics["total_cost_credits"] = round(total_cost, 6)
    metrics["model"] = args.model
    metrics["split"] = str(split_dir)
    metrics["n"] = len(ids)

    # Save outputs
    (out_dir / "predictions.json").write_text(json.dumps(preds, indent=2), encoding="utf-8")
    (out_dir / "audit.json").write_text(json.dumps(audits, indent=2), encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    manifest = {
        "model": args.model,
        "split": str(split_dir),
        "n_ids": len(ids),
        "prompt_hash_sft": prompt_hash_sft(),
        "engine_version": ENGINE_VERSION,
        "total_cost_credits": total_cost,
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n=== Summary Results ===")
    print(f"Model:                {args.model}")
    print(f"Total Evaluated:      {len(ids)}")
    print(f"M1 Field Accuracy:    {metrics.get('M1_field_accuracy')}")
    print(f"M2 Required F1:       {metrics.get('M2_required_field_f1')}")
    print(f"M3 Finding Macro F1:  {metrics.get('M3_code_macro_f1')}")
    print(f"M4 Invoice Exact:     {metrics.get('M4_invoice_exact')}")
    print(f"M5 False Pos Rate:    {metrics.get('M5_false_positive_rate')}")
    print(f"M6 False Neg Rate:    {metrics.get('M6_false_negative_rate')}")
    print(f"M7 Schema Validity:   {metrics.get('M7_schema_validity')}")
    print(f"Total Spend:          {total_cost:.6f} credits")


if __name__ == "__main__":
    main()
