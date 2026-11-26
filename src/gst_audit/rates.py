"""Versioned HSN rate table. Only rows with status == LIVE are loaded into the engine."""
from __future__ import annotations

import csv
import hashlib
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional

DEFAULT_TABLE = Path(__file__).resolve().parents[2] / "rules" / "rate_table.csv"

# The earliest date covered by verified rows. Any possible time of supply before this
# date has no verified rate -> NEEDS_REVIEW.
REGIME_START = date(2025, 9, 22)


@dataclass(frozen=True)
class RateRow:
    row_id: str
    hsn_prefix: str
    guard: str
    cgst: float
    sgst: float
    igst: float
    valid_from: date
    valid_to: Optional[date]
    source: str

    def covers(self, d: date) -> bool:
        return self.valid_from <= d and (self.valid_to is None or d <= self.valid_to)


class RateTable:
    def __init__(self, path: Path = DEFAULT_TABLE):
        raw = path.read_bytes()
        self.version = "rate_table@" + hashlib.sha256(raw).hexdigest()[:12]
        self.rows: list[RateRow] = []
        self.unverified_prefixes: set[str] = set()
        for r in csv.DictReader(raw.decode().splitlines()):
            if r["status"] != "LIVE":
                if r["hsn_prefix"] != "*":
                    self.unverified_prefixes.add(r["hsn_prefix"])
                continue
            self.rows.append(RateRow(
                row_id=r["row_id"], hsn_prefix=r["hsn_prefix"], guard=r["guard"],
                cgst=float(r["cgst_rate"]), sgst=float(r["sgst_rate"]), igst=float(r["igst_rate"]),
                valid_from=date.fromisoformat(r["valid_from"]),
                valid_to=date.fromisoformat(r["valid_to"]) if r["valid_to"] else None,
                source=f'{r["cgst_source"]} | {r["igst_source"]}',
            ))

    def change_dates(self, hsn: str) -> list[date]:
        """Dates on which the rate for this HSN changes (valid_from of later rows)."""
        ds = {r.valid_from for r in self._matching(hsn)} | {REGIME_START}
        return sorted(ds)

    def _matching(self, hsn: str) -> list[RateRow]:
        digits = "".join(ch for ch in hsn if ch.isdigit())
        hits = [r for r in self.rows if digits.startswith(r.hsn_prefix)]
        if not hits:
            return []
        longest = max(len(r.hsn_prefix) for r in hits)
        return [r for r in hits if len(r.hsn_prefix) == longest]

    def known(self, hsn: str) -> bool:
        return bool(self._matching(hsn))

    def lookup(self, hsn: str, on: date, description: str | None) -> tuple[Optional[RateRow], Optional[str]]:
        """Return (row, reason). reason is a NEEDS_REVIEW code when no single row applies."""
        if on < REGIME_START:
            return None, "RATE_VERSION_UNVERIFIED"
        cands = [r for r in self._matching(hsn) if r.covers(on)]
        if not cands:
            return None, "HSN_NOT_IN_VERIFIED_TABLE"
        if len(cands) == 1 and not cands[0].guard:
            return cands[0], None
        decided = [r for r in cands if guard_holds(r.guard, description)]
        if len(decided) == 1:
            return decided[0], None
        return None, "HSN_GUARD_FACT_MISSING"


def guard_holds(guard: str, description: str | None) -> bool:
    """Deterministic guard tests. Conservative: anything unclear -> False for every row,
    which the caller turns into NEEDS_REVIEW."""
    if not guard:
        return True
    d = (description or "").lower()
    retread = "retread" in d or "re-tread" in d
    # Word-boundary match: "tractor" but not "non-tractor", "extractor", etc.
    tractor = bool(re.search(r'\btractor\b', d)) and not bool(re.search(r'\bnon[- ]?tractor\b', d))
    if guard == "RETREADED_TRACTOR_TYRE":
        return retread and tractor
    if guard == "NOT_RETREADED_TRACTOR_TYRE":
        # Only decide 'not' when the description positively identifies another 4012 good
        # and does not mention tractors at all.
        return not tractor and (retread or "used" in d or "tread" in d or "flap" in d or "solid" in d or "cushion" in d)
    return False
