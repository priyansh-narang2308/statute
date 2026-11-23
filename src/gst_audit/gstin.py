"""GSTIN structural validation and checksum.

Format (GSTN): 2-digit state code + 10-char PAN + 1 entity number + 'Z' + 1 check character.
Checksum: base-36 weighted (factors alternate 1,2 from the left); for each of the first 14
characters, p = value*factor, s += p // 36 + p % 36; check = (36 - s % 36) % 36.
(Secondary-verified algorithm; see docs/RULE_SOURCES.md.)

FICTIONAL MODE: every synthetic GSTIN in this project carries 'Q' as the 4th PAN character
(GSTIN position 6). Real PAN holder-type codes are believed not to use 'Q' (UNVERIFIED), so the
marker is a safeguard, not a guarantee. In fictional mode the engine *requires* the marker so a
real-looking identity can never silently enter the dataset.
"""
from __future__ import annotations

import re

from .states import STATES

CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STRUCT_RE = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")
FICTIONAL_MARKER_POS = 5  # 0-based index in GSTIN (4th char of PAN)
FICTIONAL_MARKER = "Q"


def checksum_char(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        val = CHARS.index(ch)
        prod = val * (1 if i % 2 == 0 else 2)
        total += prod // 36 + prod % 36
    return CHARS[(36 - total % 36) % 36]


def structure_ok(gstin: str) -> bool:
    return bool(STRUCT_RE.match(gstin)) and gstin[:2] in STATES


def checksum_ok(gstin: str) -> bool:
    return structure_ok(gstin) and checksum_char(gstin[:14]) == gstin[14]


def is_fictional(gstin: str) -> bool:
    return len(gstin) == 15 and gstin[FICTIONAL_MARKER_POS] == FICTIONAL_MARKER


def make(state: str, pan_letters5: str, digits4: str, last_pan: str, entity: str = "1") -> str:
    """Build a GSTIN with a correct checksum (used by tests and the generator)."""
    body = f"{state}{pan_letters5}{digits4}{last_pan}{entity}Z"
    return body + checksum_char(body)
