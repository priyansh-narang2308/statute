"""Deterministic GST-Audit engine (v2). Every finding carries a rule_ref; every unsupported
situation returns NEEDS_REVIEW or OUT_OF_SCOPE."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from . import ENGINE_VERSION
from .gstin import checksum_ok, is_fictional, structure_ok
from .models import (Audit, DocType, Extraction, Finding, PlaceOfSupply, ScopeFlag, Severity,
                     TaxType, TimeOfSupply, Verdict)
from .pos import place_of_supply
from .rates import RateTable
from .tos import decide, receipt_date

INV_NO_RE = re.compile(r"^[A-Za-z0-9/-]{1,16}$")

# Particulars of Rule 46 that v1 does not assess (reported on every audit).
UNASSESSED = [
    "r46(b)_uniqueness_within_FY",
    "r46(e)(f)_unregistered_recipient_particulars",
    "r46(q)_signature_or_digital_signature",
    "r46(r)_QR_code_with_IRN",
    "r46(s)_e_invoice_declaration",
    "r46_proviso_HSN_digit_count_by_turnover",
    "s15_taxable_value_inclusions_other_than_line_discounts",
]


@dataclass
class Config:
    fictional_mode: bool = True
    tolerance: float = 1.00            # INR, per amount
    holidays: Optional[frozenset[date]] = None
    window_days: int = 60


@dataclass
class _Ctx:
    findings: list[Finding] = field(default_factory=list)
    review: list[str] = field(default_factory=list)
    oos: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)

    def add(self, code, sev, fld, ref, line=None, exp=None, found=None):
        self.findings.append(Finding(code=code, severity=sev, line_index=line, field=fld,
                                     expected=None if exp is None else str(exp),
                                     found=None if found is None else str(found), rule_ref=ref))

    def nr(self, reason):
        if reason not in self.review:
            self.review.append(reason)


def _d(s: Optional[str]) -> Optional[date]:
    return date.fromisoformat(s) if s else None


def _close(a: Optional[float], b: Optional[float], tol: float) -> bool:
    return a is not None and b is not None and abs(a - b) <= tol + 1e-9


class Engine:
    def __init__(self, table: Optional[RateTable] = None, config: Optional[Config] = None):
        self.table = table or RateTable()
        self.cfg = config or Config()

    # ------------------------------------------------------------------ public
    def audit(self, x: Extraction) -> Audit:
        c = _Ctx()
        self._scope(x, c)
        pos_res = None
        tos_out = None
        if not c.oos:
            self._rule46(x, c)
            self._gstins(x, c)
            self._other_charges(x, c)
            self._arithmetic(x, c)
            pos_res = place_of_supply(x)
            c.oos += pos_res.out_of_scope
            for r in pos_res.needs_review:
                c.nr(r)
            c.assumptions += pos_res.assumptions
            if not c.oos:
                self._declared_pos(x, pos_res, c)
                self._tax_type(x, pos_res.tax_type, c)
                tos_out = self._rates(x, pos_res.tax_type, c)
        return self._finish(x, c, pos_res, tos_out)

    # ------------------------------------------------------------------ scope
    def _scope(self, x: Extraction, c: _Ctx):
        if x.doc_type != DocType.TAX_INVOICE:
            c.oos.append(f"DOC_TYPE_{x.doc_type.value}")
        for f in x.scope_flags:
            c.oos.append(f.value)
        if x.invoice.reverse_charge is True and ScopeFlag.REVERSE_CHARGE_YES.value not in c.oos:
            c.oos.append(ScopeFlag.REVERSE_CHARGE_YES.value)
        if x.recipient.gstin is None and x.recipient.name is not None and "RECIPIENT_GSTIN" not in [m.value for m in x.missing_facts]:
            pass  # missing recipient GSTIN is a Rule 46(d) finding, not automatically B2C

    # ------------------------------------------------------------------ Rule 46
    def _rule46(self, x: Extraction, c: _Ctx):
        s, r, inv = x.supplier, x.recipient, x.invoice
        if not (s.name and s.address and s.gstin):
            c.add("R46_MISSING_SUPPLIER_DETAILS", Severity.ERROR, "supplier", "CGST Rules r.46(a)")
        if not (r.name and r.address and r.gstin):
            c.add("R46_MISSING_RECIPIENT_DETAILS", Severity.ERROR, "recipient", "CGST Rules r.46(d)")
        if not inv.number:
            c.add("R46_MISSING_INVOICE_NUMBER", Severity.ERROR, "invoice.number", "CGST Rules r.46(b)")
        elif not INV_NO_RE.match(inv.number):
            c.add("R46_INVOICE_NO_INVALID", Severity.ERROR, "invoice.number", "CGST Rules r.46(b)",
                  exp="<=16 chars of A-Z a-z 0-9 - /", found=inv.number)
        if not inv.issue_date:
            c.add("R46_MISSING_DATE", Severity.ERROR, "invoice.issue_date", "CGST Rules r.46(c)")
        # r.46(p): whether tax is payable on reverse charge. A listed mandatory particular, so
        # absence is an ERROR (reassessed in phase3: was WARN in phase 2.5).
        if inv.reverse_charge is None:
            c.add("R46_MISSING_RCM_FLAG", Severity.ERROR, "invoice.reverse_charge", "CGST Rules r.46(p)")
        if not x.lines:
            c.add("R46_MISSING_LINES", Severity.ERROR, "lines", "CGST Rules r.46(h)")
        for i, ln in enumerate(x.lines):
            if not ln.hsn:
                c.add("R46_MISSING_HSN", Severity.ERROR, "hsn", "CGST Rules r.46(g)", line=i)
            if not ln.description:
                c.add("R46_MISSING_DESCRIPTION", Severity.ERROR, "description", "CGST Rules r.46(h)", line=i)
            if ln.qty is None or not ln.unit:
                c.add("R46_MISSING_QTY_UNIT", Severity.ERROR, "qty/unit", "CGST Rules r.46(i)", line=i)
            if ln.taxable_value is None:
                c.add("R46_MISSING_TAXABLE_VALUE", Severity.ERROR, "taxable_value", "CGST Rules r.46(k)", line=i)
            rates = [ln.cgst_rate, ln.sgst_rate, ln.utgst_rate, ln.igst_rate]
            amts = [ln.cgst_amount, ln.sgst_amount, ln.utgst_amount, ln.igst_amount]
            if all(v is None for v in rates):
                c.add("R46_MISSING_RATE", Severity.ERROR, "rate", "CGST Rules r.46(l)", line=i)
            if all(v is None for v in amts):
                c.add("R46_MISSING_TAX_AMOUNT", Severity.ERROR, "tax_amount", "CGST Rules r.46(m)", line=i)
        if x.totals.grand_total is None:
            c.add("R46_MISSING_TOTAL_VALUE", Severity.ERROR, "totals.grand_total", "CGST Rules r.46(j)")

    # ------------------------------------------------------------------ GSTIN
    def _gstins(self, x: Extraction, c: _Ctx):
        for role, p in (("supplier", x.supplier), ("recipient", x.recipient)):
            g = p.gstin
            if not g:
                continue
            if not structure_ok(g):
                c.add("GSTIN_STRUCTURE_INVALID", Severity.ERROR, f"{role}.gstin", "GSTIN format (GSTN); docs/RULE_SOURCES.md#gstin", found=g)
                continue
            if not checksum_ok(g):
                c.add("GSTIN_CHECKSUM_INVALID", Severity.ERROR, f"{role}.gstin", "GSTIN check digit (GSTN); docs/RULE_SOURCES.md#gstin", found=g)
            if self.cfg.fictional_mode and not is_fictional(g):
                c.nr("NON_FICTIONAL_GSTIN_IN_FICTIONAL_MODE")
            if p.state_code and p.state_code != g[:2]:
                c.add("GSTIN_STATE_MISMATCH", Severity.WARN, f"{role}.state_code", "consistency: GSTIN state prefix", exp=g[:2], found=p.state_code)

    # ------------------------------------------------------------------ s.15 value
    def _other_charges(self, x: Extraction, c: _Ctx):
        # Freight, packing, insurance etc. charged on the invoice raise s.15 (value) and
        # composite-supply questions that v1 does not decide.
        if any((ch.amount or 0) != 0 for ch in x.other_charges):
            c.nr("TAXABLE_VALUE_COMPONENTS_UNSUPPORTED")

    # ------------------------------------------------------------------ arithmetic
    def _arithmetic(self, x: Extraction, c: _Ctx):
        tol = self.cfg.tolerance
        sums = {"taxable": 0.0, "cgst": 0.0, "sgst": 0.0, "utgst": 0.0, "igst": 0.0}
        complete = True
        for i, ln in enumerate(x.lines):
            if ln.qty is not None and ln.unit_price is not None and ln.taxable_value is not None:
                exp = round(ln.qty * ln.unit_price - (ln.discount or 0.0), 2)
                if not _close(exp, ln.taxable_value, tol):
                    c.add("LINE_ARITHMETIC_ERROR", Severity.ERROR, "taxable_value", "CGST Rules r.46(i)-(k); CGST s.15(3)(a)",
                          line=i, exp=exp, found=ln.taxable_value)
            for k in ("cgst", "sgst", "utgst", "igst"):
                rate, amt = getattr(ln, f"{k}_rate"), getattr(ln, f"{k}_amount")
                if rate is not None and amt is not None and ln.taxable_value is not None:
                    exp = round(ln.taxable_value * rate / 100, 2)
                    if not _close(exp, amt, tol):
                        c.add("TAX_AMOUNT_ERROR", Severity.ERROR, f"{k}_amount", "CGST Rules r.46(m)", line=i, exp=exp, found=amt)
                if amt is not None:
                    sums[k] += amt
            if ln.taxable_value is None:
                complete = False
            else:
                sums["taxable"] += ln.taxable_value
        t = x.totals
        if complete and x.lines:
            for k, tv in (("taxable", t.taxable_total), ("cgst", t.cgst_total), ("sgst", t.sgst_total),
                          ("utgst", t.utgst_total), ("igst", t.igst_total)):
                if tv is not None and not _close(round(sums[k], 2), tv, tol):
                    c.add("TOTAL_ARITHMETIC_ERROR", Severity.ERROR, f"totals.{k}_total", "CGST Rules r.46(j)", exp=round(sums[k], 2), found=tv)
        taxable_base = t.taxable_total if t.taxable_total is not None else (round(sums["taxable"], 2) if complete else None)
        if t.grand_total is not None and taxable_base is not None:
            ro = t.round_off or 0.0
            if abs(ro) > 1.0 + 1e-9:
                c.add("ROUND_OFF_EXCESSIVE", Severity.WARN, "totals.round_off", "consistency: round-off <= INR 1", found=ro)
            charges = sum(ch.amount or 0 for ch in x.other_charges)
            exp = round(taxable_base + sum(v or 0 for v in (t.cgst_total, t.sgst_total, t.utgst_total, t.igst_total)) + ro + charges, 2)
            if not _close(exp, t.grand_total, tol):
                c.add("TOTAL_ARITHMETIC_ERROR", Severity.ERROR, "totals.grand_total", "CGST Rules r.46(j)", exp=exp, found=t.grand_total)
        if t.amount_in_words_value is not None and t.grand_total is not None and not _close(t.amount_in_words_value, t.grand_total, 0.5):
            c.add("AMOUNT_IN_WORDS_INCONSISTENT", Severity.INFO, "totals.amount_in_words", "consistency only (not a Rule 46 particular)",
                  exp=t.grand_total, found=t.amount_in_words_value)

    # ------------------------------------------------------------------ place of supply
    def _declared_pos(self, x: Extraction, pos_res, c: _Ctx):
        d = x.invoice.declared_place_of_supply_state_code
        if pos_res.tax_type == TaxType.INTER_IGST and not d:
            c.add("R46_MISSING_POS_INTERSTATE", Severity.ERROR, "invoice.place_of_supply", "CGST Rules r.46(n)")
        if d and pos_res.state and d != pos_res.state:
            c.add("POS_DECLARED_MISMATCH", Severity.ERROR, "invoice.place_of_supply", f"IGST Act {pos_res.basis}",
                  exp=pos_res.state, found=d)

    def _tax_type(self, x: Extraction, tt: TaxType, c: _Ctx):
        if tt == TaxType.UNDETERMINED:
            return
        for i, ln in enumerate(x.lines):
            has_igst = (ln.igst_rate or 0) > 0 or (ln.igst_amount or 0) > 0
            has_split = any((v or 0) > 0 for v in (ln.cgst_rate, ln.sgst_rate, ln.utgst_rate, ln.cgst_amount, ln.sgst_amount, ln.utgst_amount))
            if tt == TaxType.INTER_IGST and has_split:
                c.add("WRONG_TAX_TYPE", Severity.ERROR, "tax_type", "IGST Act s.7(1), s.10(1)", line=i, exp="IGST", found="CGST+SGST/UTGST")
            elif tt != TaxType.INTER_IGST and has_igst:
                c.add("WRONG_TAX_TYPE", Severity.ERROR, "tax_type", "IGST Act s.8(1), s.10(1)", line=i, exp="CGST+SGST/UTGST", found="IGST")
            elif tt == TaxType.INTRA_CGST_SGST and ln.cgst_rate is not None and ln.sgst_rate is not None and ln.cgst_rate != ln.sgst_rate:
                c.add("CGST_SGST_UNEQUAL", Severity.ERROR, "rate", "9/2025-CT(R) and State Tax (Rate) parallel schedules", line=i,
                      exp=ln.cgst_rate, found=ln.sgst_rate)

    # ------------------------------------------------------------------ rate + time of supply
    def _rates(self, x: Extraction, tt: TaxType, c: _Ctx):
        inv = x.invoice
        I, S = _d(inv.issue_date), _d(inv.supply_date)
        book, bank = _d(inv.payment_book_date), _d(inv.payment_bank_credit_date)
        out = None
        for i, ln in enumerate(x.lines):
            if not ln.hsn or I is None:
                continue
            if not self.table.known(ln.hsn):
                c.nr("HSN_NOT_IN_VERIFIED_TABLE")
                continue
            changes = self.table.change_dates(ln.hsn)
            near = min(changes, key=lambda d: abs((d - I).days))
            P, why = receipt_date(book, bank, near, self.cfg.holidays)
            if why:
                c.nr(why)
                continue
            res = decide(S, I, P, changes, self.cfg.window_days)
            c.assumptions += [a for a in res.assumptions if a not in c.assumptions]
            if res.version is None:
                c.nr(res.rule if res.rule != "INVOICE_DATE_MISSING" else "RATE_TRANSITION_FACTS_MISSING")
                continue
            row, why = self.table.lookup(ln.hsn, res.lookup_date, ln.description)
            if row is None:
                c.nr(why)
                continue
            # Accumulate per-line ToS; don't overwrite previous lines' results.
            line_tos = TimeOfSupply(rule_applied=res.rule, rate_version_dates=[row.valid_from.isoformat()])
            if out is None:
                out = line_tos
            else:
                # Merge: keep the first rule but accumulate distinct version dates.
                for d_str in line_tos.rate_version_dates:
                    if d_str not in out.rate_version_dates:
                        out.rate_version_dates.append(d_str)
            if tt == TaxType.INTER_IGST:
                if ln.igst_rate is not None and ln.igst_rate != row.igst:
                    c.add("RATE_MISMATCH_FOR_HSN_AND_DATE", Severity.ERROR, "igst_rate", f"{row.source} [{row.row_id}]; CGST {res.rule}",
                          line=i, exp=row.igst, found=ln.igst_rate)
            elif tt == TaxType.INTRA_CGST_SGST:
                for k, want in (("cgst", row.cgst), ("sgst", row.sgst)):
                    got = getattr(ln, f"{k}_rate")
                    if got is not None and got != want:
                        c.add("RATE_MISMATCH_FOR_HSN_AND_DATE", Severity.ERROR, f"{k}_rate", f"{row.source} [{row.row_id}]; CGST {res.rule}",
                              line=i, exp=want, found=got)
                        break
        return out

    # ------------------------------------------------------------------ verdict
    def _finish(self, x, c: _Ctx, pos_res, tos_out) -> Audit:
        if c.oos:
            verdict = Verdict.OUT_OF_SCOPE
            findings, review = [], []
        else:
            findings, review = c.findings, c.review
            if any(f.severity == Severity.ERROR for f in findings):
                verdict = Verdict.ISSUES_FOUND
            elif review:
                verdict = Verdict.NEEDS_REVIEW
            else:
                verdict = Verdict.PASS_CHECKED_SUBSET
        pos = None
        if pos_res is not None:
            pos = PlaceOfSupply(state_code=pos_res.state, basis=pos_res.basis,
                                declared=x.invoice.declared_place_of_supply_state_code)
        return Audit(engine_version=ENGINE_VERSION, rules_version=self.table.version, verdict=verdict,
                     tax_type=pos_res.tax_type if pos_res else TaxType.UNDETERMINED,
                     place_of_supply=pos, time_of_supply=tos_out, findings=findings,
                     needs_review_reasons=sorted(set(review)), out_of_scope_reasons=sorted(set(c.oos)),
                     assumptions=c.assumptions, unassessed_particulars=UNASSESSED)
