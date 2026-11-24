"""Generator invariants: fictional identities, reserved templates, value-preserving noise, label vocabulary."""
import json
import tempfile
from pathlib import Path

import pytest

from evaluation.prompts import FINDING_CODES, OOS_CODES, REVIEW_CODES
from gst_audit.gstin import checksum_ok, is_fictional

_B = {}


def built(split):
    if split not in _B:
        from gen.generator import build
        d = Path(tempfile.mkdtemp())
        build(split, 200, 4040, d)
        _B[split] = d
    return _B[split]


def items(split):
    d = built(split)
    for mp in sorted((d / "meta").glob("*.json")):
        yield json.loads(mp.read_text()), json.loads((d / "clean" / mp.name).read_text()), (d / "texts" / f"{mp.stem}.txt").read_text()


@pytest.mark.parametrize("split", ["dev", "hidden_test"])
def test_all_gstins_fictional_and_values_survive_noise(split):
    for meta, clean, text in items(split):
        for p in ("supplier", "recipient"):
            g = clean[p]["gstin"]
            if g and "GSTIN_STRUCTURE_INVALID" not in str(meta["intended_findings"]):
                assert is_fictional(g), g
            if g:
                assert g in text, (meta["id"], g)  # noise never edits values


def test_checksum_valid_unless_checksum_defect_injected():
    for meta, clean, _ in items("dev"):
        bad = {f.split("@")[0] for f in meta["intended_findings"]} & {"GSTIN_CHECKSUM_INVALID", "GSTIN_STRUCTURE_INVALID"}
        if not bad:
            for p in ("supplier", "recipient"):
                g = clean[p]["gstin"]
                assert g is None or checksum_ok(g), (meta["id"], g)


def test_reserved_templates_only_in_hidden():
    dev_t = {m["template_id"] for m, _, _ in items("dev")}
    hid_t = {m["template_id"] for m, _, _ in items("hidden_test")}
    assert not any(t[0] == "R" or t[2] == "R" for t in dev_t)
    assert any(t[0] == "R" or t[2] == "R" for t in hid_t)


def test_reserved_firm_names_only_in_hidden():
    from gen.generator import RESERVED_FIRM_B
    for _, clean, _ in items("dev"):
        for p in ("supplier", "recipient"):
            assert not any(clean[p]["name"].endswith(s) for s in RESERVED_FIRM_B)


@pytest.mark.parametrize("split", ["dev", "hidden_test"])
def test_meta_labels_use_engine_vocabulary(split):
    for meta, _, _ in items(split):
        assert {f.split("@")[0] for f in meta["intended_findings"]} <= set(FINDING_CODES) | {"GSTIN_STATE_MISMATCH", "ROUND_OFF_EXCESSIVE"}
        assert set(meta["intended_needs_review"]) <= set(REVIEW_CODES) | {"NON_FICTIONAL_GSTIN_IN_FICTIONAL_MODE"}
        assert set(meta["intended_out_of_scope"]) <= set(OOS_CODES) | {"DOC_TYPE_OTHER"}


def test_clean_sidecars_schema_valid():
    from gst_audit.schema import validate_extraction
    for _, clean, _ in items("dev"):
        assert validate_extraction(clean) == []


def test_generator_never_writes_real_looking_bank_details():
    for _, _, text in items("dev"):
        if "IFSC" in text:
            assert "FAKE0000000" in text
