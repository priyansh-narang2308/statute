"""Time of supply for goods around rate changes: CGST Act s.12(2) and s.14.

Verbatim text: docs/RULE_SOURCES.md. Encoding:

For one change date C (events compared as 'on/after C' = after):
  supply before C: I,P after -> earlier(I,P)  [s.14(a)(i)]  => new rate
                   I before, P after -> I      [s.14(a)(ii)] => old rate
                   P before, I after -> P      [s.14(a)(iii)]=> old rate
                   all before -> s.12           => old rate
  supply after C:  I before, P after -> P      [s.14(b)(i)]  => new rate
                   I,P before -> earlier(I,P)  [s.14(b)(ii)] => old rate
                   I after, P before -> I      [s.14(b)(iii)]=> new rate
                   all after -> s.12            => new rate

Unknown events (supply or payment date not stated) are enumerated over every interval
between change dates that lies within `window_days` of the invoice date. If all possibilities
give the same rate version the result is decided; otherwise NEEDS_REVIEW.
ASSUMPTION (reported in output): unstated supply/payment dates lie within `window_days`
of the invoice date.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from itertools import product
from typing import Optional

NEW_RATE_RULES = {"CGST_s14_a_i", "CGST_s14_b_i", "CGST_s14_b_iii"}


def working_day_after(c: date, n: int, holidays: frozenset[date]) -> date:
    d, k = c, 0
    while k < n:
        d += timedelta(days=1)
        if d.weekday() < 5 and d not in holidays:
            k += 1
    return d


def receipt_date(book: Optional[date], bank: Optional[date], change: Optional[date],
                 holidays: Optional[frozenset[date]]) -> tuple[Optional[date], Optional[str]]:
    """Date of receipt of payment for s.14.

    Explanation to s.14: earlier of books entry and bank credit.
    Proviso: if the bank credit is after four working days from the date of change, the
    date of receipt is the bank credit date. Interpretation: count working days starting
    the day after C (documented). Without a holiday calendar the 4th working day is only
    bounded below; credits within 7 calendar days after that bound are unresolved.
    """
    if book is None and bank is None:
        return None, None
    if book is None or bank is None:
        if bank is None:
            # book date only: proviso cannot be checked if the (unknown) bank credit could be
            # late. Accept the book date (the earlier-of rule can only move P earlier).
            return book, None
        return bank, None
    p = min(book, bank)
    if change is not None and bank >= change and book < bank:
        lo = working_day_after(change, 4, holidays or frozenset())
        if holidays is None and lo < bank <= lo + timedelta(days=7):
            return None, "BANK_CREDIT_PROVISO_UNRESOLVED"
        if bank > lo:
            return bank, None
    return p, None


def _rule(s_after: bool, i_after: bool, p_after: bool) -> str:
    if s_after == i_after == p_after:
        return "CGST_s12"
    if not s_after:
        if i_after and p_after:
            return "CGST_s14_a_i"
        if not i_after and p_after:
            return "CGST_s14_a_ii"
        return "CGST_s14_a_iii"
    if not i_after and p_after:
        return "CGST_s14_b_i"
    if not i_after and not p_after:
        return "CGST_s14_b_ii"
    return "CGST_s14_b_iii"


@dataclass
class TosResult:
    version: Optional[int]           # number of change dates whose new rate applies
    rule: str                        # rule used at the decisive change, or reason
    lookup_date: Optional[date] = None
    assumptions: list[str] = field(default_factory=list)


def decide(S: Optional[date], I: Optional[date], P: Optional[date], changes: list[date],
           window_days: int = 60) -> TosResult:
    if I is None:
        return TosResult(None, "INVOICE_DATE_MISSING")
    changes = sorted(changes)
    n = len(changes)
    # interval j means: on/after changes[:j], before changes[j:]
    bounds = [date.min] + changes + [date.max]

    def interval_of(d: date) -> int:
        return sum(1 for c in changes if d >= c)

    lo, hi = I - timedelta(days=window_days), I + timedelta(days=window_days)
    allowed = [j for j in range(n + 1) if bounds[j] <= hi and (bounds[j + 1] - timedelta(days=1)) >= lo]

    opts_s = [interval_of(S)] if S else allowed
    opts_p = [interval_of(P)] if P else allowed
    i_int = interval_of(I)
    assumptions = []
    if (S is None or P is None) and len(allowed) < n + 1:
        assumptions.append(f"UNSTATED_DATES_ASSUMED_WITHIN_{window_days}_DAYS_OF_INVOICE")

    versions, rules = set(), set()
    for s_int, p_int in product(opts_s, opts_p):
        v, decisive = 0, "CGST_s12"
        for k in range(n):  # change index k: event is 'after' if its interval > k
            r = _rule(s_int > k, i_int > k, p_int > k)
            if r == "CGST_s12":
                v += 1 if i_int > k else 0
            else:
                decisive = r
                v += 1 if r in NEW_RATE_RULES else 0
        versions.add(v)
        rules.add(decisive)
    if len(versions) != 1:
        return TosResult(None, "RATE_TRANSITION_FACTS_MISSING", assumptions=assumptions)
    v = versions.pop()
    look = changes[v - 1] if v > 0 else (changes[0] - timedelta(days=1) if changes else I)
    return TosResult(v, rules.pop() if len(rules) == 1 else "CGST_s14_mixed", look, assumptions)
