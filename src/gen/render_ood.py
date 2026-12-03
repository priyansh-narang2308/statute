"""Eight invoice text layouts that never appear in train, dev or hidden splits (layout-transfer stress test).

They carry exactly the facts that render.render() shows, so the generator's labels stay valid; only wording,
field order, tables and number/date styles change. Layout ids start with "O" (never used by render.py).
The layouts are modelled loosely on common Indian invoice shapes (marketplace, ERP grid, e-invoice print,
services letter, ERP export, two-column, bilingual, telecom-style bill). All data is synthetic.
"""
from __future__ import annotations

import random
from datetime import date

from .render import STATE_NAMES, inr


def _d(iso, style):
    if not iso:
        return ""
    d = date.fromisoformat(iso)
    return [d.strftime("%d-%m-%Y"), d.strftime("%d %b %Y"), d.strftime("%b %d, %Y"), d.strftime("%d/%m/%y"),
            d.strftime("%d.%m.%Y")][style]


def _st(code):
    return f"{STATE_NAMES.get(code, '')} ({code})" if code else ""


def _pct(r):
    return "" if r is None else f"{r:g}%"


def _taxes(ln, m):
    if ln["cgst_rate"] is not None:
        return [("CGST", ln["cgst_rate"], m(ln["cgst_amount"])), ("SGST", ln["sgst_rate"], m(ln["sgst_amount"]))]
    return [("IGST", ln["igst_rate"], m(ln["igst_amount"]))]


def _title(f, default):
    return {"BILL_OF_SUPPLY": "BILL OF SUPPLY", "CREDIT_NOTE": "CREDIT NOTE"}.get(f["doc_type"], default)


def _banners(f, rng):
    out = []
    if "SEZ" in f["scope_flags"]:
        out.append("Supply to SEZ unit for authorised operations under LUT, without payment of integrated tax")
    if "EXPORT" in f["scope_flags"]:
        out.append("Export of goods under LUT/Bond without payment of IGST. Country of destination: UAE")
    if "E_INVOICE_IRN" in f["scope_flags"]:
        out.append("IRN : " + "".join(rng.choice("0123456789abcdef") for _ in range(64)))
        out.append("Ack No. : 1123" + str(rng.randint(10**10, 10**11)))
    return out


def _payments(f, ds, a, b):
    inv = f["invoice"]
    seg = []
    if inv["payment_book_date"]:
        seg.append(f"{a} {_d(inv['payment_book_date'], ds)}")
    if inv["payment_bank_credit_date"]:
        seg.append(f"{b} {_d(inv['payment_bank_credit_date'], ds)}")
    return seg


def render_ood(f: dict, rng: random.Random, hidden: bool = False) -> tuple[str, str]:
    from .generator import words_inr
    lay = rng.randrange(8)
    ds = rng.randrange(5)
    indian = rng.random() < 0.7

    def m(x):
        return inr(x, indian)

    inv, s, rc, t = f["invoice"], f["supplier"], f["recipient"], f["totals"]
    intra = any(ln["cgst_rate"] is not None for ln in f["lines"])
    words = words_inr(int(round(t["amount_in_words_value"])))
    rcm = None if inv["reverse_charge"] is None else ("Yes" if inv["reverse_charge"] else "No")
    pos = inv["declared_place_of_supply_state_code"]
    disp = f["movement"].get("dispatch_state_code")
    num = inv["number"] or ""
    o: list[str] = []

    def party_lines(p, gst_lbl="GSTIN"):
        r = [p["name"], p["address"]]
        if p.get("gstin"):
            r.append(f"{gst_lbl}: {p['gstin']}")
        r.append(f"State: {_st(p['state_code'])}")
        return r

    if lay == 0:  # marketplace-style
        o += [_title(f, "Tax Invoice/Bill of Supply/Cash Memo"), "(Original for Recipient)", *_banners(f, rng), "",
              "Sold By :", *party_lines(s, "GST Registration No"), ""]
        o += ["Billing Address :", *party_lines(rc, "GST Registration No")]
        if f.get("ship_to"):
            o += ["", "Shipping Address :", *party_lines(f["ship_to"], "GST Registration No")]
        o += ["", f"Order Number: OD{rng.randint(10**8, 10**9)}    Invoice Number : {num}",
              f"Invoice Date : {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"Order/Supply Date : {_d(inv['supply_date'], ds)}")
        if disp:
            o.append(f"Ship-from State : {_st(disp)}")
        if pos:
            o.append(f"Place of supply : {_st(pos)}")
        if rcm:
            o.append(f"Whether tax is payable under reverse charge - {rcm}")
        o += ["", "Sl. | Description | Unit Price | Discount | Qty | Net Amount | Tax Rate | Tax Type | Tax Amount"]
        for i, ln in enumerate(f["lines"], 1):
            for k, (typ, rate, amt) in enumerate(_taxes(ln, m)):
                if k == 0:
                    o.append(f"{i} | {ln['description']} HSN:{ln['hsn'] or ''} | ₹{m(ln['unit_price'])} | {m(ln['discount']) or '0.00'}"
                             f" | {ln['qty']:g} {ln['unit']} | ₹{m(ln['taxable_value'])} | {_pct(rate)} | {typ} | ₹{amt}")
                else:
                    o.append(f"  |  |  |  |  |  | {_pct(rate)} | {typ} | ₹{amt}")
        for ch in f["other_charges"]:
            o.append(f"  | {ch['label']} |  |  |  | ₹{m(ch['amount'])} |  |  |")
        o += ["", f"Total taxable : ₹{m(t['taxable_total'])}"]
        o += ([f"Total CGST : ₹{m(t['cgst_total'])}", f"Total SGST : ₹{m(t['sgst_total'])}"] if intra
              else [f"Total IGST : ₹{m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"Round off : ₹{m(t['round_off'])}")
        o += [f"TOTAL: ₹{m(t['grand_total'])}", f"Amount in Words: {words}"]
        o += _payments(f, ds, "Payment recorded:", "Payment credited to bank:")
        o += [f"For {s['name']}:", "Authorized Signatory"]

    elif lay == 1:  # ERP grid with HSN summary
        o += ["=" * 72, f"{s['name'].upper():^72}", f"{s['address']:^72}",
              f"{('GSTIN/UIN: ' + s['gstin']) if s.get('gstin') else '':^72}", f"State Name : {_st(s['state_code'])}",
              "=" * 72, f"{_title(f, 'TAX INVOICE'):^72}", *_banners(f, rng), "-" * 72,
              f"Invoice No. | {num:<22}| Dated | {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"Date & Time of Supply | {_d(inv['supply_date'], ds)}")
        if disp:
            o.append(f"Despatched through/from | {_st(disp)}")
        if pos:
            o.append(f"Place of Supply | {_st(pos)}")
        if rcm:
            o.append(f"Reverse Charge | {rcm}")
        o += ["-" * 72, "Buyer (Bill to)", *party_lines(rc, "GSTIN/UIN")]
        if f.get("ship_to"):
            o += ["Consignee (Ship to)", *party_lines(f["ship_to"], "GSTIN/UIN")]
        o += ["-" * 72, "| Sl | Description of Goods | HSN/SAC | Quantity | Rate | per | Disc. | Amount |"]
        for i, ln in enumerate(f["lines"], 1):
            o.append(f"| {i} | {ln['description']} | {ln['hsn'] or ''} | {ln['qty']:g} {ln['unit']} | {m(ln['unit_price'])} | {ln['unit']}"
                     f" | {m(ln['discount'])} | {m(ln['taxable_value'])} |")
        for ch in f["other_charges"]:
            o.append(f"|   | {ch['label']} |  |  |  |  |  | {m(ch['amount'])} |")
        o += ["-" * 72, "HSN/SAC | Taxable Value | " + ("Central Tax Rate | Amount | State Tax Rate | Amount" if intra else "Integrated Tax Rate | Amount")]
        for ln in f["lines"]:
            tx = " | ".join(f"{_pct(r)} | {a}" for _, r, a in _taxes(ln, m))
            o.append(f"{ln['hsn'] or ''} | {m(ln['taxable_value'])} | {tx}")
        tx_tot = f"{m(t['cgst_total'])} | {m(t['sgst_total'])}" if intra else m(t["igst_total"])
        o.append(f"Total | {m(t['taxable_total'])} | {tx_tot}")
        if t.get("round_off"):
            o.append(f"ROUND OFF {m(t['round_off'])}")
        o += [f"Total Invoice Amount  ₹ {m(t['grand_total'])}", f"Amount Chargeable (in words): INR {words}"]
        o += _payments(f, ds, "Receipt booked on", "Bank realisation on")
        o += ["Declaration: We declare that this invoice shows the actual price of the goods described.",
              f"for {s['name']}", "Authorised Signatory"]

    elif lay == 2:  # e-invoice print (sectioned)
        # no "e-Invoice" wording unless the invoice really carries an IRN (the label depends on it)
        o += [_title(f, "TAX INVOICE"), *_banners(f, rng), "", "1. Document Details", f"   Document No : {num}", f"   Document Date : {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"   Supply Date : {_d(inv['supply_date'], ds)}")
        o += ["", "2. Transaction Details", f"   Supply Type Code : B2B   Reverse Charge : {rcm or '-'}"]
        if pos:
            o.append(f"   Place of Supply : {_st(pos)}")
        if disp:
            o.append(f"   Dispatch From State : {_st(disp)}")
        o += ["", "3. Party Details", "   Supplier :", *("     " + x for x in party_lines(s)), "   Recipient :",
              *("     " + x for x in party_lines(rc))]
        if f.get("ship_to"):
            o += ["   Ship To :", *("     " + x for x in party_lines(f["ship_to"]))]
        o += ["", "4. Details of Goods / Services",
              "   SlNo  Item Description  HSN Code  Quantity  Unit  Unit Price(Rs)  Discount(Rs)  Taxable Amount(Rs)  Tax Rate  Tax Amt"]
        for i, ln in enumerate(f["lines"], 1):
            tx = " + ".join(f"{typ} {_pct(r)}" for typ, r, _ in _taxes(ln, m))
            ta = " + ".join(a for _, _, a in _taxes(ln, m))
            o.append(f"   {i}  {ln['description']}  {ln['hsn'] or ''}  {ln['qty']:g}  {ln['unit']}  {m(ln['unit_price'])}"
                     f"  {m(ln['discount']) or '0'}  {m(ln['taxable_value'])}  {tx}  {ta}")
        o += ["", "5. Value Details"]
        hdr = "   Tax'ble Amt | " + ("CGST Amt | SGST Amt" if intra else "IGST Amt") + " | Other Charges | Round off | Total Inv. Amt"
        oc = sum(ch["amount"] for ch in f["other_charges"]) if f["other_charges"] else 0
        tx = f"{m(t['cgst_total'])} | {m(t['sgst_total'])}" if intra else m(t["igst_total"])
        o += [hdr, f"   {m(t['taxable_total'])} | {tx} | {m(oc)} | {m(t.get('round_off') or 0)} | {m(t['grand_total'])}"]
        for ch in f["other_charges"]:
            o.append(f"   (Other charge: {ch['label']} {m(ch['amount'])})")
        o.append(f"   Value in words: {words}")
        o += ["   " + x for x in _payments(f, ds, "Payment (books):", "Payment (bank credit):")]
        o.append(f"Digitally signed for {s['name']}")

    elif lay == 3:  # professional services letter style
        o += [s["name"], s["address"], *([f"GSTIN {s['gstin']}"] if s.get("gstin") else []), _st(s["state_code"]), "",
              _title(f, "TAX INVOICE"), *_banners(f, rng), f"Ref: {num}" if num else "Ref:",
              f"Date: {_d(inv['issue_date'], ds)}", "", "To,", f"M/s {rc['name']}", rc["address"]]
        if rc.get("gstin"):
            o.append(f"GSTIN {rc['gstin']}")
        o.append(f"State {_st(rc['state_code'])}")
        if f.get("ship_to"):
            o += ["Services/goods delivered at:", *party_lines(f["ship_to"])]
        o.append("")
        if inv["supply_date"]:
            o.append(f"Period / date of supply: {_d(inv['supply_date'], ds)}")
        if pos:
            o.append(f"Place of supply: {_st(pos)}")
        if disp:
            o.append(f"Dispatched from: {_st(disp)}")
        if rcm:
            o.append(f"Tax payable on reverse charge: {rcm}")
        o.append("Being charges towards the following:")
        for i, ln in enumerate(f["lines"], 1):
            tx = ", ".join(f"{typ} @ {_pct(r)} = Rs {a}" for typ, r, a in _taxes(ln, m))
            dsc = f", less discount Rs {m(ln['discount'])}" if ln.get("discount") else ""
            o.append(f"  ({chr(96 + i)}) {ln['description']} (HSN/SAC {ln['hsn'] or ''}), {ln['qty']:g} {ln['unit']} @ Rs {m(ln['unit_price'])}"
                     f"{dsc}; value Rs {m(ln['taxable_value'])}; {tx}")
        for ch in f["other_charges"]:
            o.append(f"  Add {ch['label']}: Rs {m(ch['amount'])}")
        o += ["", f"Total value before tax: Rs {m(t['taxable_total'])}"]
        o += ([f"Total CGST: Rs {m(t['cgst_total'])}; Total SGST: Rs {m(t['sgst_total'])}"] if intra
              else [f"Total IGST: Rs {m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"Rounded off by Rs {m(t['round_off'])}")
        o += [f"Net amount payable: Rs {m(t['grand_total'])}", f"(Rupees {words})"]
        o += _payments(f, ds, "Received in our books on", "and credited to our bank on")
        o += ["", "Thanking you,", f"For {s['name']}", "Partner / Authorised Signatory"]

    elif lay == 4:  # ERP key=value export
        o += [f"DOC_TYPE={_title(f, 'TAX INVOICE')}", *("NOTE=" + b for b in _banners(f, rng)),
              f"DOC_NO={num}", f"DOC_DATE={_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"SUPPLY_DATE={_d(inv['supply_date'], ds)}")
        o += [f"SELLER_NAME={s['name']}", f"SELLER_ADDR={s['address']}", f"SELLER_GSTIN={s.get('gstin') or ''}",
              f"SELLER_STATE={_st(s['state_code'])}", f"BUYER_NAME={rc['name']}", f"BUYER_ADDR={rc['address']}",
              f"BUYER_GSTIN={rc.get('gstin') or ''}", f"BUYER_STATE={_st(rc['state_code'])}"]
        if f.get("ship_to"):
            st = f["ship_to"]
            o += [f"SHIPTO_NAME={st['name']}", f"SHIPTO_ADDR={st['address']}", f"SHIPTO_GSTIN={st.get('gstin') or ''}",
                  f"SHIPTO_STATE={_st(st['state_code'])}"]
        if disp:
            o.append(f"DISPATCH_STATE={_st(disp)}")
        if pos:
            o.append(f"POS={_st(pos)}")
        if rcm:
            o.append(f"RCM={rcm.upper()[0]}")
        for i, ln in enumerate(f["lines"], 1):
            o.append(f"ITEM{i}=desc:{ln['description']};hsn:{ln['hsn'] or ''};qty:{ln['qty']:g};uom:{ln['unit']};"
                     f"rate:{m(ln['unit_price'])};disc:{m(ln['discount']) or '0'};taxable:{m(ln['taxable_value'])};"
                     + ";".join(f"{typ.lower()}_rate:{_pct(r)};{typ.lower()}_amt:{a}" for typ, r, a in _taxes(ln, m)))
        for k, ch in enumerate(f["other_charges"], 1):
            o.append(f"OTHER_CHARGE{k}={ch['label']}:{m(ch['amount'])}")
        o.append(f"TOT_TAXABLE={m(t['taxable_total'])}")
        o += ([f"TOT_CGST={m(t['cgst_total'])}", f"TOT_SGST={m(t['sgst_total'])}"] if intra else [f"TOT_IGST={m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"ROUND_OFF={m(t['round_off'])}")
        o += [f"TOT_INV_VALUE={m(t['grand_total'])}", f"AMT_WORDS={words}"]
        if inv["payment_book_date"]:
            o.append(f"PAYMENT_BOOK_DATE={_d(inv['payment_book_date'], ds)}")
        if inv["payment_bank_credit_date"]:
            o.append(f"PAYMENT_BANK_DATE={_d(inv['payment_bank_credit_date'], ds)}")
        o.append(f"SIGNED_BY=Authorised signatory, {s['name']}")

    elif lay == 5:  # two-column header
        left = [f"{_title(f, 'TAX INVOICE')}", f"No: {num}", f"Date: {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            left.append(f"Supply: {_d(inv['supply_date'], ds)}")
        if pos:
            left.append(f"PoS: {_st(pos)}")
        if disp:
            left.append(f"Ship from: {_st(disp)}")
        if rcm:
            left.append(f"RCM: {rcm}")
        right = ["SELLER", *party_lines(s)]
        for a, b in zip(left + [""] * (len(right) - len(left)), right + [""] * (len(left) - len(right))):
            o.append(f"{a:<38}{b}")
        o += _banners(f, rng)
        o += ["", f"{'BILL TO':<38}{'SHIP TO' if f.get('ship_to') else ''}"]
        bl = party_lines(rc)
        sl = party_lines(f["ship_to"]) if f.get("ship_to") else []
        for a, b in zip(bl + [""] * (len(sl) - len(bl)), sl + [""] * (len(bl) - len(sl))):
            o.append(f"{a:<38}{b}")
        o += ["", "#   ITEM / HSN                         QTY        RATE      DISC     TAXABLE   TAX"]
        for i, ln in enumerate(f["lines"], 1):
            tx = " ".join(f"{typ}@{_pct(r)}={a}" for typ, r, a in _taxes(ln, m))
            o.append(f"{i:<4}{(ln['description'][:24] + ' / ' + (ln['hsn'] or '')):<35}{ln['qty']:g} {ln['unit']:<7}"
                     f"{m(ln['unit_price']):>10}{m(ln['discount']) or '-':>9}{m(ln['taxable_value']):>12}   {tx}")
            if len(ln["description"]) > 24:
                o.append(f"    ({ln['description']})")
        for ch in f["other_charges"]:
            o.append(f"    + {ch['label']}{m(ch['amount']):>50}")
        o += ["", f"{'Taxable':>60} {m(t['taxable_total'])}"]
        o += ([f"{'CGST':>60} {m(t['cgst_total'])}", f"{'SGST':>60} {m(t['sgst_total'])}"] if intra
              else [f"{'IGST':>60} {m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"{'Round-off':>60} {m(t['round_off'])}")
        o += [f"{'AMOUNT DUE':>60} {m(t['grand_total'])}", f"In words: {words}"]
        o += _payments(f, ds, "Paid (as per books):", "Bank credit:")
        o.append(f"Authorised signatory for {s['name']}")

    elif lay == 6:  # bilingual Devanagari
        o += [f"{_title(f, 'कर बीजक / TAX INVOICE')}", *_banners(f, rng),
              f"विक्रेता / Seller: {s['name']}", f"पता / Address: {s['address']}"]
        if s.get("gstin"):
            o.append(f"जीएसटीआईएन / GSTIN: {s['gstin']}")
        o += [f"राज्य / State: {_st(s['state_code'])}", "",
              f"बीजक संख्या / Invoice No.: {num}", f"दिनांक / Date: {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"आपूर्ति तिथि / Supply date: {_d(inv['supply_date'], ds)}")
        if pos:
            o.append(f"आपूर्ति का स्थान / Place of supply: {_st(pos)}")
        if disp:
            o.append(f"प्रेषण राज्य / Dispatch state: {_st(disp)}")
        if rcm:
            o.append(f"रिवर्स चार्ज / Reverse charge: {rcm}")
        o += ["", f"क्रेता / Buyer: {rc['name']}", f"पता / Address: {rc['address']}"]
        if rc.get("gstin"):
            o.append(f"जीएसटीआईएन / GSTIN: {rc['gstin']}")
        o.append(f"राज्य / State: {_st(rc['state_code'])}")
        if f.get("ship_to"):
            st = f["ship_to"]
            o += [f"माल भेजने का पता / Ship to: {st['name']}, {st['address']}",
                  *([f"जीएसटीआईएन / GSTIN: {st['gstin']}"] if st.get("gstin") else []), f"राज्य / State: {_st(st['state_code'])}"]
        o.append("")
        for i, ln in enumerate(f["lines"], 1):
            o.append(f"{i}) {ln['description']} — एचएसएन/HSN {ln['hsn'] or ''} — मात्रा/Qty {ln['qty']:g} {ln['unit']} — दर/Rate {m(ln['unit_price'])}"
                     + (f" — छूट/Disc {m(ln['discount'])}" if ln.get("discount") else ""))
            o.append(f"   कर योग्य मूल्य/Taxable {m(ln['taxable_value'])} — "
                     + " — ".join(f"{typ} {_pct(r)} {a}" for typ, r, a in _taxes(ln, m)))
        for ch in f["other_charges"]:
            o.append(f"   अन्य शुल्क/Other: {ch['label']} {m(ch['amount'])}")
        o += ["", f"कुल कर योग्य मूल्य / Total taxable: {m(t['taxable_total'])}"]
        o += ([f"कुल CGST: {m(t['cgst_total'])}   कुल SGST: {m(t['sgst_total'])}"] if intra else [f"कुल IGST: {m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"पूर्णांकन / Round off: {m(t['round_off'])}")
        o += [f"कुल देय राशि / Total payable: ₹ {m(t['grand_total'])}", f"शब्दों में / In words: {words}"]
        o += _payments(f, ds, "भुगतान प्राप्त (बही) / Payment booked:", "बैंक में जमा / Bank credit:")
        o.append(f"कृते / For {s['name']} — अधिकृत हस्ताक्षरकर्ता / Authorised Signatory")

    else:  # statement / bill-summary style
        o += [f"{s['name']} — {_title(f, 'TAX INVOICE')}", *_banners(f, rng), s["address"]]
        if s.get("gstin"):
            o.append(f"Our GSTIN: {s['gstin']} | {_st(s['state_code'])}")
        else:
            o.append(f"Our state: {_st(s['state_code'])}")
        o += ["", "BILL SUMMARY", f"  Bill number ............ {num}", f"  Bill date .............. {_d(inv['issue_date'], ds)}"]
        if inv["supply_date"]:
            o.append(f"  Service/supply date .... {_d(inv['supply_date'], ds)}")
        if pos:
            o.append(f"  Place of supply ........ {_st(pos)}")
        if disp:
            o.append(f"  Supplied from .......... {_st(disp)}")
        if rcm:
            o.append(f"  Reverse charge ......... {rcm}")
        o += ["", "CUSTOMER DETAILS", f"  {rc['name']}", f"  {rc['address']}"]
        if rc.get("gstin"):
            o.append(f"  Customer GSTIN: {rc['gstin']}")
        o.append(f"  {_st(rc['state_code'])}")
        if f.get("ship_to"):
            o += ["  Installation / delivery address:", *("  " + x for x in party_lines(f["ship_to"]))]
        o += ["", "CHARGES"]
        for ln in f["lines"]:
            o.append(f"  {ln['description']} [HSN/SAC {ln['hsn'] or ''}]")
            o.append(f"      {ln['qty']:g} {ln['unit']} x {m(ln['unit_price'])}" + (f" - discount {m(ln['discount'])}" if ln.get("discount") else "")
                     + f" = {m(ln['taxable_value'])}")
            for typ, r, a in _taxes(ln, m):
                o.append(f"      {typ} @ {_pct(r)} ...... {a}")
        for ch in f["other_charges"]:
            o.append(f"  {ch['label']} ...... {m(ch['amount'])}")
        o += ["", "AMOUNT", f"  Taxable charges ........ {m(t['taxable_total'])}"]
        o += ([f"  CGST ................... {m(t['cgst_total'])}", f"  SGST ................... {m(t['sgst_total'])}"] if intra
              else [f"  IGST ................... {m(t['igst_total'])}"])
        if t.get("round_off"):
            o.append(f"  Adjustment (rounding) .. {m(t['round_off'])}")
        o += [f"  TOTAL AMOUNT DUE ....... ₹{m(t['grand_total'])}", f"  ({words})"]
        o += ["  " + x for x in _payments(f, ds, "Payment posted:", "Bank credit:")]
        o.append(f"This is a computer generated bill of {s['name']}.")

    return f"O{lay}d{ds}", "\n".join(o)
