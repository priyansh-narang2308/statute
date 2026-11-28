"""Statutory Financial Penalty and Risk Calculator for Indian GST Audits.

Statutory Basis:
- Section 16(2) CGST Act: Conditions for claiming Input Tax Credit (ITC). Defective Rule 46 invoices
  disallow 100% of the input tax credit for the buyer.
- Section 50(1) CGST Act: Mandatory interest at 18% per annum on unpaid, short-paid, or wrongly availed tax.
- Section 77 CGST Act / Section 19 IGST Act: Tax wrongly paid under incorrect head cannot be adjusted
  directly without re-issuance/refund.
- Section 122(1) CGST Act: Statutory penalty of ₹10,000 or 100% of tax evaded/wrongly availed, whichever
  is higher, for issuing incorrect invoice or taking ITC without legal invoice.
- Section 125 CGST Act: General statutory penalty up to ₹50,000 for procedural non-compliance.
"""
from __future__ import annotations

from typing import Any


def _f(val: Any) -> float | None:
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def get_total_tax_charged(extraction: dict) -> float:
    """Computes total GST charged across all heads (CGST + SGST + IGST)."""
    tot = (extraction or {}).get("totals") or {}
    cgst = _f(tot.get("cgst_total")) or 0.0
    sgst = _f(tot.get("sgst_total")) or 0.0
    igst = _f(tot.get("igst_total")) or 0.0
    tax_sum = cgst + sgst + igst
    if tax_sum > 0:
        return round(tax_sum, 2)

    # Fallback to sum of line item taxes
    lines_sum = 0.0
    for line in (extraction or {}).get("lines") or []:
        c = _f(line.get("cgst_amount")) or 0.0
        s = _f(line.get("sgst_amount")) or 0.0
        i = _f(line.get("igst_amount")) or 0.0
        lines_sum += (c + s + i)
    if lines_sum > 0:
        return round(lines_sum, 2)

    # Fallback to grand_total - taxable_total
    gt = _f(tot.get("grand_total"))
    tt = _f(tot.get("taxable_total"))
    if gt is not None and tt is not None and gt > tt:
        return round(gt - tt, 2)
    return 0.0


# Finding codes that completely invalidate invoice for ITC purposes under CGST Section 16(2) & Rule 46
FATAL_ITC_CODES = {
    "GSTIN_STRUCTURE_INVALID",
    "GSTIN_CHECKSUM_INVALID",
    "R46_MISSING_SUPPLIER_DETAILS",
    "R46_MISSING_INVOICE_NUMBER",
    "R46_INVOICE_NO_INVALID",
    "R46_MISSING_DATE",
    "WRONG_TAX_TYPE",
}

# Standard audit notice period assumption: 180 days (half-year audit cycle)
AUDIT_PERIOD_DAYS = 180
ANNUAL_INTEREST_RATE = 0.18


def calculate_financial_exposure(audit: dict, extraction: dict) -> dict:
    """Calculates granular statutory financial exposure for an audited invoice."""
    verdict = (audit or {}).get("verdict", "NEEDS_REVIEW")
    findings = (audit or {}).get("findings", [])
    ext = extraction or {}

    if verdict == "OUT_OF_SCOPE":
        return {
            "status": "OUT_OF_SCOPE",
            "total_exposure_inr": 0.0,
            "itc_disallowed_inr": 0.0,
            "tax_shortfall_inr": 0.0,
            "interest_exposure_inr": 0.0,
            "penalty_risk_inr": 0.0,
            "breakdown": [],
            "provisions_invoked": [],
            "notes": "Transaction is out of scope for standard B2B domestic goods audit.",
        }

    if verdict == "PASS_CHECKED_SUBSET" and not findings:
        return {
            "status": "COMPLIANT",
            "total_exposure_inr": 0.0,
            "itc_disallowed_inr": 0.0,
            "tax_shortfall_inr": 0.0,
            "interest_exposure_inr": 0.0,
            "penalty_risk_inr": 0.0,
            "breakdown": [],
            "provisions_invoked": ["CGST Act s.16(2) - Valid Tax Invoice"],
            "notes": "No statutory non-compliance detected. Full ITC claimable subject to GSTR-2B matching.",
        }

    if verdict == "NEEDS_REVIEW" and not findings:
        return {
            "status": "UNDETERMINED",
            "total_exposure_inr": 0.0,
            "itc_disallowed_inr": 0.0,
            "tax_shortfall_inr": 0.0,
            "interest_exposure_inr": 0.0,
            "penalty_risk_inr": 0.0,
            "breakdown": [],
            "provisions_invoked": [],
            "notes": "Invoice extraction or verification incomplete; human review required before assessing liability.",
        }

    total_tax_charged = get_total_tax_charged(ext)
    breakdown = []
    provisions = set()

    itc_disallowed = 0.0
    tax_shortfall = 0.0
    penalty_risk = 0.0

    # 1. Check for fatal ITC disallowance findings
    fatal_findings = [f for f in findings if f.get("code") in FATAL_ITC_CODES]
    if fatal_findings:
        reasons = ", ".join(f.get("code") for f in fatal_findings)
        itc_disallowed = total_tax_charged
        provisions.add("CGST Act s.16(2)(a)")
        provisions.add("CGST Rules Rule 46")
        if any(f.get("code") == "WRONG_TAX_TYPE" for f in fatal_findings):
            provisions.add("CGST Act s.77 / IGST Act s.19")
        breakdown.append({
            "category": "ITC Disallowance",
            "amount_inr": itc_disallowed,
            "statutory_ref": "CGST Act s.16(2)(a) r/w Rule 46",
            "reason": f"Defective tax invoice invalidates buyer input tax credit: {reasons}.",
        })

    # 2. Check for rate mismatches (shortfall or overcharge)
    lines = ext.get("lines") or []
    rate_shortfall_total = 0.0
    excess_tax_total = 0.0

    for f in findings:
        if f.get("code") == "RATE_MISMATCH_FOR_HSN_AND_DATE":
            idx = f.get("line_index")
            exp = _f(f.get("expected"))
            got = _f(f.get("found"))
            if idx is not None and idx < len(lines) and exp is not None and got is not None:
                tv = _f(lines[idx].get("taxable_value")) or 0.0
                diff = round((exp - got) * tv / 100, 2)
                if diff > 0:
                    rate_shortfall_total += diff
                elif diff < 0:
                    excess_tax_total += abs(diff)

    if rate_shortfall_total > 0:
        tax_shortfall += rate_shortfall_total
        provisions.add("CGST Act s.73(1)")
        breakdown.append({
            "category": "Tax Shortfall Liability",
            "amount_inr": rate_shortfall_total,
            "statutory_ref": "CGST Act s.73 / Notification under s.9",
            "reason": "GST under-billed against notified rates for HSN classification.",
        })

    if excess_tax_total > 0 and itc_disallowed == 0.0:
        itc_disallowed += excess_tax_total
        provisions.add("CGST Act s.16(2) - Excess Credit Disallowance")
        breakdown.append({
            "category": "Excess ITC Disallowance",
            "amount_inr": excess_tax_total,
            "statutory_ref": "CGST Act s.16(2) / s.73",
            "reason": "Excess tax charged over notified rate cannot be availed as ITC by recipient.",
        })

    # 3. Check for arithmetic errors
    arith_findings = [f for f in findings if "ARITHMETIC_ERROR" in f.get("code") or f.get("code") == "TAX_AMOUNT_ERROR"]
    if arith_findings and not fatal_findings and rate_shortfall_total == 0:
        # Arithmetic mismatch on invoice creates tax demand or credit block
        provisions.add("CGST Rules Rule 46(j)/(m)")
        breakdown.append({
            "category": "Arithmetic Reconciliation Deficit",
            "amount_inr": 0.0,
            "statutory_ref": "CGST Rules Rule 46(j)/(m)",
            "reason": "Line amount or tax column does not add up; invoice reconciliation blocked.",
        })

    # 4. Mandatory Interest calculation under Section 50(1) (18% p.a. for standard 180 days)
    interest_base = tax_shortfall
    if any(f.get("code") == "WRONG_TAX_TYPE" for f in findings):
        interest_base += total_tax_charged
    elif fatal_findings:
        interest_base += itc_disallowed

    if interest_base > 0:
        interest_exposure = round(interest_base * ANNUAL_INTEREST_RATE * (AUDIT_PERIOD_DAYS / 365.0), 2)
        provisions.add("CGST Act s.50(1)")
        breakdown.append({
            "category": "Statutory Interest Exposure (180 days @ 18% p.a.)",
            "amount_inr": interest_exposure,
            "statutory_ref": "CGST Act s.50(1)",
            "reason": "Statutory interest at 18% per annum on unpaid tax or wrongly availed ITC.",
        })
    else:
        interest_exposure = 0.0

    # 5. Statutory Penalty under Section 122(1) / Section 125
    if fatal_findings or rate_shortfall_total > 0:
        # Section 122(1): ₹10,000 or 100% of tax evaded / wrongly availed, whichever is higher
        base_tax = max(tax_shortfall, itc_disallowed)
        penalty_risk = round(max(10_000.0, base_tax), 2)
        provisions.add("CGST Act s.122(1)")
        breakdown.append({
            "category": "Statutory Penalty Risk",
            "amount_inr": penalty_risk,
            "statutory_ref": "CGST Act s.122(1)",
            "reason": "Statutory penalty for incorrect invoicing, wrong tax head, or ineligible credit claim.",
        })
    elif findings:
        # Minor procedural errors (missing Rule 46 field, unequal CGST/SGST, etc.)
        penalty_risk = 10_000.0
        provisions.add("CGST Act s.125")
        breakdown.append({
            "category": "General Invoicing Penalty",
            "amount_inr": penalty_risk,
            "statutory_ref": "CGST Act s.125",
            "reason": "General penalty for procedural contravention of invoicing rules.",
        })

    total_exposure = round(itc_disallowed + tax_shortfall + interest_exposure + penalty_risk, 2)

    return {
        "status": "ASSESSED",
        "total_exposure_inr": total_exposure,
        "itc_disallowed_inr": round(itc_disallowed, 2),
        "tax_shortfall_inr": round(tax_shortfall, 2),
        "interest_exposure_inr": round(interest_exposure, 2),
        "penalty_risk_inr": round(penalty_risk, 2),
        "breakdown": breakdown,
        "provisions_invoked": sorted(list(provisions)),
        "notes": f"Total estimated statutory exposure: ₹{total_exposure:,.2f} across {len(provisions)} provisions.",
    }
