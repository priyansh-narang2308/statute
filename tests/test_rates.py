"""Versioned rate table: only LIVE (source-verified) rows; transitions and guards."""
from datetime import date

from gst_audit.rates import RateTable
from conftest import audit, codes, line, make_ext, retotal

T = RateTable()
TRACTOR = "Retreaded Tractor Tyre 13.6-28"
TRUCK = "Retreaded Truck Tyre 10.00-20"


def test_unverified_rows_not_loaded():
    assert not T.known("4011") and not T.known("3101") and not T.known("9403")


def test_pre_regime_dates_unverified():
    row, why = T.lookup("8481", date(2025, 9, 1), None)
    assert row is None and why == "RATE_VERSION_UNVERIFIED"


def test_4012_transition_and_guard():
    assert T.lookup("4012", date(2026, 10, 31), TRACTOR)[0].igst == 18
    assert T.lookup("4012", date(2026, 11, 1), TRACTOR)[0].igst == 5
    assert T.lookup("4012", date(2026, 11, 1), TRUCK)[0].igst == 18


def test_invoice_date_alone_after_change_abstains():
    # s.14: with supply and payment dates unknown, an invoice 9 days after C could be (a)(iii) old
    # or s.12 new -> engine must not guess.
    x = make_ext(issue="2026-11-10", lines=[line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=18.0)])
    a = audit(x)
    assert a.verdict.value == "NEEDS_REVIEW" and "RATE_TRANSITION_FACTS_MISSING" in a.needs_review_reasons


def test_engine_rate_mismatch_after_change():
    x = make_ext(issue="2026-11-10", supply="2026-11-10", book="2026-11-10", bank="2026-11-10", lines=[line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=18.0)])
    a = audit(x)
    f = [f for f in a.findings if f.code == "RATE_MISMATCH_FOR_HSN_AND_DATE"]
    assert f and float(f[0].expected) == 2.5 and "R4012-b" in f[0].rule_ref


def test_engine_new_rate_accepted_after_change():
    x = make_ext(issue="2026-11-10", supply="2026-11-10", book="2026-11-10", bank="2026-11-10",
                 lines=[line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=5.0)])
    a = audit(x)
    assert codes(a) == [] and a.verdict.value == "PASS_CHECKED_SUBSET"


def test_non_tractor_retread_keeps_18_after_change():
    x = make_ext(issue="2026-11-10", supply="2026-11-10", book="2026-11-10", bank="2026-11-10",
                 lines=[line(hsn="4012", desc=TRUCK, qty=1, price=8000.0, rate=18.0)])
    assert audit(x).verdict.value == "PASS_CHECKED_SUBSET"


def test_engine_old_rate_case_b_ii():
    # supplied after C, invoice and payment before C -> old rate (18%) is correct
    x = make_ext(issue="2026-10-28", supply="2026-11-03", book="2026-10-29", bank="2026-10-29",
                 lines=[line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=18.0)])
    a = audit(x)
    assert codes(a) == [] and a.time_of_supply.rule_applied == "CGST_s14_b_ii"


def test_engine_rate_transition_missing_supply_date():
    x = make_ext(issue="2026-10-25", book="2026-11-10", bank="2026-11-10",
                 lines=[line(hsn="4012", desc=TRACTOR, qty=1, price=12000.0, rate=18.0)])
    assert "RATE_TRANSITION_FACTS_MISSING" in audit(x).needs_review_reasons


def test_unknown_hsn_needs_review():
    x = make_ext(lines=[line(hsn="9403", desc="Steel Office Cupboard")])
    a = audit(x)
    assert a.verdict.value == "NEEDS_REVIEW" and "HSN_NOT_IN_VERIFIED_TABLE" in a.needs_review_reasons


def test_guard_fact_missing_when_description_absent():
    x = make_ext(issue="2026-11-10", lines=[line(hsn="4012", desc=None, qty=1, price=12000.0, rate=5.0)])
    a = audit(x)
    assert "R46_MISSING_DESCRIPTION" in codes(a)


def test_rate_table_version_is_content_hash():
    assert T.version.startswith("rate_table@") and len(T.version) > 15
