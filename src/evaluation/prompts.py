"""Prompts for the Stage-0 LLM arms. Frozen once Stage 0 starts (hash recorded in run manifest).

A1 untuned end-to-end : bare task + output vocabulary only.
A2 prompt-engineered  : A1 + rules summary, verified rate rows, procedure, one worked example.
A3 hybrid extraction  : model fills extraction.v2; the deterministic engine does all legal reasoning.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FINDING_CODES = ["LINE_ARITHMETIC_ERROR", "TAX_AMOUNT_ERROR", "TOTAL_ARITHMETIC_ERROR", "ROUND_OFF_EXCESSIVE",
                 "AMOUNT_IN_WORDS_INCONSISTENT", "WRONG_TAX_TYPE", "CGST_SGST_UNEQUAL", "RATE_MISMATCH_FOR_HSN_AND_DATE",
                 "GSTIN_CHECKSUM_INVALID", "GSTIN_STRUCTURE_INVALID", "GSTIN_STATE_MISMATCH", "POS_DECLARED_MISMATCH",
                 "R46_MISSING_SUPPLIER_DETAILS", "R46_MISSING_RECIPIENT_DETAILS", "R46_MISSING_INVOICE_NUMBER",
                 "R46_INVOICE_NO_INVALID", "R46_MISSING_DATE", "R46_MISSING_RCM_FLAG", "R46_MISSING_HSN",
                 "R46_MISSING_DESCRIPTION", "R46_MISSING_QTY_UNIT", "R46_MISSING_TAXABLE_VALUE", "R46_MISSING_RATE",
                 "R46_MISSING_TAX_AMOUNT", "R46_MISSING_TOTAL_VALUE", "R46_MISSING_POS_INTERSTATE", "R46_MISSING_LINES"]
REVIEW_CODES = ["HSN_NOT_IN_VERIFIED_TABLE", "HSN_GUARD_FACT_MISSING", "TAXABLE_VALUE_COMPONENTS_UNSUPPORTED",
                "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION", "UTGST_RATES_NOT_VERIFIED", "RATE_TRANSITION_FACTS_MISSING",
                "BANK_CREDIT_PROVISO_UNRESOLVED", "RATE_VERSION_UNVERIFIED", "PLACE_OF_SUPPLY_UNDETERMINED",
                "SUPPLIER_LOCATION_UNDETERMINED"]
OOS_CODES = ["REVERSE_CHARGE_YES", "SEZ", "EXPORT", "IMPORT", "E_INVOICE_IRN", "SERVICES_PRESENT",
             "DOC_TYPE_BILL_OF_SUPPLY", "DOC_TYPE_CREDIT_NOTE"]
VERDICTS = ["PASS_CHECKED_SUBSET", "ISSUES_FOUND", "NEEDS_REVIEW", "OUT_OF_SCOPE"]

AUDIT_SHAPE = ('{"verdict": one of ' + json.dumps(VERDICTS) +
               ', "findings": [{"code": "<finding code>", "line_index": <0-based line number or null>}], '
               '"needs_review_reasons": ["<review code>"], "out_of_scope_reasons": ["<scope code>"]}')

A1_SYSTEM = (
    "You audit Indian GST tax invoices for goods. Read the invoice text and report problems.\n"
    f"Allowed finding codes: {', '.join(FINDING_CODES)}.\n"
    f"Allowed needs-review codes: {', '.join(REVIEW_CODES)}.\n"
    f"Allowed out-of-scope codes: {', '.join(OOS_CODES)}.\n"
    f"Return ONLY JSON of this shape: {AUDIT_SHAPE}")


def _rate_rows() -> str:
    rows = []
    with open(ROOT / "rules" / "rate_table.csv") as f:
        for r in csv.DictReader(f):
            if r["status"] != "LIVE":
                continue
            guard = f" [{r['guard']}]" if r["guard"] else ""
            rows.append(f"HSN {r['hsn_prefix']}{guard}: CGST {r['cgst_rate']}% + SGST {r['sgst_rate']}% or IGST {r['igst_rate']}%, "
                        f"valid {r['valid_from']} to {r['valid_to'] or 'open'}")
    return "\n".join(rows)


A2_RULES = """Procedure (apply in order):
1. OUT_OF_SCOPE if any of: reverse charge = Yes; SEZ supply; export/import; IRN (e-invoice) printed; any service line (SAC 99xx);
   document is a Bill of Supply or Credit Note. Then verdict OUT_OF_SCOPE and nothing else.
2. Rule 46 particulars. Missing invoice number -> R46_MISSING_INVOICE_NUMBER; number longer than 16 chars or with characters other
   than letters, digits, '/' and '-' -> R46_INVOICE_NO_INVALID; missing reverse-charge statement -> R46_MISSING_RCM_FLAG; line without
   HSN -> R46_MISSING_HSN (with line_index); inter-State invoice without place of supply -> R46_MISSING_POS_INTERSTATE.
3. GSTIN: 15 chars = 2-digit state code + 10-char PAN + entity digit + 'Z' + check char. Wrong shape -> GSTIN_STRUCTURE_INVALID;
   wrong check character -> GSTIN_CHECKSUM_INVALID.
4. Place of supply (goods): supplier State = first two digits of supplier GSTIN. If a separate ship-to party is printed, place of
   supply = the BILL-TO party's State (IGST Act s.10(1)(b)); otherwise the delivery State (recipient). Same State -> CGST+SGST,
   different -> IGST. Wrong kind of tax -> WRONG_TAX_TYPE (every line). Declared place of supply different from computed ->
   POS_DECLARED_MISMATCH. Chandigarh/other UTs without legislature -> NEEDS_REVIEW UTGST_RATES_NOT_VERIFIED.
   Goods dispatched from a State other than the supplier's registration State -> NEEDS_REVIEW DISPATCH_STATE_DIFFERS_FROM_REGISTRATION.
5. Arithmetic (tolerance Rs 1): qty x unit price - discount = taxable value else LINE_ARITHMETIC_ERROR; taxable x rate = tax amount
   else TAX_AMOUNT_ERROR; sum of taxable + taxes + round-off = grand total else TOTAL_ARITHMETIC_ERROR; CGST and SGST on a line must
   be equal else CGST_SGST_UNEQUAL; amount in words must equal grand total else AMOUNT_IN_WORDS_INCONSISTENT.
6. Rates: only the verified rows below may be used. HSN not listed -> NEEDS_REVIEW HSN_NOT_IN_VERIFIED_TABLE. A charged rate that
   differs from the row valid on the time-of-supply date -> RATE_MISMATCH_FOR_HSN_AND_DATE (line_index).
   Time of supply when the rate changes (CGST Act s.14): use the two of {supply date, invoice date, payment date} that fall on the
   same side of the change date; payment date = earlier of books entry and bank credit, but a bank credit more than 4 working days
   after the change counts as the bank date. If a needed date is missing -> NEEDS_REVIEW RATE_TRANSITION_FACTS_MISSING.
   Dates before 2025-09-22 -> NEEDS_REVIEW RATE_VERSION_UNVERIFIED. Freight/packing added to the bill -> NEEDS_REVIEW
   TAXABLE_VALUE_COMPONENTS_UNSUPPORTED.
7. Verdict: OUT_OF_SCOPE > ISSUES_FOUND (any finding) > NEEDS_REVIEW (any review reason) > PASS_CHECKED_SUBSET.
Verified rate rows:
"""

A2_EXAMPLE = """Example input (abridged):
Invoice No: KV/12  Date: 05/01/2026  Place of Supply: Karnataka (29)  Reverse Charge: No
Supplier GSTIN 27...  Bill To GSTIN 29...
1. Brass Ball Valve | HSN 8481 | 10 NOS x 500.00 | Taxable 5,000.00 | CGST 9% 450.00 SGST 9% 450.00
Taxable 5,000.00  CGST 450.00 SGST 450.00  Grand Total Rs. 5,900.00
Example output:
{"verdict": "ISSUES_FOUND", "findings": [{"code": "WRONG_TAX_TYPE", "line_index": 0}], "needs_review_reasons": [], "out_of_scope_reasons": []}
"""

A2_SYSTEM = A1_SYSTEM + "\n\n" + A2_RULES + _rate_rows() + "\n\n" + A2_EXAMPLE

EXTRACT_TEMPLATE = {
    "schema_version": "extraction.v2",
    "doc_type": "TAX_INVOICE | BILL_OF_SUPPLY | CREDIT_NOTE | OTHER",
    "scope_flags": ["any of SERVICES_PRESENT, EXPORT, IMPORT, SEZ, E_INVOICE_IRN (only if printed)"],
    "supplier": {"name": None, "address": None, "gstin": None, "state_code": "2-digit"},
    "recipient": {"name": "bill-to party", "address": None, "gstin": None, "state_code": "2-digit"},
    "ship_to": "null, or a party object if a separate ship-to/consignee is printed",
    "movement": {"goods_movement": None, "dispatch_state_code": "2-digit if a dispatch-from place is printed else null"},
    "invoice": {"number": None, "issue_date": "YYYY-MM-DD", "supply_date": "YYYY-MM-DD or null",
                "payment_book_date": "YYYY-MM-DD or null", "payment_bank_credit_date": "YYYY-MM-DD or null",
                "declared_place_of_supply_state_code": "2-digit or null", "reverse_charge": "true/false/null"},
    "lines": [{"description": None, "hsn": None, "qty": 0, "unit": None, "unit_price": 0, "discount": None,
               "taxable_value": 0, "cgst_rate": None, "cgst_amount": None, "sgst_rate": None, "sgst_amount": None,
               "utgst_rate": None, "utgst_amount": None, "igst_rate": None, "igst_amount": None}],
    "other_charges": [{"label": "e.g. Freight", "amount": 0}],
    "totals": {"taxable_total": None, "cgst_total": None, "sgst_total": None, "utgst_total": None, "igst_total": None,
               "round_off": None, "grand_total": None, "amount_in_words_value": "the amount written in words, as a number"},
    "missing_facts": ["any of SUPPLIER_GSTIN, RECIPIENT_GSTIN, INVOICE_NUMBER, ISSUE_DATE, SUPPLY_DATE, PAYMENT_DATE, HSN, "
                      "TAX_RATE, REVERSE_CHARGE_FLAG, PLACE_OF_SUPPLY that are NOT printed"],
    "ambiguities": [],
}

A3_SYSTEM = (
    "You extract fields from Indian GST invoice text into JSON. Copy values exactly as printed; do not compute, correct or "
    "judge anything. Use null for anything not printed. Numbers as plain numbers without commas (1,24,156.00 -> 124156.0). "
    "Rates as percent numbers (9% -> 9). Dates as YYYY-MM-DD. State codes are the 2-digit numbers printed in brackets or "
    "the first two digits of the GSTIN. Keep invoice lines in printed order.\n"
    "Return ONLY JSON with exactly these keys:\n" + json.dumps(EXTRACT_TEMPLATE))


def prompt_hash() -> str:
    return hashlib.sha256((A1_SYSTEM + A2_SYSTEM + A3_SYSTEM).encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------------------------
# A3 v2 (added after Stage-0 run 1 diagnosis; tuned ONLY on data/prompt_dev, never on dev).
# Run-1 failure: placeholder hints in EXTRACT_TEMPLATE were copied into outputs (scope flags,
# dispatch state, UTGST fields), producing false OUT_OF_SCOPE / NEEDS_REVIEW verdicts.
_EX_ID = "inv_pr3030000004"  # prompt_dev example (disjoint from dev and hidden_test)


def _example():
    t = (ROOT / "data" / "prompt_dev" / "texts" / f"{_EX_ID}.txt")
    c = (ROOT / "data" / "prompt_dev" / "clean" / f"{_EX_ID}.json")
    if not t.exists():
        return ""
    return "EXAMPLE INVOICE:\n" + t.read_text() + "\nEXAMPLE OUTPUT:\n" + json.dumps(json.loads(c.read_text()))


_A3V2_RULES = (
    "You copy fields from an Indian GST invoice into JSON. Copy exactly what is printed. Never compute, correct, "
    "or invent. If something is not printed, use null (or [] for lists).\n"
    "Field rules:\n"
    "- Numbers: plain JSON numbers without commas or currency (1,24,156.00 -> 124156.0). Rates: 9% -> 9.\n"
    "- Dates: YYYY-MM-DD. State codes: the 2-digit number, e.g. 'Gujarat (24)' -> \"24\". GSTIN: 15 characters as printed.\n"
    "- supplier = the seller at the top. recipient = the bill-to / buyer / Kharidar / To party. ship_to = null unless a "
    "separate Ship To / Consignee / Delivery at / Deliver To party is printed.\n"
    "- scope_flags = [] unless the invoice literally prints: an SEZ banner -> \"SEZ\"; an export banner -> \"EXPORT\"; "
    "an 'IRN:' line -> \"E_INVOICE_IRN\"; a line with SAC/HSN starting 99 -> \"SERVICES_PRESENT\". Usually [].\n"
    "- movement.dispatch_state_code = null unless a 'Dispatch From' / 'Despatched from' / 'Maal yahan se' / 'From WH' line is printed. "
    "movement.goods_movement = null.\n"
    "- reverse_charge: JSON true/false from the RCM / Reverse Charge line; null if no such line.\n"
    "- Each invoice line: copy CGST/SGST or IGST rate and amount exactly as printed on that line; utgst_* = null unless 'UTGST' is printed. "
    "discount only if 'less disc' or a discount column value is printed.\n"
    "- other_charges = [] unless lines starting 'Add:' are printed.\n"
    "- totals: copy the printed totals; amount_in_words_value = the number written in words (Two Thousand Five Hundred "
    "Forty Eight -> 2548).\n"
    "- missing_facts: list INVOICE_NUMBER / REVERSE_CHARGE_FLAG / HSN / PLACE_OF_SUPPLY only if not printed; ambiguities = [].\n")

A3V2_SYSTEM = _A3V2_RULES + "Return ONLY the JSON object, with exactly the keys of the example output.\n\n" + _example()

# Fine-tuning prompt (SFT / arm A4): the A3v2 field rules without the in-prompt example (~2k tokens
# shorter). The output structure is learned from the training targets. A4 must be evaluated with
# exactly this prompt.
SFT_SYSTEM = _A3V2_RULES + "Return ONLY the extraction.v2 JSON object."


def prompt_hash_v2() -> str:
    return hashlib.sha256(A3V2_SYSTEM.encode()).hexdigest()[:12]


def prompt_hash_sft() -> str:
    return hashlib.sha256(SFT_SYSTEM.encode()).hexdigest()[:12]
