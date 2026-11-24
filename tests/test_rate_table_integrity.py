"""Integrity of rules/rate_table.csv and rules/sources (traceability)."""
import csv
import hashlib
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader(open(ROOT / "rules" / "rate_table.csv")))
LIVE = [r for r in ROWS if r["status"] == "LIVE"]


def test_status_values_known():
    assert {r["status"] for r in ROWS} <= {"LIVE", "UNVERIFIED", "UNVERIFIED_GUARDED"}


@pytest.mark.parametrize("r", LIVE, ids=[r["row_id"] for r in LIVE])
def test_live_row_complete_and_consistent(r):
    for k in ("cgst_rate", "sgst_rate", "igst_rate", "valid_from", "cgst_source", "sgst_source", "igst_source", "verified_on", "evidence"):
        assert r[k].strip(), k
    assert float(r["cgst_rate"]) == float(r["sgst_rate"])
    assert float(r["cgst_rate"]) + float(r["sgst_rate"]) == float(r["igst_rate"])
    if r["valid_to"]:
        assert date.fromisoformat(r["valid_from"]) <= date.fromisoformat(r["valid_to"])


def test_no_overlapping_windows_per_hsn_and_guard():
    by = {}
    for r in LIVE:
        by.setdefault((r["hsn_prefix"], r["guard"]), []).append(r)
    for k, rs in by.items():
        rs.sort(key=lambda r: r["valid_from"])
        for a, b in zip(rs, rs[1:]):
            assert a["valid_to"] and a["valid_to"] < b["valid_from"], k


def test_guarded_rows_partition_after_change():
    g = {r["guard"] for r in LIVE if r["hsn_prefix"] == "4012" and r["valid_from"] >= "2026-11-01"}
    assert g == {"RETREADED_TRACTOR_TYRE", "NOT_RETREADED_TRACTOR_TYRE"}


def test_source_files_match_sha256sums():
    src = ROOT / "rules" / "sources"
    for ln in (src / "SHA256SUMS").read_text().split("\n"):
        if ln.strip():
            digest, name = ln.split()
            assert hashlib.sha256((src / name).read_bytes()).hexdigest() == digest, name


def test_evidence_line_refs_point_at_existing_lines():
    src = ROOT / "rules" / "sources"
    for r in LIVE:
        for ref in r["evidence"].split(";"):
            ref = ref.strip()
            if ".txt:" in ref:
                name, ln = ref.split(":")
                lines = (src / name).read_text().splitlines()
                assert int(ln) <= len(lines), ref


def test_schema_files_in_sync_with_models():
    import json
    from gst_audit.schema import audit_schema, extraction_schema
    d = ROOT / "docs" / "schemas"
    assert json.loads((d / "extraction.v2.schema.json").read_text()) == extraction_schema()
    assert json.loads((d / "audit_output.v2.schema.json").read_text()) == audit_schema()
