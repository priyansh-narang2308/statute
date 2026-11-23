"""Golden cases: IGST Act s.7/s.8 (inter/intra) and s.10(1) place of supply for goods."""
from conftest import audit, codes, line, make_ext, retotal


def test_s8_intra_state_cgst_sgst_passes():
    a = audit(make_ext("27", "27"))
    assert a.tax_type.value == "INTRA_CGST_SGST" and a.verdict.value == "PASS_CHECKED_SUBSET"


def test_s7_inter_state_igst_passes():
    a = audit(make_ext("27", "29"))
    assert a.tax_type.value == "INTER_IGST" and a.verdict.value == "PASS_CHECKED_SUBSET"
    assert a.place_of_supply.state_code == "29"


def test_s10_1_b_bill_to_ship_to_pos_is_bill_to_state():
    # supplier MH, bill-to MH, ship-to KA on buyer's direction -> PoS = MH (intra)
    x = make_ext("27", "27", ship="29")
    a = audit(x)
    assert a.place_of_supply.state_code == "27" and "IGST_s10_1_b" in a.place_of_supply.basis
    assert a.tax_type.value == "INTRA_CGST_SGST" and a.verdict.value == "PASS_CHECKED_SUBSET"


def test_s10_1_b_igst_charged_on_bill_to_ship_to_is_wrong():
    x = make_ext("27", "27", ship="29", lines=[line(inter=True)])
    a = audit(x)
    assert "WRONG_TAX_TYPE" in codes(a)


def test_s10_1_b_bill_to_other_state_ship_to_supplier_state_is_inter():
    x = make_ext("27", "29", ship="27")
    a = audit(x)
    assert a.tax_type.value == "INTER_IGST" and a.place_of_supply.state_code == "29"


def test_declared_pos_mismatch_is_error():
    a = audit(make_ext("27", "29", pos="27"))
    assert "POS_DECLARED_MISMATCH" in codes(a) and a.verdict.value == "ISSUES_FOUND"


def test_wrong_tax_type_intra_with_igst():
    a = audit(make_ext("27", "27", lines=[line(inter=True)]))
    assert codes(a) == ["WRONG_TAX_TYPE"]


def test_dispatch_from_other_state_needs_review():
    a = audit(make_ext("27", "27", dispatch="24"))
    assert a.verdict.value == "NEEDS_REVIEW" and "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION" in a.needs_review_reasons


def test_ut_without_legislature_needs_review():
    a = audit(make_ext("04", "04"))
    assert a.tax_type.value == "INTRA_CGST_UTGST" and "UTGST_RATES_NOT_VERIFIED" in a.needs_review_reasons


def test_delivery_assumption_is_reported():
    assert "DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS" in audit(make_ext("27", "29")).assumptions


def test_supplier_state_unknown_needs_review():
    x = make_ext("27", "29")
    x["supplier"]["gstin"] = None
    x["supplier"]["state_code"] = None
    a = audit(x)
    assert "SUPPLIER_LOCATION_UNDETERMINED" in a.needs_review_reasons
    assert a.verdict.value == "ISSUES_FOUND"  # missing supplier GSTIN is itself a r.46(a) error
