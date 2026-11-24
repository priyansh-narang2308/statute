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
                lines = (src / name).read_text().split("\n")  # grep -n numbering; splitlines() also splits on \f
                assert int(ln) <= len(lines), ref


def test_schema_files_in_sync_with_models():
    import json
    from gst_audit.schema import audit_schema, extraction_schema
    d = ROOT / "docs" / "schemas"
    assert json.loads((d / "extraction.v2.schema.json").read_text()) == extraction_schema()
    assert json.loads((d / "audit_output.v2.schema.json").read_text()) == audit_schema()


def _schedule_at(lines, idx):
    import re
    for j in range(idx, -1, -1):
        m = re.search(r"Schedule\s*(VII|VI|V|IV|III|II|I)\s*[–-]", lines[j])
        if m and len(lines[j].strip()) < 40:
            return m.group(1)
    return None


SOURCE_COL = {"ctr.txt": "cgst", "mgst.txt": "sgst", "itr.txt": "igst"}
SCHED_RATE = {"I": 2.5, "II": 9, "III": 20, "IV": 1.5, "V": 0.125, "VI": 0.75, "VII": 14}
CITES = [(r, ref.strip()) for r in LIVE for ref in r["evidence"].split(";") if ref.strip().split(":")[0] in SOURCE_COL]


def test_no_live_row_relies_on_inferred_text():
    assert all("infer" not in r[k].lower() for r in LIVE for k in ("cgst_source", "sgst_source", "igst_source"))


def test_every_9_2025_row_cites_all_three_notifications():
    for r in LIVE:
        if r["cgst_source"].startswith("9/2025-CT(R)"):
            assert {ref.strip().split(":")[0] for ref in r["evidence"].split(";")} >= set(SOURCE_COL), r["row_id"]


@pytest.mark.parametrize("r,ref", CITES, ids=[f"{r['row_id']}-{ref.split(':')[0]}" for r, ref in CITES])
def test_evidence_line_is_the_cited_schedule_entry(r, ref):
    """The cited line carries the row's S.No. and HSN, under the schedule whose rate matches the column."""
    name, ln = ref.split(":")
    col = SOURCE_COL[name]
    lines = (ROOT / "rules" / "sources" / name).read_text().split("\n")
    sno = r[f"{col}_source"].split("S.No.")[1].split()[0]
    sched = r[f"{col}_source"].split("Sch.")[1].split()[0]
    assert lines[int(ln) - 1].split()[:2] == [f"{sno}.", r["hsn_prefix"]], lines[int(ln) - 1]
    assert _schedule_at(lines, int(ln) - 1) == sched
    expected = SCHED_RATE[sched] * (2 if col == "igst" else 1)
    assert float(r[f"{col}_rate"]) == expected
