"""A0: rules-only (regex/heuristic) extractor. No ML. Produces extraction.v2 from invoice text.

Written against the label vocabularies of the train/dev templates (E/T/H/S, line formats A-D)
as a strong-but-honest baseline. It has no knowledge of the reserved hidden-test vocabulary.
Unparseable fields are left null (it never guesses).
"""
from __future__ import annotations

import re
from datetime import datetime
from difflib import get_close_matches

GSTIN_RE = re.compile(r"(?<![A-Z0-9])(\d{2}[A-Z0-9]{10,11}Z[0-9A-Z])(?![A-Z0-9])")
MONEY = r"-?\d[\d,]*\.\d{2}"
UNITS = r"(?:NOS|BAG|TIN|KGS|COIL|MTR|JOB|LTR|PCS|SET)"
DATE_PAT = r"(\d{2}/\d{2}/\d{4}|\d{2}-[A-Z][a-z]{2}-\d{4}|\d{2}\.\d{2}\.\d{2}|\d{4}-\d{2}-\d{2}|\d{1,2} [A-Z][a-z]+ \d{4})"
BOILER = ("Bank:", "Terms:", "Subject to", "Thank you", "Declaration:")

LBL = {
    "inv": ["Invoice No", "Bill No.", "Bill No / बिल सं.", "Inv#"],
    "date": ["Invoice Date", "Dated", "Dinank", "Date"],
    "supply": ["Date of Supply", "Supply Dt", "Maal bheja", "Supply"],
    "pos": ["Place of Supply", "State Name / PoS", "Supply ka State", "POS"],
    "rcm": ["Reverse Charge", "Whether tax is payable on reverse charge", "RCM applicable", "RCM"],
    "bill": ["Bill To", "Buyer (Bill to)", "Kharidar", "To"],
    "ship": ["Ship To", "Consignee (Ship to)", "Delivery at", "Deliver To"],
    "pay": ["Payment received", "Advance/Payment recd. (books)", "Bhugtan mila (khata)", "Paid (books)"],
    "bank": ["credited to bank on", "bank credit", "bank mein jama", "bank credit dt"],
    "disp": ["Dispatch From", "Despatched from", "Maal yahan se", "From WH"],
    "taxable": ["Taxable Value", "Taxable", "Kar yogya mulya", "Value"],
}


_OCR = {"o": "[o0]", "O": "[O0]", "l": "[l1I]", "I": "[Il1]", "S": "[S5]", "s": "[s5]", "B": "[B8]", "e": "[ec]"}


def fz(label: str) -> str:
    """OCR-tolerant regex for a printed label (inverse of the common confusables)."""
    out = []
    for ch in label:
        out.append(_OCR.get(ch, re.escape(ch)))
    return "".join(out).replace("r" + "n", "(?:rn|m)")


def _alt(key):
    return "(?:" + "|".join(fz(x) for x in sorted(LBL[key], key=len, reverse=True)) + ")"


def num(s):
    if s is None:
        return None
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def parse_date(s):
    if not s:
        return None
    for fmt in ("%d/%m/%Y", "%d-%b-%Y", "%d.%m.%y", "%Y-%m-%d", "%d %B %Y"):
        try:
            return datetime.strptime(s.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    return None


_W = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                  "fifteen sixteen seventeen eighteen nineteen".split())}
_W.update({w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())})
_SCALE = {"hundred": 100, "thousand": 1000, "lakh": 100000, "lakhs": 100000, "crore": 10**7, "crores": 10**7}


def words_to_int(s):
    total = cur = 0
    seen = False
    vocab = list(_W) + ["hundred"] + list(_SCALE)
    for w in re.findall(r"[a-z0-9]+", s.lower()):
        w = w.translate(str.maketrans("0158", "olsb"))
        if w not in vocab:
            close = get_close_matches(w, vocab, n=1, cutoff=0.75)
            w = close[0] if close else w
        if w in _W:
            cur += _W[w]
            seen = True
        elif w == "hundred":
            cur *= 100
        elif w in _SCALE:
            total += cur * _SCALE[w]
            cur = 0
    return total + cur if seen else None


def _after(label_key, flat, value_pat):
    m = re.search(_alt(label_key) + r"\s*:\s*" + value_pat, flat)
    return m.group(1) if m else None


def _party_from_lines(lines, label_key):
    pat = re.compile(r"^" + _alt(label_key) + r"\s*:\s*(.+)$")
    for i, ln in enumerate(lines):
        m = pat.match(ln)
        if not m:
            continue
        block = [l for l in lines[i + 1:i + 6] if l and not l.startswith(BOILER)]
        addr = block[0] if block else None
        g = None
        state = None
        for l in block[:4]:
            if g is None and GSTIN_RE.search(l):
                g = GSTIN_RE.search(l).group(1)
            sm = re.search(fz("State") + r"(?: " + fz("Code") + r")?:\s*(?:[A-Za-z ]*\()?(\d{2})\)?", l)
            if sm and state is None:
                state = sm.group(1)
                break
        return {"name": m.group(1).strip(), "address": addr, "gstin": g, "state_code": state}, i
    return None, None


def extract(text: str) -> dict:
    lines = [ln.strip() for ln in text.split("\n")]
    flat = re.sub(r"\s+", " ", " ".join(lines))

    doc = "BILL_OF_SUPPLY" if "BILL OF SUPPLY" in flat else "CREDIT_NOTE" if "CREDIT NOTE" in flat else "TAX_INVOICE"
    flags = []
    if "SEZ UNIT" in flat:
        flags.append("SEZ")
    if "SUPPLY MEANT FOR EXPORT" in flat:
        flags.append("EXPORT")
    if re.search(r"\bIRN:", flat):
        flags.append("E_INVOICE_IRN")

    recipient, bill_idx = _party_from_lines(lines, "bill")
    ship_to, _ = _party_from_lines(lines, "ship")
    head = lines[:bill_idx] if bill_idx is not None else lines[:8]
    head_flat = " ".join(head)
    g = GSTIN_RE.search(head_flat)
    supplier = {"name": None, "address": None, "gstin": g.group(1) if g else None, "state_code": None}
    m = re.search(fz("From") + r": ([^/]+?) / ([^/]+?)(?: / |$)", head_flat)
    if m:
        supplier["name"], supplier["address"] = m.group(1).strip(), m.group(2).strip()
    else:
        cand = [l for l in head if l and not l.startswith(BOILER) and not re.search(r"INVOICE|^-+$|बीजक", l, re.I)]
        if cand:
            supplier["name"] = re.split(r"\s+\|\s+", cand[0])[0].strip()
            supplier["address"] = cand[1] if len(cand) > 1 and not GSTIN_RE.search(cand[1]) else None
    if supplier["gstin"]:
        supplier["state_code"] = supplier["gstin"][:2]
    if recipient is None:
        recipient = {"name": None, "address": None, "gstin": None, "state_code": None}

    inv_no = _after("inv", flat, r"([A-Za-z0-9/\-#_.]+)")
    if inv_no and re.fullmatch(_alt("date").replace("(?:", "(?:") + ".*", inv_no):
        inv_no = None
    issue = parse_date(_after("date", flat, DATE_PAT))
    supply = parse_date(_after("supply", flat, DATE_PAT))
    book = parse_date(_after("pay", flat, DATE_PAT))
    bank = parse_date(_after("bank", flat, DATE_PAT))
    pos = _after("pos", flat, r"[A-Za-z ]*\((\d{2})\)")
    rcm = _after("rcm", flat, r"(Yes|No)\b")
    disp = _after("disp", flat, r"[A-Za-z, ]*\((\d{2})\)")

    # ---------------- line items: segment flat text by per-line tax clauses
    tax_re = re.compile(r"CGST (\d+(?:\.\d+)?)% (" + MONEY + r")\s+SGST (\d+(?:\.\d+)?)% (" + MONEY + r")|IGST (\d+(?:\.\d+)?)% (" + MONEY + r")")
    start = 0
    for sm in re.finditer(fz("State") + r"(?: " + fz("Code") + r")?:\s*(?:[A-Za-z ]*\()?\d{2}\)?", flat):
        start = sm.end()
    out_lines = []
    prev = start
    for mt in tax_re.finditer(flat, start):
        ctx = flat[prev:mt.start()].strip(" ,|")
        prev = mt.end()
        for b in BOILER:
            ctx = re.sub(re.escape(b) + r".*?(?=(?:\d+[.)]?\s|Item \d+:|$))", "", ctx) if b in ctx else ctx
        qm = re.search(r"(?:(\d{4,8})\s*,?\s*(?:\|\s*)?(?:Qty:\s*)?)?(\d+(?:\.\d+)?)\s*,?\s*(" + UNITS + r")\b", ctx)
        hsn = None
        hm = re.search(r"HSN(?:/SAC)?:?\s*(\d{4,8})\b", ctx)
        if hm:
            hsn = hm.group(1)
        elif qm and qm.group(1):
            hsn = qm.group(1)
        desc_end = min([x for x in (ctx.find(" | "), ctx.find(", "), ctx.find("HSN"),
                                    (ctx.find(hsn) if hsn else -1), (qm.start() if qm else -1)) if x > 0] or [len(ctx)])
        desc = re.sub(r"^(?:Item \d+:|\d+[.)]?)\s*", "", ctx[:desc_end]).strip(" ,|") or None
        tail = ctx[qm.end():] if qm else ctx
        disc = re.search(r"less disc (" + MONEY + ")", tail)
        tvm = re.search(_alt("taxable") + r"\s*:?\s*(" + MONEY + ")", tail)
        monies = [num(x) for x in re.findall(MONEY, re.sub(r"less disc " + MONEY, " ", tail))]
        d = {"description": desc, "hsn": hsn, "qty": float(qm.group(2)) if qm else None, "unit": qm.group(3) if qm else None,
             "unit_price": monies[0] if monies else None,
             "discount": num(disc.group(1)) if disc else (monies[1] if len(monies) == 3 and monies[1] else None),
             "taxable_value": num(tvm.group(1)) if tvm else (monies[-1] if len(monies) >= 2 else None),
             "cgst_rate": None, "cgst_amount": None, "sgst_rate": None, "sgst_amount": None,
             "utgst_rate": None, "utgst_amount": None, "igst_rate": None, "igst_amount": None}
        if mt.group(1):
            d.update(cgst_rate=float(mt.group(1)), cgst_amount=num(mt.group(2)), sgst_rate=float(mt.group(3)), sgst_amount=num(mt.group(4)))
        else:
            d.update(igst_rate=float(mt.group(5)), igst_amount=num(mt.group(6)))
        out_lines.append(d)

    tail = flat[prev:]
    charges = [{"label": m.group(1).strip(), "amount": num(m.group(2))} for m in re.finditer(r"Add: ([A-Za-z &]+?) (" + MONEY + ")", tail)]

    def tfind(p):
        m = re.search(p, tail)
        return num(m.group(1)) if m else None

    taxable_total = tfind(r"Sub-total \([^)]*\) \.+ (" + MONEY + ")") or tfind(_alt("taxable") + r": (" + MONEY + ")") \
        or tfind(r"(?:^|\s)(" + MONEY + r") \+ (?:CGST|IGST)")
    words = re.search(fz("Rupees") + r" (.+?) " + fz("Only"), tail)
    tot = {"taxable_total": taxable_total,
           "cgst_total": tfind(r"(?:CGST:?|Central Tax \.+) (" + MONEY + ")"),
           "sgst_total": tfind(r"(?:SGST:?|State Tax \.+) (" + MONEY + ")"),
           "utgst_total": None,
           "igst_total": tfind(r"(?:IGST:?|Integrated Tax \.+) (" + MONEY + ")"),
           "round_off": tfind(r"(?:Round off:|R/O|Rounding \.+) (" + MONEY + ")"),
           "grand_total": tfind(r"(?:R[s5]\.|₹|INR) ?(" + MONEY + ")"),
           "amount_in_words_value": float(words_to_int(words.group(1))) if words and words_to_int(words.group(1)) is not None else None}

    if any((l["hsn"] or "").startswith("99") for l in out_lines):
        flags.append("SERVICES_PRESENT")
    inter = any(l["igst_rate"] is not None for l in out_lines)
    mf = []
    if not inv_no:
        mf.append("INVOICE_NUMBER")
    if rcm is None:
        mf.append("REVERSE_CHARGE_FLAG")
    if any(not l["hsn"] for l in out_lines):
        mf.append("HSN")
    if inter and not pos:
        mf.append("PLACE_OF_SUPPLY")
    return {"schema_version": "extraction.v2", "doc_type": doc, "scope_flags": flags, "supplier": supplier, "recipient": recipient,
            "ship_to": ship_to, "movement": {"goods_movement": True if ship_to else None, "dispatch_state_code": disp},
            "invoice": {"number": inv_no, "issue_date": issue, "supply_date": supply, "payment_book_date": book,
                        "payment_bank_credit_date": bank, "declared_place_of_supply_state_code": pos,
                        "reverse_charge": None if rcm is None else rcm == "Yes"},
            "lines": out_lines, "other_charges": charges, "totals": tot, "missing_facts": mf, "ambiguities": []}
