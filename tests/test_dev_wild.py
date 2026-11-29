"""Tests for Frontier 1: Real-World In-The-Wild Benchmark (data/dev_wild)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction
from evaluation.run_dev_wild import eval_arm, load_dataset

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "dev_wild"
ENGINE = Engine(config=Config(fictional_mode=False))


def test_dev_wild_integrity_and_count():
    items = load_dataset()
    assert len(items) == 35, f"Expected 35 in-the-wild benchmark items, found {len(items)}"

    sectors = {item["meta"]["sector"] for item in items}
    assert len(sectors) == 7, f"Expected 7 distinct industry sectors, found {len(sectors)}"

    # Check all files are present
    for item in items:
        iid = item["id"]
        assert (DATA_DIR / "texts" / f"{iid}.txt").is_file()
        assert (DATA_DIR / "clean" / f"{iid}.json").is_file()
        assert (DATA_DIR / "meta" / f"{iid}.json").is_file()
        assert (DATA_DIR / "verify" / f"{iid}.json").is_file()


def test_dev_wild_schema_validity():
    items = load_dataset()
    for item in items:
        errors = validate_extraction(item["clean"])
        assert errors == [], f"Schema errors in {item['id']}: {errors}"


def test_dev_wild_deterministic_verifier_agreement():
    items = load_dataset()
    for item in items:
        actual_audit = json.loads(ENGINE.audit(Extraction.model_validate(item["clean"])).model_dump_json())
        assert actual_audit["verdict"] == item["meta"]["intended_verdict"], (
            f"Verdict mismatch for {item['id']}: intended {item['meta']['intended_verdict']} != actual {actual_audit['verdict']}"
        )
        assert actual_audit["verdict"] == item["verify"]["verdict"]


def test_dev_wild_rules_arm_execution():
    items = load_dataset()
    res = eval_arm("A0", items[:5])
    m = res["metrics"]
    assert "M1_field_accuracy" in m
    assert "M2_required_field_f1" in m
    assert "M4_invoice_exact" in m
    assert "verdict_accuracy" in m
    assert res["metrics"]["sample_size"] == 5
