"""Golden legal cases: CGST Act s.12/s.14 time of supply on a rate change.
Change C = 2026-11-01 (02/2026-CT(R): retreaded tractor tyres 18% -> 5%).
Each case cites the clause it encodes. version 1 = new rate, 0 = old rate."""
from datetime import date

import pytest

from gst_audit.tos import decide, receipt_date, working_day_after

C = date(2026, 11, 1)
B, A = date(2026, 10, 25), date(2026, 11, 5)   # before / after C


@pytest.mark.parametrize("case,S,I,P,version,rule", [
    ("s14(a)(i)   supplied before; invoice+payment after -> new", B, A, A, 1, "CGST_s14_a_i"),
    ("s14(a)(ii)  supplied before; invoice before, payment after -> old", B, B, A, 0, "CGST_s14_a_ii"),
    ("s14(a)(iii) supplied before; payment before, invoice after -> old", B, A, B, 0, "CGST_s14_a_iii"),
    ("s14(b)(i)   supplied after; invoice before, payment after -> new", A, B, A, 1, "CGST_s14_b_i"),
    ("s14(b)(ii)  supplied after; invoice+payment before -> old", A, B, B, 0, "CGST_s14_b_ii"),
    ("s14(b)(iii) supplied after; payment before, invoice after -> new", A, A, B, 1, "CGST_s14_b_iii"),
    ("s12 all before -> old", B, B, B, 0, "CGST_s12"),
    ("s12 all after -> new", A, A, A, 1, "CGST_s12"),
])
def test_s14_six_cases(case, S, I, P, version, rule):
    r = decide(S, I, P, [C])
    assert (r.version, r.rule) == (version, rule), case


def test_missing_supply_date_that_decides_outcome_abstains():
    # invoice before C, paid after C: S decides between (a)(ii) old and (b)(i) new
    r = decide(None, B, A, [C])
    assert r.version is None and r.rule == "RATE_TRANSITION_FACTS_MISSING"


def test_missing_date_that_does_not_matter_is_resolved():
    # (a)(iii) vs (b)(iii)?  S unknown, I after, P after: both (a)(i) and s12-after give new
    r = decide(None, A, A, [C])
    assert r.version == 1


def test_far_invoice_unknown_dates_bounded_by_window_with_assumption():
    r = decide(None, date(2026, 5, 1), None, [date(2025, 9, 22), C])
    assert r.version == 1
    assert "UNSTATED_DATES_ASSUMED_WITHIN_60_DAYS_OF_INVOICE" in r.assumptions


def test_missing_invoice_date():
    assert decide(B, None, B, [C]).rule == "INVOICE_DATE_MISSING"


# ---- s.14 Explanation (earlier of books / bank) and proviso (bank credit > 4 working days after C)
def test_fourth_working_day_after_change():
    # C = Sunday 1 Nov 2026 -> working days Mon 2, Tue 3, Wed 4, Thu 5
    assert working_day_after(C, 4, frozenset()) == date(2026, 11, 5)


def test_receipt_is_earlier_of_book_and_bank():
    assert receipt_date(date(2026, 10, 30), date(2026, 11, 2), C, None) == (date(2026, 10, 30), None)


def test_proviso_late_bank_credit_makes_bank_date_receipt():
    assert receipt_date(date(2026, 10, 30), date(2026, 11, 20), C, None) == (date(2026, 11, 20), None)


def test_proviso_unresolved_without_holiday_calendar():
    p, why = receipt_date(date(2026, 10, 30), date(2026, 11, 9), C, None)
    assert p is None and why == "BANK_CREDIT_PROVISO_UNRESOLVED"


def test_proviso_resolved_with_explicit_calendar():
    assert receipt_date(date(2026, 10, 30), date(2026, 11, 9), C, frozenset()) == (date(2026, 11, 9), None)


def test_proviso_holiday_shifts_fourth_working_day():
    hol = frozenset({date(2026, 11, 3)})
    assert working_day_after(C, 4, hol) == date(2026, 11, 6)
    assert receipt_date(date(2026, 10, 30), date(2026, 11, 6), C, hol) == (date(2026, 10, 30), None)
