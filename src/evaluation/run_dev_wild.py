#!/usr/bin/env python3
"""Frontier 1 Benchmark Runner: Evaluates A0 (Rules) vs A4 (Fine-Tuned) on data/dev_wild.

Tests real-world generalization across 35 commercial Indian B2B invoice layouts
spanning 7 industry sectors and 5 distinct ERP layout formats.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from gst_audit import ENGINE_VERSION
from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

from evaluation import prompts
from evaluation.llm import chat, parse_json
from evaluation.metrics import aggregate, gold_label, label_of
from evaluation.rules_parser import extract as rules_extract
from evaluation.run_headroom import sanitize

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "dev_wild"
RESULTS_DIR = ROOT / "results" / "stage1"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

ENGINE = Engine(config=Config(fictional_mode=False))

ABSTAIN_INVALID = {
    "schema_version": "audit_output.v2",
    "engine_version": ENGINE_VERSION,
    "verdict": "NEEDS_REVIEW",
    "tax_type": "UNDETERMINED",
    "findings": [],
    "needs_review_reasons": ["EXTRACTION_INVALID"],
    "out_of_scope_reasons": [],
    "assumptions": [],
    "unassessed_particulars": [],
}


def load_dataset() -> list[dict]:
    items = []
    text_dir = DATA_DIR / "texts"
    for txt_path in sorted(text_dir.glob("*.txt")):
        iid = txt_path.stem
        raw_text = txt_path.read_text()
        clean = json.loads((DATA_DIR / "clean" / f"{iid}.json").read_text())
        meta = json.loads((DATA_DIR / "meta" / f"{iid}.json").read_text())
        verify = json.loads((DATA_DIR / "verify" / f"{iid}.json").read_text())
        items.append({
            "id": iid,
            "text": raw_text,
            "clean": clean,
            "meta": meta,
            "verify": verify,
        })
    return items


def eval_arm(arm: str, items: list[dict], model_tag: str = "gst-audit-a4:latest", max_items: int | None = None) -> dict:
    if max_items:
        items = items[:max_items]

    rows = []
    t0 = time.perf_counter()

    for item in items:
        iid = item["id"]
        text = item["text"]
        gold_ext = item["clean"]
        meta = item["meta"]
        t_item = time.perf_counter()

        if arm == "A0":
            obj, raw_chars = rules_extract(text), len(text)
        elif arm == "A4":
            prompt = prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text
            resp = chat(model=model_tag, system="", user=prompt, seed=0)
            content = resp.get("content", "")
            obj, _ = parse_json(content)
            raw_chars = len(content)
        else:
            raise ValueError(f"Unknown arm: {arm}")

        item_wall = time.perf_counter() - t_item

        valid = obj is not None
        ext = None
        if valid:
            ext = obj if not validate_extraction(obj) else sanitize(obj)
            if validate_extraction(ext):
                ext = None

        if ext is None:
            pred_lab = label_of(ABSTAIN_INVALID)
        else:
            audit_obj = json.loads(ENGINE.audit(Extraction.model_validate(ext)).model_dump_json())
            pred_lab = label_of(audit_obj)

        rows.append({
            "id": iid,
            "sector": meta.get("sector"),
            "erp": meta.get("erp"),
            "gold_ext": gold_ext,
            "gold_lab": gold_label(meta),
            "valid_json": valid,
            "schema_valid": ext is not None,
            "pred_ext": ext,
            "pred_lab": pred_lab,
            "heavy": False,
            "wall_s": item_wall,
        })

    total_wall = time.perf_counter() - t0
    metrics = aggregate(rows)
    metrics["arm"] = arm
    metrics["sample_size"] = len(rows)
    metrics["total_wall_s"] = round(total_wall, 2)
    metrics["avg_wall_s"] = round(total_wall / len(rows), 3) if rows else 0.0

    return {"metrics": metrics, "rows": rows}


def run_benchmark(max_items: int | None = None) -> dict:
    items = load_dataset()
    print(f"Loaded {len(items)} in-the-wild benchmark invoices from {DATA_DIR}")

    print("\n--- Evaluating Arm A0: Deterministic Rules (Regex) ---")
    res_a0 = eval_arm("A0", items, max_items=max_items)
    m0 = res_a0["metrics"]
    print(f"  M1 Field Accuracy:     {m0['M1_field_accuracy'] * 100:.2f}%")
    print(f"  M2 Required Field F1:  {m0['M2_required_field_f1'] * 100:.2f}%")
    print(f"  M4 Invoice Exact Match:{m0['M4_invoice_exact'] * 100:.2f}%")
    print(f"  Verdict Accuracy:      {m0['verdict_accuracy'] * 100:.2f}%")
    print(f"  Schema Validity:       {m0['M7_schema_validity'] * 100:.2f}%")

    print("\n--- Evaluating Arm A4: Fine-Tuned Model (gst-audit-a4:latest) ---")
    res_a4 = eval_arm("A4", items, model_tag="gst-audit-a4:latest", max_items=max_items)
    m4 = res_a4["metrics"]
    print(f"  M1 Field Accuracy:     {m4['M1_field_accuracy'] * 100:.2f}%")
    print(f"  M2 Required Field F1:  {m4['M2_required_field_f1'] * 100:.2f}%")
    print(f"  M4 Invoice Exact Match:{m4['M4_invoice_exact'] * 100:.2f}%")
    print(f"  Verdict Accuracy:      {m4['verdict_accuracy'] * 100:.2f}%")
    print(f"  Schema Validity:       {m4['M7_schema_validity'] * 100:.2f}%")

    delta_m1 = round((m4['M1_field_accuracy'] - m0['M1_field_accuracy']) * 100, 2)
    delta_m4 = round((m4['M4_invoice_exact'] - m0['M4_invoice_exact']) * 100, 2)
    delta_verd = round((m4['verdict_accuracy'] - m0['verdict_accuracy']) * 100, 2)

    summary = {
        "benchmark": "dev_wild",
        "sample_size": len(items) if not max_items else max_items,
        "A0_rules": {
            "M1_field_accuracy": m0["M1_field_accuracy"],
            "M2_required_field_f1": m0["M2_required_field_f1"],
            "M4_invoice_exact": m0["M4_invoice_exact"],
            "verdict_accuracy": m0["verdict_accuracy"],
            "M5_false_positive_rate": m0["M5_false_positive_rate"],
            "M6_false_negative_rate": m0["M6_false_negative_rate"],
            "M7_schema_validity": m0["M7_schema_validity"],
            "avg_wall_s": m0["avg_wall_s"],
        },
        "A4_fine_tuned": {
            "M1_field_accuracy": m4["M1_field_accuracy"],
            "M2_required_field_f1": m4["M2_required_field_f1"],
            "M4_invoice_exact": m4["M4_invoice_exact"],
            "verdict_accuracy": m4["verdict_accuracy"],
            "M5_false_positive_rate": m4["M5_false_positive_rate"],
            "M6_false_negative_rate": m4["M6_false_negative_rate"],
            "M7_schema_validity": m4["M7_schema_validity"],
            "avg_wall_s": m4["avg_wall_s"],
        },
        "deltas_pp": {
            "M1_field_accuracy_pp": delta_m1,
            "M4_invoice_exact_pp": delta_m4,
            "verdict_accuracy_pp": delta_verd,
        },
    }

    out_file = RESULTS_DIR / "dev_wild_benchmark.json"
    out_file.write_text(json.dumps(summary, indent=2))
    print(f"\nSaved benchmark results to {out_file}")

    print("\n" + "=" * 65)
    print("      FRONTIER 1: REAL-WORLD IN-THE-WILD BENCHMARK SUMMARY")
    print("=" * 65)
    print(f"Metric                       A0 (Regex)    A4 (Fine-Tuned)     Delta")
    print("-" * 65)
    print(f"M1 Field Accuracy:           {m0['M1_field_accuracy']*100:>6.2f}%       {m4['M1_field_accuracy']*100:>6.2f}%         {delta_m1:+6.2f} pp")
    print(f"M2 Required Field F1:        {m0['M2_required_field_f1']*100:>6.2f}%       {m4['M2_required_field_f1']*100:>6.2f}%         {(m4['M2_required_field_f1']-m0['M2_required_field_f1'])*100:+6.2f} pp")
    print(f"M4 Invoice Exact Match:      {m0['M4_invoice_exact']*100:>6.2f}%       {m4['M4_invoice_exact']*100:>6.2f}%         {delta_m4:+6.2f} pp")
    print(f"Verdict Accuracy:            {m0['verdict_accuracy']*100:>6.2f}%       {m4['verdict_accuracy']*100:>6.2f}%         {delta_verd:+6.2f} pp")
    print(f"Schema Validity:             {m0['M7_schema_validity']*100:>6.2f}%       {m4['M7_schema_validity']*100:>6.2f}%         {(m4['M7_schema_validity']-m0['M7_schema_validity'])*100:+6.2f} pp")
    print(f"Average Latency / Invoice:   {m0['avg_wall_s']*1000:>6.1f} ms      {m4['avg_wall_s']:>6.2f} s")
    print("=" * 65)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="Limit number of items to evaluate")
    args = parser.parse_args()
    run_benchmark(max_items=args.limit)
