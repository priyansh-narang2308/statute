"""Plain-language explanations for engine codes (engine 0.2.0). Source of truth: docs/RULES.md.

Each entry: (title, what it means, what to do). Text explains the engine's existing rule_ref;
it never adds a legal claim the engine does not make.
"""
from __future__ import annotations

from gst_audit.states import STATES
from .penalties import calculate_financial_exposure

FINDINGS = {
    "R46_MISSING_SUPPLIER_DETAILS": ("Supplier details incomplete",
        "The supplier's name, address or GSTIN is not printed. Rule 46(a) requires all three.",
        "Reissue the invoice with the supplier's full name, address and GSTIN."),
    "R46_MISSING_RECIPIENT_DETAILS": ("Recipient details incomplete",
        "The buyer's name, address or GSTIN is not printed. Rule 46(d) requires them for a registered recipient.",
        "Ask the supplier to add the buyer's name, address and GSTIN."),
    "R46_MISSING_INVOICE_NUMBER": ("No invoice number",
        "Rule 46(b) requires a consecutive serial number on every tax invoice.",
        "Get a corrected invoice with a serial number."),
    "R46_INVOICE_NO_INVALID": ("Invoice number format not allowed",
        "Rule 46(b) allows at most 16 characters, using only letters, digits, hyphen (-) and slash (/).",
        "The supplier should renumber within the allowed format."),
    "R46_MISSING_DATE": ("No invoice date",
        "Rule 46(c) requires the date of issue.", "Get a corrected invoice with its date of issue."),
    "R46_MISSING_RCM_FLAG": ("Reverse-charge statement missing",
        "Rule 46(p) requires the invoice to say whether tax is payable on reverse charge.",
        "Ask for a corrected invoice stating 'Reverse charge: Yes/No'."),
    "R46_MISSING_LINES": ("No goods lines",
        "Rule 46(h) requires a description of the goods; no item lines were found.",
        "Check the invoice text is complete."),
    "R46_MISSING_HSN": ("HSN code missing on a line",
        "Rule 46(g) requires the HSN code of the goods.", "Ask the supplier to add the HSN code for this item."),
    "R46_MISSING_DESCRIPTION": ("Item description missing",
        "Rule 46(h) requires a description of the goods.", "Ask the supplier to describe the item."),
    "R46_MISSING_QTY_UNIT": ("Quantity or unit missing",
        "Rule 46(i) requires the quantity, with its unit, for goods.", "Ask the supplier to add quantity and unit."),
    "R46_MISSING_TAXABLE_VALUE": ("Taxable value missing",
        "Rule 46(k) requires the taxable value of each line.", "Ask for the taxable value per line."),
    "R46_MISSING_RATE": ("Tax rate missing",
        "Rule 46(l) requires the rate of tax (CGST/SGST or IGST) on each line.", "Ask for the tax rate per line."),
    "R46_MISSING_TAX_AMOUNT": ("Tax amount missing",
        "Rule 46(m) requires the amount of tax charged on each line.", "Ask for the tax amount per line."),
    "R46_MISSING_TOTAL_VALUE": ("Invoice total missing",
        "Rule 46(j) requires the total value of the supply.", "Ask for the grand total."),
    "R46_MISSING_POS_INTERSTATE": ("Place of supply missing (inter-State)",
        "Rule 46(n) requires the place of supply, with the State name, on an inter-State invoice.",
        "Ask the supplier to print the place of supply."),
    "GSTIN_STRUCTURE_INVALID": ("GSTIN has the wrong format",
        "A GSTIN is 15 characters: 2-digit state code, 10-character PAN, entity number, 'Z', check character.",
        "Verify the GSTIN on the GST portal before claiming input tax credit."),
    "GSTIN_CHECKSUM_INVALID": ("GSTIN check digit is wrong",
        "The last character of a GSTIN is a check digit; this one does not match. Usually a typo or a fake GSTIN.",
        "Verify the GSTIN on the GST portal before claiming input tax credit."),
    "GSTIN_STATE_MISMATCH": ("State code disagrees with GSTIN",
        "The printed state code differs from the first two digits of the GSTIN.",
        "Confirm which state is correct; it decides CGST+SGST vs IGST."),
    "LINE_ARITHMETIC_ERROR": ("Line amount does not add up",
        "Quantity × unit price − discount does not equal the printed taxable value (tolerance ₹1).",
        "Recompute the line and ask for a corrected invoice."),
    "TAX_AMOUNT_ERROR": ("Tax amount is wrong",
        "Taxable value × rate does not equal the printed tax amount (tolerance ₹1).",
        "Recompute the tax and ask for a corrected invoice."),
    "TOTAL_ARITHMETIC_ERROR": ("Totals do not add up",
        "The column totals or the grand total do not match the sum of the lines.",
        "Recompute the totals and ask for a corrected invoice."),
    "ROUND_OFF_EXCESSIVE": ("Round-off larger than ₹1",
        "A round-off above one rupee is unusual and worth a second look.", "Check how the total was rounded."),
    "AMOUNT_IN_WORDS_INCONSISTENT": ("Amount in words differs from figures",
        "The total written in words does not match the figure. Not a Rule 46 particular; consistency only.",
        "Check which amount is correct."),
    "WRONG_TAX_TYPE": ("Wrong type of GST charged",
        "IGST applies when supplier and place of supply are in different States (IGST Act s.7); CGST+SGST when the same (s.8). This invoice charges the other one.",
        "The supplier must reissue with the correct tax type; tax paid under the wrong head is not simply adjustable."),
    "CGST_SGST_UNEQUAL": ("CGST and SGST rates differ",
        "On an intra-State supply, CGST and SGST are notified as equal halves of the total rate.",
        "Ask for a corrected invoice with equal CGST and SGST rates."),
    "POS_DECLARED_MISMATCH": ("Printed place of supply looks wrong",
        "The place of supply printed differs from the one IGST Act s.10(1) gives for this delivery.",
        "Check where the goods were delivered; the place of supply decides the tax type."),
    "RATE_MISMATCH_FOR_HSN_AND_DATE": ("Wrong GST rate for this item",
        "The rate charged differs from the notified rate for this HSN on the time-of-supply date (cited notification row).",
        "Ask the supplier to reissue at the notified rate."),
}

REVIEW = {
    "HSN_NOT_IN_VERIFIED_TABLE": "This HSN is not in the verified rate table yet, so its rate was not checked.",
    "HSN_GUARD_FACT_MISSING": "The rate for this HSN depends on a product detail the invoice does not state.",
    "RATE_VERSION_UNVERIFIED": "The rate on this date comes from a notification not yet verified against the official text.",
    "RATE_TRANSITION_FACTS_MISSING": "The GST rate changed around this date. Deciding old vs new rate (CGST s.14) needs the supply or payment dates, which are not printed.",
    "BANK_CREDIT_PROVISO_UNRESOLVED": "Payment was credited close to the rate change; the s.14 bank-credit proviso needs a bank-holiday calendar this tool does not have.",
    "TAXABLE_VALUE_COMPONENTS_UNSUPPORTED": "Extra charges (freight, packing, etc.) are added; whether they belong in taxable value (s.15) is not decided here.",
    "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION": "Goods are dispatched from a different State than the supplier's registration; place of supply needs a human check.",
    "UTGST_RATES_NOT_VERIFIED": "This is a Union Territory supply (CGST+UTGST); UTGST rates are not verified yet.",
    "PLACE_OF_SUPPLY_UNDETERMINED": "The place of supply cannot be worked out from what is printed.",
    "SUPPLIER_LOCATION_UNDETERMINED": "The supplier's State cannot be determined (missing, or the GSTIN and printed state disagree).",
    "NON_FICTIONAL_GSTIN_IN_FICTIONAL_MODE": "A real-looking GSTIN appeared while synthetic-data mode is on.",
    "EXTRACTION_INVALID": "The reader could not turn this invoice text into structured data.",
}

OUT_OF_SCOPE = {
    "REVERSE_CHARGE_YES": "Tax is payable on reverse charge. This tool checks forward-charge invoices only.",
    "SEZ": "Supply to or from a Special Economic Zone. Not covered.",
    "EXPORT": "Export invoice. Not covered.",
    "IMPORT": "Import. Not covered.",
    "E_INVOICE_IRN": "E-invoice with an IRN. The IRN/QR rules are not covered.",
    "SERVICES_PRESENT": "Contains services (SAC 99xx). Only goods are covered.",
    "DOC_TYPE_BILL_OF_SUPPLY": "Bill of supply, not a tax invoice. Not covered.",
    "DOC_TYPE_CREDIT_NOTE": "Credit note, not a tax invoice. Not covered.",
    "DOC_TYPE_DEBIT_NOTE": "Debit note, not a tax invoice. Not covered.",
    "DOC_TYPE_OTHER": "Not a tax invoice. Not covered.",
}

ASSUMPTIONS = {
    "DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS": "No separate ship-to address, so delivery is assumed at the buyer's address.",
    "UNSTATED_DATES_ASSUMED_WITHIN_60_DAYS_OF_INVOICE": "Dates not printed are assumed to fall within 60 days of the invoice date.",
}

UNASSESSED = {
    "r46(b)_uniqueness_within_FY": "Whether the invoice number is unique in the financial year",
    "r46(e)(f)_unregistered_recipient_particulars": "Particulars for unregistered buyers",
    "r46(q)_signature_or_digital_signature": "Signature or digital signature",
    "r46(r)_QR_code_with_IRN": "QR code with IRN",
    "r46(s)_e_invoice_declaration": "E-invoice declaration",
    "r46_proviso_HSN_digit_count_by_turnover": "Required HSN digit count by turnover",
    "s15_taxable_value_inclusions_other_than_line_discounts": "Taxable-value inclusions other than line discounts (s.15)",
}

VERDICTS = {
    "PASS_CHECKED_SUBSET": ("No issues found in the checks performed",
                            "Only the checks listed below were run. This is not a compliance certificate."),
    "ISSUES_FOUND": ("Issues found", "At least one error against the GST rules or invoice arithmetic."),
    "NEEDS_REVIEW": ("Needs a human review", "The tool found no error but could not decide everything. It never guesses."),
    "OUT_OF_SCOPE": ("Outside what this tool checks", "This kind of invoice is not covered, so no checks were run."),
}

TAX_TYPES = {"INTRA_CGST_SGST": "Intra-State: CGST + SGST", "INTRA_CGST_UTGST": "Intra-UT: CGST + UTGST",
             "INTER_IGST": "Inter-State: IGST", "UNDETERMINED": "Not determined"}


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def money_impact(finding: dict, extraction: dict) -> float | None:
    """Rupee difference implied by a rate finding (expected − charged) × taxable value. None if not computable."""
    if finding["code"] != "RATE_MISMATCH_FOR_HSN_AND_DATE" or finding.get("line_index") is None:
        return None
    lines = extraction.get("lines") or []
    i = finding["line_index"]
    exp, got = _f(finding.get("expected")), _f(finding.get("found"))
    if i >= len(lines) or exp is None or got is None:
        return None
    tv = _f(lines[i].get("taxable_value"))
    return None if tv is None else round((exp - got) * tv / 100, 2)


def explain(audit: dict, extraction: dict) -> dict:
    findings = []
    for f in audit.get("findings", []):
        title, meaning, action = FINDINGS.get(f["code"], (f["code"], "", ""))
        findings.append({**f, "title": title, "meaning": meaning, "action": action,
                         "impact_inr": money_impact(f, extraction)})
    impacts = [f["impact_inr"] for f in findings if f["impact_inr"] is not None]
    pos = audit.get("place_of_supply") or {}
    v_title, v_note = VERDICTS[audit["verdict"]]
    return {
        "verdict_title": v_title, "verdict_note": v_note,
        "tax_type": TAX_TYPES.get(audit.get("tax_type"), audit.get("tax_type")),
        "place_of_supply": (f"{STATES.get(pos.get('state_code'), pos.get('state_code'))} ({pos.get('state_code')})"
                            if pos.get("state_code") else None),
        "findings": findings,
        "rate_impact_inr": round(sum(impacts), 2) if impacts else None,
        "needs_review": [{"code": r, "text": REVIEW.get(r, r)} for r in audit.get("needs_review_reasons", [])],
        "out_of_scope": [{"code": r, "text": OUT_OF_SCOPE.get(r, r)} for r in audit.get("out_of_scope_reasons", [])],
        "assumptions": [{"code": a, "text": ASSUMPTIONS.get(a, a)} for a in audit.get("assumptions", [])],
        "not_checked": [UNASSESSED.get(u, u) for u in audit.get("unassessed_particulars", [])],
        "penalties": calculate_financial_exposure(audit, extraction),
    }
