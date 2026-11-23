"""Arithmetic checks (tolerance INR 1.00 per amount)."""
import pytest

from conftest import audit, clone, codes, line, make_ext, retotal


def test_line_arithmetic_error():
    x = make_ext()
    x["lines"][0]["taxable_value"] += 100
    assert "LINE_ARITHMETIC_ERROR" in codes(audit(x))


def test_discount_is_respected():
    assert codes(audit(make_ext(lines=[line(qty=10, price=500, disc=250)]))) == []


def test_tax_amount_error():
    x = make_ext()
    x["lines"][0]["cgst_amount"] += 5
    retotal(x)
    assert codes(audit(x)) == ["TAX_AMOUNT_ERROR"]


@pytest.mark.parametrize("delta,flag", [(0.9, False), (1.0, False), (1.5, True), (-2.0, True)])
def test_grand_total_tolerance_boundary(delta, flag):
    x = make_ext()
    x["totals"]["grand_total"] += delta
    x["totals"]["amount_in_words_value"] = x["totals"]["grand_total"]
    assert ("TOTAL_ARITHMETIC_ERROR" in codes(audit(x))) is flag


def test_column_total_error():
    x = make_ext(lines=[line(), line(hsn="7318", desc="MS Hex Bolt", qty=100, price=9.0)])
    x["totals"]["cgst_total"] += 10
    assert "TOTAL_ARITHMETIC_ERROR" in codes(audit(x))


def test_cgst_sgst_unequal():
    l = line()
    l["sgst_rate"] = 6.0
    l["sgst_amount"] = round(l["taxable_value"] * 0.06, 2)
    x = retotal(make_ext(lines=[l]))
    assert "CGST_SGST_UNEQUAL" in codes(audit(x))


def test_round_off_excessive_is_warn_only():
    x = make_ext()
    x["totals"]["round_off"] = 3.0
    x["totals"]["grand_total"] += 3.0
    x["totals"]["amount_in_words_value"] = x["totals"]["grand_total"]
    a = audit(x)
    assert codes(a) == ["ROUND_OFF_EXCESSIVE"] and a.verdict.value == "PASS_CHECKED_SUBSET"


def test_amount_in_words_inconsistent_is_info():
    x = make_ext()
    x["totals"]["amount_in_words_value"] = 1.0
    a = audit(x)
    assert codes(a) == ["AMOUNT_IN_WORDS_INCONSISTENT"] and a.findings[0].severity.value == "INFO"


def test_other_charges_need_review_not_error():
    x = make_ext()
    x["other_charges"] = [{"label": "Freight", "amount": 500.0}]
    retotal(x)
    a = audit(x)
    assert a.verdict.value == "NEEDS_REVIEW" and "TAXABLE_VALUE_COMPONENTS_UNSUPPORTED" in a.needs_review_reasons
    assert codes(a) == []
