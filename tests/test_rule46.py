"""Rule 46 particulars (CGST Rules) and scope."""
import pytest

from conftest import audit, codes, line, make_ext


def test_clean_invoice_passes_and_reports_unassessed():
    a = audit(make_ext())
    assert a.verdict.value == "PASS_CHECKED_SUBSET" and a.findings == []
    assert "r46(q)_signature_or_digital_signature" in a.unassessed_particulars


def test_missing_invoice_number():
    assert "R46_MISSING_INVOICE_NUMBER" in codes(audit(make_ext(number=None)))


@pytest.mark.parametrize("no", ["INV 001", "A" * 17, "INV#12", "INV_12"])
def test_invalid_invoice_number(no):
    assert "R46_INVOICE_NO_INVALID" in codes(audit(make_ext(number=no)))


@pytest.mark.parametrize("no", ["INV/001/26", "A" * 16, "KV-895", "1"])
def test_valid_invoice_number(no):
    assert "R46_INVOICE_NO_INVALID" not in codes(audit(make_ext(number=no)))


def test_missing_rcm_flag_is_error_r46p():
    a = audit(make_ext(rcm=None))
    f = [f for f in a.findings if f.code == "R46_MISSING_RCM_FLAG"][0]
    assert f.severity.value == "ERROR" and "r.46(p)" in f.rule_ref and a.verdict.value == "ISSUES_FOUND"


def test_missing_hsn_has_line_index():
    x = make_ext(lines=[line(), line(hsn=None)])
    a = audit(x)
    assert [(f.code, f.line_index) for f in a.findings] == [("R46_MISSING_HSN", 1)]


def test_interstate_missing_pos():
    assert "R46_MISSING_POS_INTERSTATE" in codes(audit(make_ext("27", "29", pos=None)))


def test_intrastate_missing_pos_is_not_flagged():
    assert codes(audit(make_ext("27", "27", pos=None))) == []


def test_missing_date():
    assert "R46_MISSING_DATE" in codes(audit(make_ext(issue=None)))


def test_every_finding_has_rule_ref():
    x = make_ext(number=None, rcm=None, lines=[line(hsn=None, qty=3, price=10.0)])
    x["totals"]["grand_total"] += 50
    for f in audit(x).findings:
        assert f.rule_ref


@pytest.mark.parametrize("kw,reason", [
    (dict(rcm=True), "REVERSE_CHARGE_YES"),
    (dict(flags=["SEZ"]), "SEZ"),
    (dict(flags=["EXPORT"]), "EXPORT"),
    (dict(flags=["E_INVOICE_IRN"]), "E_INVOICE_IRN"),
    (dict(flags=["SERVICES_PRESENT"]), "SERVICES_PRESENT"),
    (dict(doc="BILL_OF_SUPPLY"), "DOC_TYPE_BILL_OF_SUPPLY"),
    (dict(doc="CREDIT_NOTE"), "DOC_TYPE_CREDIT_NOTE"),
])
def test_out_of_scope_suppresses_findings(kw, reason):
    a = audit(make_ext(number=None, **kw))
    assert a.verdict.value == "OUT_OF_SCOPE" and reason in a.out_of_scope_reasons and a.findings == []
