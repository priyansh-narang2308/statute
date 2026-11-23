import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gst_audit import gstin  # noqa: E402
from gst_audit.engine import Config, Engine  # noqa: E402
from gst_audit.models import Extraction  # noqa: E402

# Fictional GSTINs only: 4th PAN letter 'Q' (GSTIN index 5) marks them as fictional.
SUP = {s: gstin.make(s, "ABCQD", "1234", "E") for s in ("27", "29", "24", "04", "33", "07")}
REC = {s: gstin.make(s, "PQRQS", "5678", "T") for s in ("27", "29", "24", "04", "33", "07")}
SHIP = {s: gstin.make(s, "LMNQO", "9012", "P") for s in ("27", "29", "24", "04", "33", "07")}


def party(name, gst, state):
    return {"name": name, "address": f"1 Test Road, State {state}", "gstin": gst, "state_code": state}


def line(hsn="8481", desc="Brass Ball Valve 1 inch", qty=10, price=500.0, disc=None, inter=False, rate=18.0, unit="NOS"):
    tv = round(qty * price - (disc or 0), 2)
    d = {"description": desc, "hsn": hsn, "qty": qty, "unit": unit, "unit_price": price, "discount": disc, "taxable_value": tv,
         "cgst_rate": None, "cgst_amount": None, "sgst_rate": None, "sgst_amount": None,
         "utgst_rate": None, "utgst_amount": None, "igst_rate": None, "igst_amount": None}
    if inter:
        d.update(igst_rate=rate, igst_amount=round(tv * rate / 100, 2))
    else:
        d.update(cgst_rate=rate / 2, cgst_amount=round(tv * rate / 200, 2), sgst_rate=rate / 2, sgst_amount=round(tv * rate / 200, 2))
    return d


def retotal(x):
    t = x["totals"]
    L = x["lines"]
    t["taxable_total"] = round(sum(l["taxable_value"] for l in L), 2)
    for k in ("cgst", "sgst", "utgst", "igst"):
        vals = [l[f"{k}_amount"] for l in L if l[f"{k}_amount"] is not None]
        t[f"{k}_total"] = round(sum(vals), 2) if vals else None
    raw = t["taxable_total"] + sum(t[f"{k}_total"] or 0 for k in ("cgst", "sgst", "utgst", "igst")) + sum(c["amount"] for c in x["other_charges"])
    gt = round(raw)
    t["round_off"] = round(gt - raw, 2) or None
    t["grand_total"] = float(gt)
    t["amount_in_words_value"] = float(gt)
    return x


def make_ext(sup="27", rec="27", ship=None, lines=None, issue="2026-01-05", supply=None, book=None, bank=None,
             pos="auto", rcm=False, number="INV/001/26", dispatch=None, flags=None, doc="TAX_INVOICE"):
    inter = sup != rec
    x = {"schema_version": "extraction.v2", "doc_type": doc, "scope_flags": flags or [],
         "supplier": party("Test Supplier", SUP[sup], sup), "recipient": party("Test Buyer", REC[rec], rec),
         "ship_to": party("Third Party Site", SHIP[ship], ship) if ship else None,
         "movement": {"goods_movement": True if ship else None, "dispatch_state_code": dispatch},
         "invoice": {"number": number, "issue_date": issue, "supply_date": supply, "payment_book_date": book,
                     "payment_bank_credit_date": bank,
                     "declared_place_of_supply_state_code": rec if pos == "auto" else pos, "reverse_charge": rcm},
         "lines": lines if lines is not None else [line(inter=inter)], "other_charges": [],
         "totals": {k: None for k in ("taxable_total", "cgst_total", "sgst_total", "utgst_total", "igst_total",
                                      "round_off", "grand_total", "amount_in_words_value")},
         "missing_facts": [], "ambiguities": []}
    return retotal(x)


def audit(x, **cfg):
    return Engine(config=Config(**cfg) if cfg else None).audit(Extraction.model_validate(x))


def codes(a):
    return sorted({f.code for f in a.findings})


@pytest.fixture
def ext():
    return make_ext


@pytest.fixture
def run():
    return audit


def clone(x):
    return copy.deepcopy(x)
