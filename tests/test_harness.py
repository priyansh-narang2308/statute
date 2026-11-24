"""Evaluation harness: metrics, sanitizer, JSON parsing, rules parser per template."""
import json
import random
import tempfile
from collections import defaultdict
from pathlib import Path

import pytest

from evaluation.llm import ALLOWED_MODELS, chat, parse_json
from evaluation.metrics import aggregate, extraction_scores, field_eq, paired_bootstrap
from evaluation.run_headroom import sanitize
from gst_audit.schema import validate_extraction
from conftest import make_ext


def test_field_eq_fuzzy_names_and_money_tolerance():
    assert field_eq("supplier.name", "Godavari Bolt Works", "Godavari 8olt Works")
    assert not field_eq("supplier.name", "Godavari Bolt Works", "Tapti Traders")
    assert field_eq("lines.0.taxable_value", 100.0, 100.005)
    assert not field_eq("lines.0.taxable_value", 100.0, 100.5)
    assert field_eq("invoice.number", None, None) and not field_eq("invoice.number", "A", None)


def test_extraction_scores_perfect_and_empty():
    g = make_ext()
    s = extraction_scores(g, g)
    assert s["correct"] == s["fields"] and s["req_fn"] == 0
    assert extraction_scores(g, None)["correct"] == 0


def _row(gv, pv, codes_g=(), codes_p=()):
    lab = lambda v, c: {"verdict": v, "codes": sorted(c), "needs_review": [], "out_of_scope": []}
    return {"id": "x", "gold_lab": lab(gv, codes_g), "pred_lab": lab(pv, codes_p), "heavy": False, "score_extraction": False}


def test_aggregate_fp_fn_and_exact():
    rows = [_row("PASS_CHECKED_SUBSET", "ISSUES_FOUND", (), ("TAX_AMOUNT_ERROR",)),
            _row("ISSUES_FOUND", "PASS_CHECKED_SUBSET", ("TAX_AMOUNT_ERROR",), ()),
            _row("ISSUES_FOUND", "ISSUES_FOUND", ("TAX_AMOUNT_ERROR",), ("TAX_AMOUNT_ERROR",)),
            _row("NEEDS_REVIEW", "NEEDS_REVIEW")]
    m = aggregate(rows)
    assert m["M5_false_positive_rate"] == 1.0 and m["M6_false_negative_rate"] == 0.5
    assert m["M4_invoice_exact"] == 0.5 and m["M8_abstention_recall"] == 1.0


def test_paired_bootstrap_identical_is_zero():
    r = paired_bootstrap([True, False] * 20, [True, False] * 20)
    assert r["mean_diff"] == 0 and r["ci95"] == [0, 0]


def test_paired_bootstrap_detects_improvement():
    r = paired_bootstrap([False] * 50, [True] * 25 + [False] * 25)
    assert r["mean_diff"] == 0.5 and r["ci95"][0] > 0.3


def test_parse_json_variants():
    assert parse_json('{"a": 1}') == ({"a": 1}, True)
    assert parse_json('Here: {"a": 1} thanks') == ({"a": 1}, True)
    assert parse_json("no json") == (None, False) and parse_json(None) == (None, False)


def test_sanitize_coerces_types_and_drops_bad_enums():
    g = make_ext()
    o = json.loads(json.dumps(g))
    o["invoice"]["reverse_charge"] = "false"
    o["invoice"]["issue_date"] = "05-Jan-2026"
    o["lines"][0]["cgst_rate"] = "9"
    o["lines"][0]["taxable_value"] = "5,000.00"
    o["scope_flags"] = ["", "EX_INVOICE_IRN"]
    o["missing_facts"] = ["hsn"]
    o["doc_type"] = "TAX_INVOICE | BILL_OF_SUPPLY"
    s = sanitize(o)
    assert validate_extraction(s) == []
    assert s["invoice"]["reverse_charge"] is False and s["invoice"]["issue_date"] == "2026-01-05"
    assert s["lines"][0]["cgst_rate"] == 9.0 and s["lines"][0]["taxable_value"] == 5000.0
    assert s["scope_flags"] == [] and s["missing_facts"] == [] and s["doc_type"] == "TAX_INVOICE"


def test_sanitize_survives_garbage():
    assert validate_extraction(sanitize({"lines": "x", "invoice": 3})) == []


def test_llm_refuses_uncached_models():
    assert "qwen3.5:4b" not in ALLOWED_MODELS
    with pytest.raises(ValueError):
        chat("qwen3.5:4b", "s", "u")


def test_prompts_have_no_dev_or_hidden_example():
    from evaluation import prompts
    assert "inv_pr" in prompts._EX_ID
    assert "inv_de" not in prompts.A3V2_SYSTEM and "inv_hi" not in prompts.A3V2_SYSTEM


# ---- rules parser per known template (light noise only)
_GROUPS = None


def _groups():
    global _GROUPS
    if _GROUPS is None:
        from gen.generator import build
        from evaluation.rules_parser import extract
        d = Path(tempfile.mkdtemp())
        build("dev", 400, 31337, d)
        g = defaultdict(list)
        for mp in sorted((d / "meta").glob("*.json")):
            m = json.loads(mp.read_text())
            if m["noise_ops"]:
                continue
            gold = json.loads((d / "clean" / mp.name).read_text())
            pred = extract((d / "texts" / f"{mp.stem}.txt").read_text())
            g[m["template_id"][0] + m["template_id"][2]].append(extraction_scores(gold, pred))
        _GROUPS = g
    return _GROUPS


@pytest.mark.parametrize("labset", list("ETHS"))
@pytest.mark.parametrize("linefmt", list("ABCD"))
def test_rules_parser_field_accuracy_per_template(labset, linefmt):
    s = _groups().get(labset + linefmt, [])
    if not s:
        pytest.skip("no noise-free sample for this template in the fixed build")
    acc = sum(x["correct"] for x in s) / sum(x["fields"] for x in s)
    assert acc >= 0.95, (labset, linefmt, round(acc, 3), len(s))
