"""Statutory Form GST DRC-01A Notice Generator.

Statutory Basis:
- Rule 142(1A) of the Central Goods and Services Tax Rules, 2017.
- Part A: Intimation of tax ascertained under Section 73(5) / Section 74(5) of the CGST Act, 2017.
- CGST Section 16(2): Disallowance of Input Tax Credit on invalid or defective tax invoices.
- CGST Section 50(1): Mandatory interest at 18% per annum on tax unpaid, short-paid, or wrongly availed.
- CGST Section 73: Determination of tax not paid or short-paid.
- CGST Section 122(1) / Section 125: Penalties for incorrect invoicing or procedural contraventions.
"""
from __future__ import annotations

import datetime
import hashlib
from typing import Any


def _get_fy(date_str: str | None) -> str:
    """Computes Indian Financial Year (April 1 to March 31) from date string (YYYY-MM-DD or DD/MM/YYYY)."""
    if not date_str:
        return "2026-27"
    try:
        # Check ISO YYYY-MM-DD
        if "-" in date_str and len(date_str.split("-")[0]) == 4:
            dt = datetime.date.fromisoformat(date_str.split()[0])
        elif "/" in date_str:
            parts = date_str.split("/")
            if len(parts) == 3:
                # Assume DD/MM/YYYY or YYYY/MM/DD
                if len(parts[2]) == 4:
                    dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
                else:
                    dt = datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
        elif "." in date_str:
            parts = date_str.split(".")
            if len(parts) == 3 and len(parts[2]) == 4:
                dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
            else:
                dt = datetime.date(2026, 8, 15)
        else:
            dt = datetime.date(2026, 8, 15)

        year = dt.year
        if dt.month >= 4:
            return f"{year}-{str(year + 1)[-2:]}"
        else:
            return f"{year - 1}-{str(year)[-2:]}"
    except Exception:
        return "2026-27"


def generate_drc01a_notice(audit: dict, extraction: dict, penalties: dict) -> dict:
    """Generates official structured Form GST DRC-01A Part A notice."""
    ext = extraction or {}
    hdr = ext.get("header") or {}
    tot = ext.get("totals") or {}
    pen = penalties or {}
    findings = audit.get("findings") or []
    verdict = audit.get("verdict", "NEEDS_REVIEW")

    inv_num = hdr.get("invoice_number") or "N/A"
    inv_date = hdr.get("invoice_date") or "N/A"
    fy = _get_fy(inv_date)

    # Unique reference hash
    raw_sig = f"{hdr.get('supplier_gstin')}|{hdr.get('recipient_gstin')}|{inv_num}|{inv_date}"
    ref_hash = hashlib.sha256(raw_sig.encode()).hexdigest()[:8].upper()
    ref_no = f"DRC-01A/STATUTE/{fy}/{ref_hash}"
    notice_date = datetime.date.today().strftime("%d-%m-%Y")

    tax_shortfall = float(pen.get("tax_shortfall_inr", 0.0))
    itc_disallowed = float(pen.get("itc_disallowed_inr", 0.0))
    interest = float(pen.get("interest_exposure_inr", 0.0))
    penalty = float(pen.get("penalty_risk_inr", 0.0))
    total_demand = float(pen.get("total_exposure_inr", 0.0))

    pos_state = hdr.get("place_of_supply_state_code")
    supplier_gstin = hdr.get("supplier_gstin") or ""
    supplier_state = supplier_gstin[:2] if len(supplier_gstin) >= 2 else ""

    is_interstate = (pos_state and supplier_state and pos_state != supplier_state)
    act_type = "IGST Act, 2017" if is_interstate else "CGST & SGST Acts, 2017"

    # Split tax into heads
    base_tax = max(tax_shortfall, itc_disallowed)
    if is_interstate:
        tax_table = [
            {
                "sr_no": 1,
                "period": fy,
                "act": "Integrated Goods and Services Tax (IGST)",
                "tax_inr": base_tax,
                "interest_inr": interest,
                "penalty_inr": penalty,
                "total_inr": round(base_tax + interest + penalty, 2),
            }
        ]
    else:
        half_tax = round(base_tax / 2.0, 2)
        half_int = round(interest / 2.0, 2)
        half_pen = round(penalty / 2.0, 2)
        tax_table = [
            {
                "sr_no": 1,
                "period": fy,
                "act": "Central Goods and Services Tax (CGST)",
                "tax_inr": half_tax,
                "interest_inr": half_int,
                "penalty_inr": half_pen,
                "total_inr": round(half_tax + half_int + half_pen, 2),
            },
            {
                "sr_no": 2,
                "period": fy,
                "act": "State / UT Goods and Services Tax (SGST)",
                "tax_inr": half_tax,
                "interest_inr": half_int,
                "penalty_inr": half_pen,
                "total_inr": round(half_tax + half_int + half_pen, 2),
            },
        ]

    # Detailed grounds
    grounds = []
    if itc_disallowed > 0:
        fatal_codes = [f.get("code") for f in findings if f.get("code") in {
            "GSTIN_STRUCTURE_INVALID", "GSTIN_CHECKSUM_INVALID", "R46_MISSING_SUPPLIER_DETAILS",
            "R46_MISSING_INVOICE_NUMBER", "R46_INVOICE_NO_INVALID", "R46_MISSING_DATE", "WRONG_TAX_TYPE"
        }]
        reasons_str = ", ".join(fatal_codes) if fatal_codes else "Defective invoice particulars under Rule 46"
        grounds.append({
            "head": "Disallowance of Input Tax Credit under Section 16(2) of the CGST Act, 2017",
            "statutory_provision": "Section 16(2)(a) read with Rule 36(1) and Rule 46 of the CGST Rules, 2017",
            "amount_inr": itc_disallowed,
            "narration": (
                f"The registered recipient has availed Input Tax Credit against Tax Invoice No. {inv_num} dated {inv_date} "
                f"issued by {hdr.get('supplier_legal_name', 'Supplier')}. Statutory verification revealed procedural and structural defects: "
                f"{reasons_str}. In terms of Section 16(2)(a), no registered person is entitled to the credit of input tax unless "
                f"in possession of a valid tax invoice satisfying all mandatory particulars of Rule 46. Hence, credit of ₹{itc_disallowed:,.2f} "
                f"stands disallowed."
            ),
        })

    if tax_shortfall > 0:
        grounds.append({
            "head": "Determination of Tax Not Paid or Short-Paid under Section 73(1) of the CGST Act, 2017",
            "statutory_provision": "Section 73(1) read with Section 9 and Notified Schedules",
            "amount_inr": tax_shortfall,
            "narration": (
                f"On forensic verification of line items in Invoice No. {inv_num}, tax was billed at a rate lower than "
                f"the statutory rate notified by the Central Government under Section 9 of the CGST Act. The resulting "
                f"tax shortfall amounting to ₹{tax_shortfall:,.2f} is payable along with applicable interest."
            ),
        })

    if interest > 0:
        grounds.append({
            "head": "Mandatory Statutory Interest under Section 50(1) of the CGST Act, 2017",
            "statutory_provision": "Section 50(1) of the CGST Act, 2017 (Notified @ 18% p.a.)",
            "amount_inr": interest,
            "narration": (
                f"In accordance with Section 50(1) read with Notification No. 13/2017-Central Tax, interest at the rate of "
                f"18% per annum is payable on tax unpaid, short-paid, or wrongfully availed, calculated pro-rata from the date "
                f"the tax was due until the date of payment."
            ),
        })

    if penalty > 0:
        grounds.append({
            "head": "Statutory Penalty under Section 122(1) / Section 125 of the CGST Act, 2017",
            "statutory_provision": "Section 122(1)(i) / Section 122(1)(vii) / Section 125 of the CGST Act, 2017",
            "amount_inr": penalty,
            "narration": (
                f"Penalty of ₹{penalty:,.2f} is levied for issuing an incorrect invoice without payment of statutory tax "
                f"or taking / utilizing input tax credit without actual receipt of valid tax invoice under Section 122(1)."
            ),
        })

    return {
        "form": "FORM GST DRC-01A",
        "rule_reference": "See Rule 142(1A)",
        "part": "PART A",
        "title": "Intimation of tax ascertained under Section 73(5) / Section 74(5)",
        "reference_number": ref_no,
        "date_of_intimation": notice_date,
        "financial_year": fy,
        "taxpayer": {
            "legal_name": hdr.get("recipient_legal_name") or "Registered Recipient / Taxable Entity",
            "trade_name": hdr.get("recipient_trade_name") or hdr.get("recipient_legal_name") or "Taxpayer",
            "gstin": hdr.get("recipient_gstin") or "Unspecified",
            "state_code": hdr.get("place_of_supply_state_code") or (hdr.get("recipient_gstin") or "")[:2] or "N/A",
        },
        "supplier": {
            "legal_name": hdr.get("supplier_legal_name") or "Registered Supplier",
            "trade_name": hdr.get("supplier_trade_name") or hdr.get("supplier_legal_name") or "Supplier",
            "gstin": hdr.get("supplier_gstin") or "Unspecified",
        },
        "invoice_details": {
            "invoice_number": inv_num,
            "invoice_date": inv_date,
            "grand_total_inr": float(tot.get("grand_total") or 0.0),
            "taxable_total_inr": float(tot.get("taxable_total") or 0.0),
        },
        "act_governing": act_type,
        "audit_verdict": verdict,
        "findings_count": len(findings),
        "tax_ascertained_table": tax_table,
        "total_demand_inr": total_demand,
        "grounds_of_summary": grounds,
        "provisions_invoked": pen.get("provisions_invoked", []),
        "instructions": (
            "1. You are hereby given an opportunity to pay the amount of tax, interest, and penalty ascertained above through Form GST DRC-03.\n"
            "2. If you do not agree with the tax ascertainment, you may file your written submissions in Part B of Form GST DRC-01A.\n"
            "3. If neither payment is made nor submission filed within 30 days, formal proceedings under Section 73(1) / Section 74(1) shall be initiated."
        ),
    }
