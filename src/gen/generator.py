"""Generator A: fictional GST invoices with controlled defects.

INDEPENDENCE: this module must not import `gst_audit` or `verify`. It has its own GSTIN
checksum, its own rate-table reader and its own expected-label logic, written from the
law notes in docs/RULE_SOURCES.md. Its expected labels go to meta/ only.

Outputs per item (split dir):
  texts/<id>.txt   noisy invoice text (model input)
  clean/<id>.json  printed facts as extraction.v2 (ground truth for extraction; no labels)
  meta/<id>.json   generator metadata incl. injected defects and intended verdict
"""
from __future__ import annotations

import copy
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

from . import render
from .noise import apply_noise

ROOT = Path(__file__).resolve().parents[2]
GEN_VERSION = "gen-0.2.0"

# ----------------------------------------------------------------- identities
_C36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _check(first14: str) -> str:
    s = 0
    for i, ch in enumerate(first14):
        p = _C36.index(ch) * (2 if i % 2 else 1)
        s += p // 36 + p % 36
    return _C36[(36 - s % 36) % 36]


def fictional_gstin(rng: random.Random, state: str) -> str:
    # 4th PAN char fixed to 'Q' = fictional marker (see docs/DATASET.md)
    letters = "ABCDEFGHJKLMNPRSTUVWXYZ"
    pan = rng.choice(letters) + rng.choice(letters) + rng.choice(letters) + "Q" + rng.choice(letters)
    body = f"{state}{pan}{rng.randint(1000, 9999)}{rng.choice(letters)}{rng.choice('123')}Z"
    return body + _check(body)


STATES = {  # code: (name, [cities])
    "27": ("Maharashtra", ["Pune", "Mumbai", "Nagpur", "Nashik"]),
    "29": ("Karnataka", ["Bengaluru", "Mysuru", "Hubballi"]),
    "33": ("Tamil Nadu", ["Chennai", "Coimbatore", "Madurai"]),
    "24": ("Gujarat", ["Ahmedabad", "Surat", "Rajkot", "Vadodara"]),
    "07": ("Delhi", ["New Delhi"]),
    "09": ("Uttar Pradesh", ["Lucknow", "Kanpur", "Noida"]),
    "36": ("Telangana", ["Hyderabad", "Warangal"]),
    "19": ("West Bengal", ["Kolkata", "Howrah"]),
    "06": ("Haryana", ["Gurugram", "Faridabad", "Panipat"]),
    "08": ("Rajasthan", ["Jaipur", "Jodhpur", "Kota"]),
    "32": ("Kerala", ["Kochi", "Thrissur"]),
    "23": ("Madhya Pradesh", ["Indore", "Bhopal"]),
}
RESERVED_STATE_PAIRS = {("27", "29"), ("24", "08"), ("33", "32")}   # hidden-test only (inter-state)
UT_NO_LEG = {"04": ("Chandigarh", ["Chandigarh"])}

FIRM_A = ["Kesar Valley", "Nilgiri", "Sahyadri", "Tapti", "Godavari", "Aravali", "Konkan", "Narmada", "Shivalik",
          "Kaveri", "Malwa", "Deccan", "Vindhya", "Saurashtra", "Chambal", "Banas", "Sabari", "Pench"]
FIRM_B = ["Traders", "Bolt Works", "Hardware Mart", "Industrial Supplies", "Enterprises", "Agencies", "Distributors",
          "Steel Stores", "Pipe House", "Electricals", "Paint Depot", "Building Materials", "Tyre Retreaders", "Valve Co."]
RESERVED_FIRM_B = ["Udyog", "Sales Corporation", "Vyapar Kendra"]          # hidden-test only
STREETS = ["Plot 14, MIDC Phase 2", "Shop 7, Laxmi Road", "Gala 22, Industrial Estate", "No. 41, 3rd Cross",
           "B-9, Sector 5", "Unit 3, Ring Road", "12/4 Station Road", "Survey 88, NH Bypass"]

# HSN items: hsn -> list of (description, unit, price range)
ITEMS = {
    "2523": [("OPC 53 Grade Cement (50 kg bag)", "BAG", (330, 420)), ("PPC Cement 50kg", "BAG", (300, 380))],
    "3208": [("Synthetic Enamel Paint 20 L", "TIN", (2800, 4200)), ("PU Wood Lacquer 4 L", "TIN", (900, 1500))],
    "3917": [("PVC Pipe 2 inch 6 m", "NOS", (380, 650)), ("CPVC Elbow 1 inch", "NOS", (18, 45))],
    "7318": [("MS Hex Bolt M12 x 50", "NOS", (6, 14)), ("SS Washer M10", "KGS", (240, 420)), ("Anchor Fastener 10mm", "NOS", (9, 22))],
    "8481": [("Brass Ball Valve 1 inch", "NOS", (420, 780)), ("Gate Valve CI 2 inch", "NOS", (1400, 2600))],
    "8544": [("Copper Insulated Wire 2.5 sqmm (90 m coil)", "COIL", (2400, 3600)), ("PVC Armoured Cable 4 core", "MTR", (180, 320))],
    "4012T": [("Retreaded Tractor Tyre 13.6-28", "NOS", (9000, 14000)), ("Retreaded tractor rear tyre 16.9-28", "NOS", (11000, 16000))],
    "4012O": [("Retreaded Truck Tyre 10.00-20", "NOS", (6500, 9500)), ("Tyre Flap 20 inch", "NOS", (180, 320))],
}
UNVERIFIED_ITEMS = [("4011", "New Tractor Front Tyre 6.00-16", "NOS", (3200, 4800)),
                    ("9403", "Steel Office Cupboard", "NOS", (7500, 12000)),
                    ("4819", "Corrugated Box 5 ply", "NOS", (28, 60)),
                    ("3923", "HDPE Woven Sack", "NOS", (8, 15))]
SERVICE_LINE = ("9987", "Installation and commissioning service", "JOB", (2500, 6000))

CHANGE_4012 = date(2026, 11, 1)
REGIME = date(2025, 9, 22)


def load_live_rates() -> dict:
    """Independent reader of the shared table (documented common-mode dependency)."""
    rows = {}
    with open(ROOT / "rules" / "rate_table.csv") as f:
        for r in csv.DictReader(f):
            if r["status"] == "LIVE":
                rows[r["row_id"]] = (float(r["cgst_rate"]), float(r["igst_rate"]))
    return rows


RATES = load_live_rates()


def gen_rate(hsn_key: str, on: date) -> tuple[float, float]:
    """(cgst, igst) for the generator's item keys."""
    if hsn_key == "4012T":
        return RATES["R4012-b"] if on >= CHANGE_4012 else RATES["R4012-a"]
    if hsn_key == "4012O":
        return RATES["R4012-c"] if on >= CHANGE_4012 else RATES["R4012-a"]
    return RATES[f"R{hsn_key}-a"]


# ----------------------------------------------------------------- words
_ONES = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
         "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def _two(n):
    return _ONES[n] if n < 20 else (_TENS[n // 10] + (" " + _ONES[n % 10] if n % 10 else ""))


def _three(n):
    h, r = divmod(n, 100)
    return ((_ONES[h] + " Hundred" + (" " if r else "")) if h else "") + (_two(r) if r else "")


def words_inr(n: int) -> str:
    if n == 0:
        return "Rupees Zero Only"
    parts = []
    crore, n = divmod(n, 10_000_000)
    lakh, n = divmod(n, 100_000)
    thou, n = divmod(n, 1000)
    if crore:
        parts.append(_three(crore) + " Crore")
    if lakh:
        parts.append(_two(lakh) + " Lakh")
    if thou:
        parts.append(_two(thou) + " Thousand")
    if n:
        parts.append(_three(n))
    return "Rupees " + " ".join(parts) + " Only"


# ----------------------------------------------------------------- scenario
SCENARIOS = [  # (name, weight)
    ("clean", 30), ("defect1", 25), ("defect2", 10), ("review", 15), ("ambiguous_pos", 5),
    ("oos", 8), ("straddle", 7),
]
DEFECTS = ["LINE_ARITHMETIC_ERROR", "TAX_AMOUNT_ERROR", "TOTAL_ARITHMETIC_ERROR", "WRONG_TAX_TYPE",
           "CGST_SGST_UNEQUAL", "RATE_MISMATCH_FOR_HSN_AND_DATE", "GSTIN_CHECKSUM_INVALID", "GSTIN_STRUCTURE_INVALID",
           "R46_MISSING_HSN", "R46_MISSING_INVOICE_NUMBER", "R46_INVOICE_NO_INVALID", "R46_MISSING_RCM_FLAG",
           "R46_MISSING_POS_INTERSTATE", "POS_DECLARED_MISMATCH", "AMOUNT_IN_WORDS_INCONSISTENT"]
REVIEW_KINDS = ["HSN_NOT_IN_VERIFIED_TABLE", "TAXABLE_VALUE_COMPONENTS_UNSUPPORTED", "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION",
                "UTGST_RATES_NOT_VERIFIED", "RATE_TRANSITION_FACTS_MISSING", "BANK_CREDIT_PROVISO_UNRESOLVED", "RATE_VERSION_UNVERIFIED"]
OOS_KINDS = ["REVERSE_CHARGE_YES", "SEZ", "EXPORT", "E_INVOICE_IRN", "SERVICES_PRESENT", "DOC_TYPE_BILL_OF_SUPPLY", "DOC_TYPE_CREDIT_NOTE"]


class Gen:
    def __init__(self, seed: int, split: str):
        self.rng = random.Random(seed)
        self.split = split
        self.hidden = split == "hidden_test"
        self.renderer = render.render  # swappable: scripts/build_ood_layouts.py uses unseen layouts

    # ---- parties
    def _party(self, state: str, firm_b=None):
        r = self.rng
        name_b = firm_b or r.choice(RESERVED_FIRM_B if self.hidden and r.random() < 0.5 else FIRM_B)
        city = r.choice((STATES.get(state) or UT_NO_LEG[state])[1])
        sname = (STATES.get(state) or UT_NO_LEG[state])[0]
        return {"name": f"{r.choice(FIRM_A)} {name_b}", "address": f"{r.choice(STREETS)}, {city}, {sname}",
                "gstin": fictional_gstin(r, state), "state_code": state}

    def _states(self, inter: bool):
        r = self.rng
        codes = list(STATES)
        while True:
            a = r.choice(codes)
            b = a if not inter else r.choice([c for c in codes if c != a])
            pair = (a, b) if a < b else (b, a)
            if inter and (pair in RESERVED_STATE_PAIRS) != self.hidden:
                if self.hidden and r.random() < 0.5:
                    a, b = r.choice(sorted(RESERVED_STATE_PAIRS))
                    return a, b
                if not self.hidden:
                    continue
            return a, b

    def _date(self, lo: date, hi: date) -> date:
        return lo + timedelta(days=self.rng.randint(0, (hi - lo).days))

    # ---- build one item
    def make(self, idx: int) -> tuple[str, dict, dict]:
        r = self.rng
        scen = r.choices([s for s, _ in SCENARIOS], [w for _, w in SCENARIOS])[0]
        inter = r.random() < 0.5
        defects: list[str] = []
        review: list[str] = []
        oos: list[str] = []
        exp_findings: list[tuple[str, int | None]] = []

        sup_state, rec_state = self._states(inter)
        supplier, recipient = self._party(sup_state), self._party(rec_state)
        ship_to = None
        # normal dates: outside every 60-day window of a verified change for non-4012 items
        issue = self._date(date(2025, 12, 1), date(2026, 8, 31))
        supply_date = issue if r.random() < 0.4 else None
        pay_book = pay_bank = None
        hsn_keys = r.sample([k for k in ITEMS if not k.startswith("4012")], k=r.randint(1, 3))
        if r.random() < 0.15:
            hsn_keys.append(r.choice(["4012T", "4012O"]))
        extra_lines = []
        other_charges = []
        doc_type = "TAX_INVOICE"
        flags = []
        dispatch = None
        rcm_printed = True

        if scen == "ambiguous_pos":
            # bill-to / ship-to: goods shipped to a third party in another state on buyer's direction
            ship_state = r.choice([c for c in STATES if c != rec_state])
            ship_to = self._party(ship_state)
            inter = sup_state != rec_state  # s.10(1)(b): PoS = bill-to party state
        elif scen == "review":
            kind = r.choice(REVIEW_KINDS)
            review.append(kind)
            if kind == "HSN_NOT_IN_VERIFIED_TABLE":
                extra_lines.append(r.choice(UNVERIFIED_ITEMS))
            elif kind == "TAXABLE_VALUE_COMPONENTS_UNSUPPORTED":
                other_charges.append({"label": r.choice(["Freight", "Packing & Forwarding", "Transport charges"]),
                                      "amount": float(r.choice([250, 500, 750, 1200]))})
            elif kind == "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION":
                dispatch = r.choice([c for c in STATES if c != sup_state])
            elif kind == "UTGST_RATES_NOT_VERIFIED":
                sup_state = rec_state = "04"
                supplier, recipient = self._party("04"), self._party("04")
                inter = False
            elif kind in ("RATE_TRANSITION_FACTS_MISSING", "BANK_CREDIT_PROVISO_UNRESOLVED"):
                hsn_keys = ["4012T"]
                if kind == "RATE_TRANSITION_FACTS_MISSING":
                    issue = self._date(date(2026, 10, 20), date(2026, 10, 30))   # invoice before C
                    pay_book = pay_bank = self._date(date(2026, 11, 3), date(2026, 11, 20))  # paid after C
                    supply_date = None                                           # S decides (a)(ii) vs (b)(i)
                else:
                    issue = date(2026, 10, 29)
                    supply_date = date(2026, 11, 3)        # supplied after C, invoice before
                    pay_book = date(2026, 10, 30)          # book entry before C
                    pay_bank = date(2026, 11, 9)           # bank credit just after 4th working day (5 Nov)
            elif kind == "RATE_VERSION_UNVERIFIED":
                issue = date(2025, 9, 24)
                supply_date = date(2025, 9, 19)
                pay_book = pay_bank = date(2025, 9, 18)    # (a)(iii): P before C -> old regime (unverified)
        elif scen == "oos":
            kind = r.choice(OOS_KINDS)
            oos.append(kind)
            if kind == "REVERSE_CHARGE_YES":
                pass
            elif kind == "SEZ":
                flags.append("SEZ")
            elif kind == "EXPORT":
                flags.append("EXPORT")
            elif kind == "E_INVOICE_IRN":
                flags.append("E_INVOICE_IRN")
            elif kind == "SERVICES_PRESENT":
                flags.append("SERVICES_PRESENT")
                extra_lines.append(SERVICE_LINE)
            elif kind == "DOC_TYPE_BILL_OF_SUPPLY":
                doc_type = "BILL_OF_SUPPLY"
            elif kind == "DOC_TYPE_CREDIT_NOTE":
                doc_type = "CREDIT_NOTE"
        elif scen == "straddle":
            hsn_keys = ["4012T"]
            case = r.choice(["a_ii", "a_i", "b_ii", "b_i", "a_iii", "b_iii", "proviso_late"])
            C = CHANGE_4012
            D = lambda a, b: self._date(C + timedelta(days=a), C + timedelta(days=b))
            if case == "a_ii":
                supply_date, issue = D(-10, -2), None; issue = supply_date; pay_book = pay_bank = D(2, 15)
            elif case == "a_i":
                supply_date = D(-6, -2); issue = D(1, 6); pay_book = pay_bank = D(1, 10)
            elif case == "b_ii":
                supply_date = D(2, 8); issue = D(-8, -3); pay_book = pay_bank = D(-8, -2)
            elif case == "b_i":
                supply_date = D(2, 8); issue = D(-8, -3); pay_book = pay_bank = D(12, 25)
            elif case == "a_iii":
                supply_date = D(-12, -5); issue = D(1, 6); pay_book = pay_bank = D(-10, -2)
            elif case == "b_iii":
                supply_date = D(1, 6); issue = D(2, 8); pay_book = pay_bank = D(-10, -2)
            else:  # bank credit long after 4 working days; book entry before C -> P = bank (proviso)
                supply_date = D(2, 6); issue = D(-8, -3); pay_book = D(-6, -2); pay_bank = D(15, 25)
            if supply_date and issue and supply_date == issue and case != "a_ii":
                pass

        # ---- lines
        tos_new = self._tos_new(supply_date, issue, pay_book, pay_bank) if hsn_keys == ["4012T"] else None
        lines = []
        rate_date = (CHANGE_4012 if tos_new else CHANGE_4012 - timedelta(days=1)) if tos_new is not None else issue
        for key in hsn_keys:
            desc, unit, (lo, hi) = r.choice(ITEMS[key])
            cg, ig = gen_rate(key, rate_date)
            lines.append(self._line(key[:4], desc, unit, lo, hi, cg, ig, inter))
        for hsn, desc, unit, (lo, hi) in extra_lines:
            rate = 18.0
            lines.append(self._line(hsn, desc, unit, lo, hi, rate / 2, rate, inter))

        reverse_charge = False
        if "REVERSE_CHARGE_YES" in oos:
            reverse_charge = True

        facts = {
            "schema_version": "extraction.v2", "doc_type": doc_type, "scope_flags": flags,
            "supplier": supplier, "recipient": recipient, "ship_to": ship_to,
            "movement": {"goods_movement": True if (ship_to or r.random() < 0.3) else None, "dispatch_state_code": dispatch},
            "invoice": {"number": self._inv_no(issue), "issue_date": issue.isoformat(),
                        "supply_date": supply_date.isoformat() if supply_date else None,
                        "payment_book_date": pay_book.isoformat() if pay_book else None,
                        "payment_bank_credit_date": pay_bank.isoformat() if pay_bank else None,
                        "declared_place_of_supply_state_code": rec_state if (inter or r.random() < 0.6) else None,
                        "reverse_charge": reverse_charge},
            "lines": lines, "other_charges": other_charges, "totals": {}, "missing_facts": [], "ambiguities": [],
        }
        if facts["movement"]["goods_movement"] is None and dispatch:
            facts["movement"]["goods_movement"] = True
        self._totals(facts)

        # ---- defects
        if scen in ("defect1", "defect2"):
            n = 1 if scen == "defect1" else r.randint(2, 3)
            pool = DEFECTS[:]
            r.shuffle(pool)
            for d in pool:
                if len(defects) >= n:
                    break
                got = self._inject(d, facts, inter)
                if got is not None:
                    defects.append(d)
                    exp_findings += got

        # ---- printed-absence bookkeeping (extraction truth)
        inv = facts["invoice"]
        mf = []
        if not inv["number"]:
            mf.append("INVOICE_NUMBER")
        if inv["reverse_charge"] is None:
            mf.append("REVERSE_CHARGE_FLAG")
        if any(not l["hsn"] for l in facts["lines"]):
            mf.append("HSN")
        if inter and not inv["declared_place_of_supply_state_code"]:
            mf.append("PLACE_OF_SUPPLY")
        if hsn_keys == ["4012T"] and "RATE_TRANSITION_FACTS_MISSING" in review:
            mf.append("SUPPLY_DATE")
        facts["missing_facts"] = mf

        # ---- intended labels (generator's own logic)
        straddle_findings = []
        if scen == "straddle" and r.random() < 0.5:
            # charge the wrong side's rate -> RATE_MISMATCH on the single line
            ln = facts["lines"][0]
            wrong = (9.0, 18.0) if tos_new else (2.5, 5.0)
            self._set_rate(ln, wrong, inter)
            self._totals(facts)
            defects.append("RATE_MISMATCH_FOR_HSN_AND_DATE")
            straddle_findings.append(("RATE_MISMATCH_FOR_HSN_AND_DATE", 0))
        exp_findings += straddle_findings

        if oos:
            verdict = "OUT_OF_SCOPE"
            exp_findings, review_out = [], []
        else:
            review_out = sorted(set(review))
            errors = [c for c, _ in exp_findings if c not in ("AMOUNT_IN_WORDS_INCONSISTENT",)]
            verdict = "ISSUES_FOUND" if errors else ("NEEDS_REVIEW" if review_out else "PASS_CHECKED_SUBSET")
        oos_out = sorted(set(("DOC_TYPE_" + doc_type) if k.startswith("DOC_TYPE") else k for k in oos))

        for k in ("_grand_delta", "_words_delta", "_touched"):
            facts.pop(k, None)
        template_id, text = self.renderer(facts, r, hidden=self.hidden)
        text, noise_ops = apply_noise(text, r, heavy=r.random() < 0.3)
        meta = {
            "split": self.split, "scenario": scen, "template_id": template_id, "noise_ops": noise_ops,
            "injected_defects": defects, "intended_verdict": verdict,
            "intended_findings": sorted({f"{c}@{i}" for c, i in exp_findings}),
            "intended_needs_review": review_out, "intended_out_of_scope": oos_out,
            "generator_version": GEN_VERSION,
        }
        return text, facts, meta

    # ---- helpers
    def _inv_no(self, d: date) -> str:
        r = self.rng
        fy = d.year if d.month >= 4 else d.year - 1
        pat = r.choice(["{p}/{fy}-{fy1}/{n}", "{p}-{n}", "INV{n}", "{p}/{n}/{yy}"])
        return pat.format(p=r.choice(["KV", "NB", "SI", "TX", "GH"]), fy=fy % 100, fy1=(fy + 1) % 100,
                          n=r.randint(1, 999), yy=fy % 100)

    def _line(self, hsn, desc, unit, lo, hi, cg, ig, inter):
        r = self.rng
        qty = float(r.choice([1, 2, 4, 5, 10, 12, 20, 25, 50, 100, 200]))
        price = float(r.randint(lo, hi))
        disc = float(r.choice([0, 0, 0, round(qty * price * 0.05, 2)]))
        tv = round(qty * price - disc, 2)
        ln = {"description": desc, "hsn": hsn, "qty": qty, "unit": unit, "unit_price": price, "discount": disc or None,
              "taxable_value": tv, "cgst_rate": None, "cgst_amount": None, "sgst_rate": None, "sgst_amount": None,
              "utgst_rate": None, "utgst_amount": None, "igst_rate": None, "igst_amount": None}
        self._set_rate(ln, (cg, ig), inter)
        return ln

    def _set_rate(self, ln, rates, inter):
        cg, ig = rates
        tv = ln["taxable_value"]
        for k in ("cgst", "sgst", "utgst", "igst"):
            ln[f"{k}_rate"] = ln[f"{k}_amount"] = None
        if inter:
            ln["igst_rate"], ln["igst_amount"] = ig, round(tv * ig / 100, 2)
        else:
            ln["cgst_rate"], ln["cgst_amount"] = cg, round(tv * cg / 100, 2)
            ln["sgst_rate"], ln["sgst_amount"] = cg, round(tv * cg / 100, 2)

    def _totals(self, f, keep_grand=False):
        t = {"taxable_total": 0.0, "cgst_total": 0.0, "sgst_total": 0.0, "utgst_total": None, "igst_total": 0.0}
        for ln in f["lines"]:
            t["taxable_total"] += ln["taxable_value"] or 0
            for k in ("cgst", "sgst", "igst"):
                t[f"{k}_total"] += ln[f"{k}_amount"] or 0
        for k in ("taxable", "cgst", "sgst", "igst"):
            t[f"{k}_total"] = round(t[f"{k}_total"], 2)
        for k in ("cgst", "sgst", "igst"):
            if t[f"{k}_total"] == 0:
                t[f"{k}_total"] = None
        charges = sum(c["amount"] for c in f["other_charges"])
        raw = t["taxable_total"] + sum(t[k] or 0 for k in ("cgst_total", "sgst_total", "igst_total")) + charges
        base = float(round(raw))
        t["round_off"] = round(base - raw, 2) or None
        t["grand_total"] = base + f.get("_grand_delta", 0.0)
        t["amount_in_words_value"] = t["grand_total"] + f.get("_words_delta", 0.0)
        f["totals"] = t

    def _tos_new(self, S, I, book, bank) -> bool:
        """Generator's own s.14 reading for a single change date (4012 tractor items)."""
        C = CHANGE_4012
        P = None
        if book or bank:
            P = min(d for d in (book, bank) if d)
            if bank and book and bank > book and bank >= C:
                wd, d = 0, C
                while wd < 4:
                    d += timedelta(days=1)
                    if d.weekday() < 5:
                        wd += 1
                if bank > d:
                    P = bank
        if S is None or P is None:
            # undecided cases are review scenarios; fall back to invoice-date side
            return I >= C
        s, i, p = S >= C, I >= C, P >= C
        if s == i == p:
            return i
        if not s:
            return i and p          # (a)(i) new; (a)(ii),(a)(iii) old
        return (not i and p) or (i and not p)   # (b)(i), (b)(iii) new; (b)(ii) old

    def _inject(self, d, f, inter):
        r = self.rng
        lines = f["lines"]
        touched = f.setdefault("_touched", set())
        line_level = {"LINE_ARITHMETIC_ERROR", "TAX_AMOUNT_ERROR", "CGST_SGST_UNEQUAL", "RATE_MISMATCH_FOR_HSN_AND_DATE", "R46_MISSING_HSN"}
        group = {"GSTIN_CHECKSUM_INVALID": "gstin", "GSTIN_STRUCTURE_INVALID": "gstin", "R46_MISSING_INVOICE_NUMBER": "invno",
                 "R46_INVOICE_NO_INVALID": "invno", "R46_MISSING_POS_INTERSTATE": "pos", "POS_DECLARED_MISMATCH": "pos"}.get(d)
        if group:
            if group in touched:
                return None
            touched.add(group)
        if d == "WRONG_TAX_TYPE":
            if any(isinstance(t, int) for t in touched):
                return None
            touched.update(range(len(lines)))
        free = [k for k in range(len(lines)) if k not in touched]
        if d in line_level:
            if not free:
                return None
            i = r.choice(free)
        else:
            i = r.randrange(len(lines))
        ln = lines[i]
        if d in line_level:
            touched.add(i)
        if d == "LINE_ARITHMETIC_ERROR":
            ln["taxable_value"] = round(ln["taxable_value"] + r.choice([-1, 1]) * r.choice([10, 50, 100, 250]), 2)
            self._set_rate(ln, (ln["cgst_rate"], ln["igst_rate"]) if not inter else (ln["igst_rate"] / 2, ln["igst_rate"]), inter)
            self._totals(f)
            return [(d, i)]
        if d == "TAX_AMOUNT_ERROR":
            k = "igst" if inter else r.choice(["cgst", "sgst"])
            ln[f"{k}_amount"] = round(ln[f"{k}_amount"] + r.choice([-1, 1]) * r.choice([5, 20, 75]), 2)
            self._totals(f)
            return [(d, i)]
        if d == "TOTAL_ARITHMETIC_ERROR":
            f["_grand_delta"] = float(r.choice([-1000, -100, 100, 900]))
            self._totals(f)
            return [(d, None)]
        if d == "WRONG_TAX_TYPE":
            if f["invoice"]["declared_place_of_supply_state_code"] is None and not inter:
                pass
            for ln2 in lines:
                rate_ig = ln2["igst_rate"] if inter else ln2["cgst_rate"] * 2
                self._set_rate(ln2, (rate_ig / 2, rate_ig), not inter)
            self._totals(f)
            return [(d, k) for k in range(len(lines))]
        if d == "CGST_SGST_UNEQUAL":
            if inter or ln["hsn"] not in ("2523", "3208", "3917", "7318", "8481", "8544"):
                return None
            ln["sgst_rate"] = 6.0
            ln["sgst_amount"] = round(ln["taxable_value"] * 0.06, 2)
            self._totals(f)
            return [(d, i), ("RATE_MISMATCH_FOR_HSN_AND_DATE", i)]
        if d == "RATE_MISMATCH_FOR_HSN_AND_DATE":
            if ln["hsn"] not in ("2523", "3208", "3917", "7318", "8481", "8544"):
                return None
            wrong = r.choice([12.0, 5.0, 28.0])
            self._set_rate(ln, (wrong / 2, wrong), inter)
            self._totals(f)
            return [(d, i)]
        if d == "GSTIN_CHECKSUM_INVALID":
            who = r.choice(["supplier", "recipient"])
            g = f[who]["gstin"]
            bad = r.choice([c for c in _C36 if c != g[14]])
            f[who]["gstin"] = g[:14] + bad
            return [(d, None)]
        if d == "GSTIN_STRUCTURE_INVALID":
            who = r.choice(["supplier", "recipient"])
            g = f[who]["gstin"]
            f[who]["gstin"] = g[:12] + g[13:]     # drops the entity char -> 14 chars
            return [(d, None)]
        if d == "R46_MISSING_HSN":
            ln["hsn"] = None
            return [(d, i)]
        if d == "R46_MISSING_INVOICE_NUMBER":
            f["invoice"]["number"] = None
            return [(d, None)]
        if d == "R46_INVOICE_NO_INVALID":
            f["invoice"]["number"] = r.choice(["INV#" + str(r.randint(100, 999)), "KV/2026-27/SALES/00041"])
            return [(d, None)]
        if d == "R46_MISSING_RCM_FLAG":
            f["invoice"]["reverse_charge"] = None
            return [(d, None)]
        if d == "R46_MISSING_POS_INTERSTATE":
            if not inter or f["ship_to"]:
                return None
            f["invoice"]["declared_place_of_supply_state_code"] = None
            return [(d, None)]
        if d == "POS_DECLARED_MISMATCH":
            if not inter or f["ship_to"]:
                return None
            f["invoice"]["declared_place_of_supply_state_code"] = f["supplier"]["state_code"]
            return [(d, None)]
        if d == "AMOUNT_IN_WORDS_INCONSISTENT":
            f["_words_delta"] = float(r.choice([-10000, 10000, -1000]))
            self._totals(f)
            return [(d, None)]
        return None


def build(split: str, n: int, seed: int, out: Path) -> None:
    g = Gen(seed, split)
    for sub in ("texts", "clean", "meta"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for k in range(n):
        text, facts, meta = g.make(k)
        iid = f"inv_{split[:2]}{seed % 1000:03d}{k:07d}"
        meta["id"] = iid
        meta["seed"] = seed
        (out / "texts" / f"{iid}.txt").write_text(text)
        (out / "clean" / f"{iid}.json").write_text(json.dumps(facts, indent=1))
        (out / "meta" / f"{iid}.json").write_text(json.dumps(meta, indent=1))
