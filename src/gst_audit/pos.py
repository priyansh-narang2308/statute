"""Place of supply (goods, domestic) and tax type. IGST Act ss.7, 8, 10 (verbatim in docs/RULE_SOURCES.md).

Order of determination (v2, corrected):
 1. Scope gate: SEZ / export / import -> OUT_OF_SCOPE (s.7(5), s.8(1) proviso).
 2. Location of supplier: the supplier's registration state (GSTIN). If goods are dispatched from
    a different State than the supplier's registration -> NEEDS_REVIEW (unsupported: needs
    the registration from which the supply is made).
 3. s.10(1)(b) bill-to / ship-to: if goods are delivered to a person other than the bill-to
    recipient (ship-to party differs), the delivery is treated as made on the direction of the
    bill-to party (third person) and the place of supply is the bill-to party's principal place
    of business. v1 uses the bill-to party's state (GSTIN prefix / address state) as its PPoB.
    This is checked BEFORE (a) because (b) is a deeming rule that overrides the movement test.
 4. s.10(1)(a) movement: location where movement terminates for delivery = ship-to / delivery
    state. If no separate delivery address is printed, ASSUMPTION: delivery at the recipient's
    address (inferred from Rule 46(o), which requires a delivery address only when it differs).
 5. s.10(1)(c) no movement: location of goods at delivery (= same proxy as 4).
 The declared place of supply on the invoice is never trusted; it is compared with the result.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .models import Extraction, ScopeFlag, TaxType
from .states import is_valid_state, uses_utgst


@dataclass
class PosResult:
    state: Optional[str]
    basis: str
    tax_type: TaxType
    needs_review: list[str] = field(default_factory=list)
    out_of_scope: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)


def _party_state(p) -> Optional[str]:
    if p is None:
        return None
    if p.gstin and len(p.gstin) >= 2 and is_valid_state(p.gstin[:2]):
        if p.state_code and p.state_code != p.gstin[:2]:
            return None  # conflicting -> caller flags
        return p.gstin[:2]
    return p.state_code if is_valid_state(p.state_code) else None


def place_of_supply(x: Extraction) -> PosResult:
    flags = set(x.scope_flags)
    oos = [f.value for f in (ScopeFlag.SEZ, ScopeFlag.EXPORT, ScopeFlag.IMPORT) if f in flags]
    if oos:
        return PosResult(None, "OUT_OF_SCOPE", TaxType.UNDETERMINED, out_of_scope=oos)

    sup = _party_state(x.supplier)
    if sup is None:
        return PosResult(None, "SUPPLIER_LOCATION_UNDETERMINED", TaxType.UNDETERMINED,
                         needs_review=["SUPPLIER_LOCATION_UNDETERMINED"])
    if x.movement.dispatch_state_code and x.movement.dispatch_state_code != sup:
        return PosResult(None, "DISPATCH_STATE_DIFFERS_FROM_REGISTRATION", TaxType.UNDETERMINED,
                         needs_review=["DISPATCH_STATE_DIFFERS_FROM_REGISTRATION"])

    bill = _party_state(x.recipient)
    ship = _party_state(x.ship_to) if x.ship_to else None
    assumptions: list[str] = []

    # s.10(1)(b) bill-to/ship-to: only trigger when ship-to is a genuinely DIFFERENT entity
    # (name differs AND/OR state differs).  Same name + same state = same entity, no deemed POS.
    _ship_name_differs = (x.ship_to.name and x.recipient.name
                          and x.ship_to.name.strip().lower() != x.recipient.name.strip().lower()) if x.ship_to else False
    _ship_state_differs = (ship is not None and bill is not None and ship != bill)
    ship_differs = x.ship_to is not None and (_ship_name_differs or _ship_state_differs)
    if ship_differs:
        if bill is None:
            return PosResult(None, "IGST_s10_1_b", TaxType.UNDETERMINED, needs_review=["PLACE_OF_SUPPLY_UNDETERMINED"])
        pos, basis = bill, "IGST_s10_1_b"
    else:
        delivery = ship if ship is not None else None
        if delivery is None:
            delivery = bill
            if bill is not None:
                assumptions.append("DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS")
        if delivery is None:
            return PosResult(None, "UNDETERMINED", TaxType.UNDETERMINED, needs_review=["PLACE_OF_SUPPLY_UNDETERMINED"])
        pos = delivery
        basis = "IGST_s10_1_c" if x.movement.goods_movement is False else "IGST_s10_1_a"

    if pos == sup:
        tt = TaxType.INTRA_CGST_UTGST if uses_utgst(pos) else TaxType.INTRA_CGST_SGST
        basis_tt = "IGST_s8_1"
    else:
        tt = TaxType.INTER_IGST
        basis_tt = "IGST_s7_1"
    nr = []
    if tt == TaxType.INTRA_CGST_UTGST:
        nr.append("UTGST_RATES_NOT_VERIFIED")
    return PosResult(pos, f"{basis}+{basis_tt}", tt, needs_review=nr, assumptions=assumptions)
