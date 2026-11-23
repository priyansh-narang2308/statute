"""Text templates. A template = (label set, header layout, line format, totals format, date format).

Label set "R" and line format "R" are RESERVED for the hidden test (never in train/dev).
"""
from __future__ import annotations

import random
from datetime import date

LABELS = {
    "E": dict(title="TAX INVOICE", inv="Invoice No", date="Invoice Date", supply="Date of Supply", gstin="GSTIN",
              bill="Bill To", ship="Ship To", pos="Place of Supply", rcm="Reverse Charge", total="Grand Total",
              words="Amount in words", taxable="Taxable Value", pay="Payment received", bank="credited to bank on",
              disp="Dispatch From"),
    "T": dict(title="Tax Invoice", inv="Bill No.", date="Dated", supply="Supply Dt", gstin="GSTIN/UIN",
              bill="Buyer (Bill to)", ship="Consignee (Ship to)", pos="State Name / PoS", rcm="Whether tax is payable on reverse charge",
              total="Total", words="Amount Chargeable (in words)", taxable="Taxable", pay="Advance/Payment recd. (books)",
              bank="bank credit", disp="Despatched from"),
    "H": dict(title="TAX INVOICE / कर बीजक", inv="Bill No / बिल सं.", date="Dinank", supply="Maal bheja", gstin="GST No",
              bill="Kharidar", ship="Delivery at", pos="Supply ka State", rcm="RCM", total="Kul Rashi",
              words="Shabdon mein", taxable="Kar yogya mulya", pay="Bhugtan mila (khata)", bank="bank mein jama",
              disp="Maal yahan se"),
    "S": dict(title="INVOICE", inv="Inv#", date="Date", supply="Supply", gstin="GST", bill="To", ship="Deliver To",
              pos="POS", rcm="RCM applicable", total="TOTAL", words="Rs. (words)", taxable="Value", pay="Paid (books)",
              bank="bank credit dt", disp="From WH"),
    "R": dict(title="GST TAX INVOICE (ORIGINAL FOR RECIPIENT)", inv="Document Number", date="Document Date",
              supply="Removal of goods", gstin="Registration No.", bill="Details of Receiver (Billed to)",
              ship="Details of Consignee (Shipped to)", pos="Place of supply (State/Code)", rcm="Tax under RCM (Y/N)",
              total="Invoice Value", words="Invoice value in words", taxable="Assessable Value", pay="Receipt of payment (books)",
              bank="realised in bank", disp="Place of dispatch"),
}
STATE_NAMES = {"27": "Maharashtra", "29": "Karnataka", "33": "Tamil Nadu", "24": "Gujarat", "07": "Delhi",
               "09": "Uttar Pradesh", "36": "Telangana", "19": "West Bengal", "06": "Haryana", "08": "Rajasthan",
               "32": "Kerala", "23": "Madhya Pradesh", "04": "Chandigarh"}


def fmt_date(iso: str | None, style: int) -> str:
    if not iso:
        return ""
    d = date.fromisoformat(iso)
    return [d.strftime("%d/%m/%Y"), d.strftime("%d-%b-%Y"), d.strftime("%d.%m.%y"), d.strftime("%Y-%m-%d"),
            f"{d.day} {d.strftime('%B')} {d.year}"][style]


def inr(x: float | None, indian: bool) -> str:
    if x is None:
        return ""
    neg = x < 0
    x = abs(x)
    whole, frac = f"{x:.2f}".split(".")
    if indian and len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    elif not indian:
        whole = f"{int(whole):,}"
    return ("-" if neg else "") + whole + "." + frac


def _pct(r):
    return "" if r is None else (f"{r:g}%")


def render(f: dict, rng: random.Random, hidden: bool) -> tuple[str, str]:
    labset = "R" if hidden and rng.random() < 0.6 else rng.choice("ETHS")
    linefmt = "R" if hidden and rng.random() < 0.6 else rng.choice("ABCD")
    head = rng.choice("123")
    tot = rng.choice("xyz")
    dstyle = rng.randrange(5)
    indian = rng.random() < 0.7
    L = LABELS[labset]
    inv, s, rc = f["invoice"], f["supplier"], f["recipient"]
    out = []

    def party(lbl, p):
        rows = [f"{lbl}: {p['name']}", f"  {p['address']}"]
        if p.get("gstin"):
            rows.append(f"  {L['gstin']}: {p['gstin']}")
        rows.append(f"  State: {STATE_NAMES.get(p['state_code'], '')} ({p['state_code']})" if head != "3" else f"  State Code: {p['state_code']}")
        return rows

    # header
    if f["doc_type"] == "BILL_OF_SUPPLY":
        title = "BILL OF SUPPLY"
    elif f["doc_type"] == "CREDIT_NOTE":
        title = "CREDIT NOTE"
    else:
        title = L["title"]
    sup_block = [s["name"], s["address"], f"{L['gstin']}: {s['gstin']}" if s.get("gstin") else ""]
    if head == "1":
        out += [title.center(60), *sup_block]
    elif head == "2":
        out += [f"{s['name']}  |  {L['gstin']}: {s.get('gstin') or ''}", s["address"], "-" * 50, title]
    else:
        out += [title, "From: " + " / ".join(x for x in sup_block if x)]
    if "SEZ" in f["scope_flags"]:
        out.append("SUPPLY MEANT FOR SUPPLY TO SEZ UNIT FOR AUTHORISED OPERATIONS UNDER LETTER OF UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX")
    if "EXPORT" in f["scope_flags"]:
        out.append("SUPPLY MEANT FOR EXPORT UNDER BOND OR LETTER OF UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX  | Country of destination: UAE")
    if "E_INVOICE_IRN" in f["scope_flags"]:
        out.append("IRN: " + "".join(rng.choice("0123456789abcdef") for _ in range(64)) + "   Ack No: 1123" + str(rng.randint(10**10, 10**11)))
    out.append(f"{L['inv']}: {inv['number'] or ''}".rstrip() if inv["number"] else f"{L['inv']}:")
    out.append(f"{L['date']}: {fmt_date(inv['issue_date'], dstyle)}")
    if inv["supply_date"]:
        out.append(f"{L['supply']}: {fmt_date(inv['supply_date'], dstyle)}")
    if f["movement"].get("dispatch_state_code"):
        out.append(f"{L['disp']}: Warehouse, {STATE_NAMES.get(f['movement']['dispatch_state_code'], '')} ({f['movement']['dispatch_state_code']})")
    if inv["declared_place_of_supply_state_code"]:
        c = inv["declared_place_of_supply_state_code"]
        out.append(f"{L['pos']}: {STATE_NAMES.get(c, '')} ({c})")
    if inv["reverse_charge"] is not None:
        out.append(f"{L['rcm']}: {'Yes' if inv['reverse_charge'] else 'No'}")
    out.append("")
    out += party(L["bill"], rc)
    if f.get("ship_to"):
        out += party(L["ship"], f["ship_to"])
    out.append("")

    # lines
    intra = any(ln["cgst_rate"] is not None for ln in f["lines"])
    for i, ln in enumerate(f["lines"], 1):
        tax = (f"CGST {_pct(ln['cgst_rate'])} {inr(ln['cgst_amount'], indian)}  SGST {_pct(ln['sgst_rate'])} {inr(ln['sgst_amount'], indian)}"
               if ln["cgst_rate"] is not None else f"IGST {_pct(ln['igst_rate'])} {inr(ln['igst_amount'], indian)}")
        disc = f" less disc {inr(ln['discount'], indian)}" if ln.get("discount") else ""
        hsn = ln["hsn"] or ""
        if linefmt == "A":
            out.append(f"{i}. {ln['description']} | HSN {hsn} | {ln['qty']:g} {ln['unit']} x {inr(ln['unit_price'], indian)}{disc} | {L['taxable']} {inr(ln['taxable_value'], indian)} | {tax}")
        elif linefmt == "B":
            out.append(f"{i:<3}{ln['description'][:38]:<40}{hsn:<8}{ln['qty']:>6g} {ln['unit']:<5}{inr(ln['unit_price'], indian):>12}{inr(ln['taxable_value'], indian):>14}")
            out.append(f"     {disc.strip()}  {tax}".rstrip())
        elif linefmt == "C":
            out.append(f"{ln['description']}, {hsn}, {ln['qty']:g}, {ln['unit']}, {inr(ln['unit_price'], indian)}, {inr(ln['discount'], indian) or '0'}, {inr(ln['taxable_value'], indian)}, {tax}")
        elif linefmt == "D":
            out += [f"Item {i}: {ln['description']}", f"   HSN/SAC: {hsn}   Qty: {ln['qty']:g} {ln['unit']}   Rate: {inr(ln['unit_price'], indian)}{disc}",
                    f"   {L['taxable']}: {inr(ln['taxable_value'], indian)}   {tax}"]
        else:  # R (reserved)
            out += [f"[{i}] {hsn} :: {ln['description']}", f"    quantity={ln['qty']:g}/{ln['unit']} ; unit rate={inr(ln['unit_price'], indian)} ; discount={inr(ln['discount'], indian) or 'nil'}",
                    f"    {L['taxable']}={inr(ln['taxable_value'], indian)} ; {tax.replace('  ', ' ; ')}"]
    for ch in f["other_charges"]:
        out.append(f"Add: {ch['label']} {inr(ch['amount'], indian)}")
    out.append("")

    t = f["totals"]
    if tot == "x":
        out.append(f"{L['taxable']}: {inr(t['taxable_total'], indian)}")
        if intra:
            out.append(f"CGST: {inr(t['cgst_total'], indian)}   SGST: {inr(t['sgst_total'], indian)}")
        else:
            out.append(f"IGST: {inr(t['igst_total'], indian)}")
        if t.get("round_off"):
            out.append(f"Round off: {inr(t['round_off'], indian)}")
        out.append(f"{L['total']}: Rs. {inr(t['grand_total'], indian)}")
    elif tot == "y":
        taxes = (f"CGST {inr(t['cgst_total'], indian)} + SGST {inr(t['sgst_total'], indian)}" if intra else f"IGST {inr(t['igst_total'], indian)}")
        out.append(f"{inr(t['taxable_total'], indian)} + {taxes}{' + R/O ' + inr(t['round_off'], indian) if t.get('round_off') else ''} = {L['total']} ₹{inr(t['grand_total'], indian)}")
    else:
        out += [f"Sub-total ({L['taxable']}) ........ {inr(t['taxable_total'], indian)}",
                *( [f"Central Tax ........ {inr(t['cgst_total'], indian)}", f"State Tax .......... {inr(t['sgst_total'], indian)}"] if intra else [f"Integrated Tax ..... {inr(t['igst_total'], indian)}"]),
                *( [f"Rounding ........... {inr(t['round_off'], indian)}"] if t.get("round_off") else []),
                f"{L['total']} ........ INR {inr(t['grand_total'], indian)}"]
    from .generator import words_inr  # local import to avoid cycle at module load
    out.append(f"{L['words']}: {words_inr(int(round(t['amount_in_words_value'])))}")
    if inv["payment_book_date"] or inv["payment_bank_credit_date"]:
        seg = []
        if inv["payment_book_date"]:
            seg.append(f"{L['pay']}: {fmt_date(inv['payment_book_date'], dstyle)}")
        if inv["payment_bank_credit_date"]:
            seg.append(f"{L['bank']}: {fmt_date(inv['payment_bank_credit_date'], dstyle)}")
        out.append("; ".join(seg))
    out.append("For " + s["name"] + "    Authorised Signatory")
    return f"{labset}{head}{linefmt}{tot}d{dstyle}", "\n".join(out)
