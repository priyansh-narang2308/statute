"""Seeded property tests (hypothesis is not installed; we use fixed-seed random sweeps) and
regression/determinism checks against the generator + independent verifier."""
import json
import random
import tempfile
from pathlib import Path

from conftest import audit, codes, line, make_ext, retotal

STATES = ["27", "29", "24", "33", "07"]
HSNS = [("2523", "PPC Cement 50kg", "BAG"), ("3208", "Enamel Paint 20 L", "TIN"), ("7318", "MS Hex Bolt", "NOS"),
        ("8481", "Brass Ball Valve", "NOS"), ("8544", "PVC Cable", "MTR"), ("3917", "PVC Pipe", "NOS")]


def _random_clean(rng):
    s, r = rng.choice(STATES), rng.choice(STATES)
    ls = []
    for _ in range(rng.randint(1, 5)):
        h, d, u = rng.choice(HSNS)
        disc = rng.choice([None, None, round(rng.uniform(1, 50), 2)])
        ls.append(line(hsn=h, desc=d, unit=u, qty=rng.randint(1, 200), price=round(rng.uniform(5, 5000), 2), disc=disc, inter=s != r))
    issue = f"2026-{rng.randint(1, 8):02d}-{rng.randint(1, 28):02d}"
    return make_ext(s, r, lines=ls, issue=issue)


def test_property_random_clean_invoices_pass():
    rng = random.Random(1234)
    for _ in range(300):
        a = audit(_random_clean(rng))
        assert a.verdict.value == "PASS_CHECKED_SUBSET", codes(a)


def test_property_any_taxable_perturbation_over_tolerance_is_caught():
    rng = random.Random(99)
    for _ in range(200):
        x = _random_clean(rng)
        i = rng.randrange(len(x["lines"]))
        x["lines"][i]["taxable_value"] = round(x["lines"][i]["taxable_value"] + rng.choice([-1, 1]) * rng.uniform(1.01, 5000), 2)
        assert "LINE_ARITHMETIC_ERROR" in codes(audit(x))


def test_property_engine_is_deterministic():
    rng = random.Random(7)
    for _ in range(50):
        x = _random_clean(rng)
        assert audit(x).model_dump_json() == audit(x).model_dump_json()


def test_property_inter_intra_follow_states():
    rng = random.Random(5)
    for _ in range(100):
        x = _random_clean(rng)
        a = audit(x)
        inter = x["supplier"]["state_code"] != x["recipient"]["state_code"]
        assert a.tax_type.value == ("INTER_IGST" if inter else "INTRA_CGST_SGST")


def test_regression_generator_verifier_agreement_and_determinism():
    from gen.generator import build
    from verify.verify import verify_split
    from evaluation.agree import check_split
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        build("dev", 150, 555, Path(d1))
        build("dev", 150, 555, Path(d2))
        for sub in ("texts", "clean", "meta"):
            a = sorted((Path(d1) / sub).iterdir())
            b = sorted((Path(d2) / sub).iterdir())
            assert [p.read_bytes() for p in a] == [p.read_bytes() for p in b], f"non-deterministic {sub}"
        assert verify_split(Path(d1))["schema_invalid"] == 0
        r = check_split(Path(d1))
        assert r["arith_agreement_rate"] == 1.0
        assert r["full_agreement_rate"] == 1.0


def test_regression_generated_gstins_are_fictional():
    from gst_audit.gstin import is_fictional
    root = Path(__file__).resolve().parents[1] / "data" / "dev" / "clean"
    files = sorted(root.glob("*.json"))[:200]
    if not files:
        return
    for p in files:
        c = json.loads(p.read_text())
        for party in ("supplier", "recipient"):
            g = c[party]["gstin"]
            if g and len(g) == 15:
                assert is_fictional(g), (p.name, g)


def test_rules_parser_roundtrip_on_clean_template():
    from evaluation.rules_parser import extract
    text = """TAX INVOICE
Test Supplier
1 Test Road
GSTIN: 27ABCQD1234E1Z5
Invoice No: INV/001/26
Invoice Date: 05/01/2026
Place of Supply: Karnataka (29)
Reverse Charge: No

Bill To: Test Buyer
  1 Test Road, State 29
  GSTIN: 29PQRQS5678T1Z5
  State: Karnataka (29)

1. Brass Ball Valve | HSN 8481 | 10 NOS x 500.00 | Taxable Value 5,000.00 | IGST 18% 900.00

Taxable Value: 5,000.00
IGST: 900.00
Grand Total: Rs. 5,900.00
Amount in words: Rupees Five Thousand Nine Hundred Only"""
    e = extract(text)
    assert e["invoice"]["number"] == "INV/001/26" and e["invoice"]["issue_date"] == "2026-01-05"
    assert e["invoice"]["declared_place_of_supply_state_code"] == "29" and e["invoice"]["reverse_charge"] is False
    l = e["lines"][0]
    assert (l["hsn"], l["qty"], l["unit"], l["unit_price"], l["taxable_value"], l["igst_rate"]) == ("8481", 10.0, "NOS", 500.0, 5000.0, 18.0)
    assert e["totals"]["grand_total"] == 5900.0 and e["totals"]["amount_in_words_value"] == 5900.0
