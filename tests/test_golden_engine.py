"""Golden legal cases run end-to-end through the engine (not just tos/pos helpers).
Rate change C = 1 Nov 2026 (02/2026-CT(R)): retreaded tractor tyres (4012) 18% -> 5%.
Each case: (description with legal clause, facts, expected verdict/rate behaviour)."""
import pytest

from conftest import audit, codes, line, make_ext

TRACTOR = "Retreaded Tractor Tyre 13.6-28"
B, A = "2026-10-25", "2026-11-10"  # before / after C, with payment dates far from the proviso window


def tyre(rate):
    return [line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=rate)]


# (clause, S, I, P, correct GST rate)
CASES = [
    ("CGST s.14(a)(i): supply before C, invoice and payment after -> new rate", B, A, A, 5.0),
    ("CGST s.14(a)(ii): supply and invoice before C, payment after -> old rate", B, B, A, 18.0),
    ("CGST s.14(a)(iii): supply and payment before C, invoice after -> old rate", B, A, B, 18.0),
    ("CGST s.14(b)(i): supply and payment after C, invoice before -> new rate", A, B, A, 5.0),
    ("CGST s.14(b)(ii): supply after C, invoice and payment before -> old rate", A, B, B, 18.0),
    ("CGST s.14(b)(iii): supply and invoice after C, payment before -> new rate", A, A, B, 5.0),
]


@pytest.mark.parametrize("clause,S,I,P,rate", CASES, ids=[c[0][:18] for c in CASES])
def test_golden_s14_engine_correct_rate_passes(clause, S, I, P, rate):
    a = audit(make_ext(issue=I, supply=S, book=P, bank=P, lines=tyre(rate)))
    assert a.verdict.value == "PASS_CHECKED_SUBSET", (clause, codes(a), a.needs_review_reasons)


@pytest.mark.parametrize("clause,S,I,P,rate", CASES, ids=[c[0][:18] for c in CASES])
def test_golden_s14_engine_wrong_side_rate_flagged(clause, S, I, P, rate):
    wrong = 18.0 if rate == 5.0 else 5.0
    a = audit(make_ext(issue=I, supply=S, book=P, bank=P, lines=tyre(wrong)))
    f = [f for f in a.findings if f.code == "RATE_MISMATCH_FOR_HSN_AND_DATE"]
    assert f and float(f[0].expected) == rate / 2, clause


def test_golden_s14_proviso_late_bank_credit_engine():
    # s.14 proviso: books entry before C, bank credit > 4 working days after C -> receipt = bank date.
    # supply after C, invoice before C, receipt after C -> (b)(i) new rate.
    a = audit(make_ext(issue="2026-10-29", supply="2026-11-03", book="2026-10-30", bank="2026-11-25", lines=tyre(5.0)))
    assert a.verdict.value == "PASS_CHECKED_SUBSET" and a.time_of_supply.rule_applied == "CGST_s14_b_i"


def test_golden_s14_explanation_earlier_of_book_and_bank_engine():
    # Explanation: receipt = earlier of books entry (before C) and bank credit (2 Nov, within 4 working days)
    # supply after, invoice before, receipt before -> (b)(ii) old rate.
    a = audit(make_ext(issue="2026-10-29", supply="2026-11-03", book="2026-10-30", bank="2026-11-02", lines=tyre(18.0)))
    assert a.verdict.value == "PASS_CHECKED_SUBSET" and a.time_of_supply.rule_applied == "CGST_s14_b_ii"


def test_golden_pre_regime_time_of_supply_unverified():
    # 22 Sep 2025 regime change: (a)(iii) points to the pre-regime rate, which is not verified -> abstain.
    a = audit(make_ext(issue="2025-09-24", supply="2025-09-19", book="2025-09-18", bank="2025-09-18",
                       lines=[line(hsn="8481", qty=1, price=100.0, rate=18.0)]))
    assert a.verdict.value == "NEEDS_REVIEW" and "RATE_VERSION_UNVERIFIED" in a.needs_review_reasons


def test_golden_s10_1_b_same_state_ship_to_named_third_party():
    # Ship-to party different from bill-to (different name) in the SAME state as bill-to:
    # s.10(1)(b) still applies; PoS = bill-to state.
    x = make_ext("27", "29", ship="29")
    a = audit(x)
    assert "IGST_s10_1_b" in a.place_of_supply.basis and a.place_of_supply.state_code == "29"


def test_golden_s10_1_c_no_movement_basis():
    x = make_ext("27", "27")
    x["movement"]["goods_movement"] = False
    assert "IGST_s10_1_c" in audit(x).place_of_supply.basis


def test_golden_s7_5_sez_is_out_of_scope_even_intra_state():
    # IGST s.7(5)(b): supply to an SEZ unit is inter-State even within one State; v1 marks it out of scope.
    a = audit(make_ext("27", "27", flags=["SEZ"]))
    assert a.verdict.value == "OUT_OF_SCOPE" and a.tax_type.value == "UNDETERMINED"


def test_golden_r46_n_pos_not_required_intra_state():
    # r.46(n) requires place of supply with state name only for inter-State supply.
    a = audit(make_ext("29", "29", pos=None))
    assert a.verdict.value == "PASS_CHECKED_SUBSET"


def test_golden_r46_p_rcm_no_is_compliant():
    assert audit(make_ext(rcm=False)).verdict.value == "PASS_CHECKED_SUBSET"
