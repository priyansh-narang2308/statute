#!/usr/bin/env python3
"""Anonymise a real invoice's text before it enters data/real/ (local only, gitignored).

usage: python scripts/anonymise_invoice.py <in.txt> <out.txt>

What it changes, keeping everything the audit depends on:
- GSTINs -> fictional GSTINs with the SAME state code and entity digit, and the SAME checksum status
  (a valid original stays valid, an invalid one stays invalid). One original always maps to the same fake.
- PAN, phone numbers, e-mail addresses, bank account numbers and IFSC codes -> masked.
Names and addresses are NOT changed automatically: replace them by hand if they identify anyone.
Amounts, rates, HSN codes, dates and state names are left untouched (the audit needs them).
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gst_audit.gstin import CHARS, checksum_char, checksum_ok  # noqa: E402

GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)")
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
IFSC_RE = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")
ACCOUNT_RE = re.compile(r"(?i)(a/?c\.?\s*(?:no\.?)?|account\s*(?:no\.?|number)?)\s*[:#]?\s*\d{9,18}")


def fake_gstin(original: str) -> str:
    h = hashlib.sha256(original.encode()).hexdigest().upper()
    letters = "".join(c for c in h if c.isalpha())[:4].ljust(4, "X")
    digits = "".join(c for c in h if c.isdigit())[:4].ljust(4, "0")
    # 4th PAN letter 'Q' marks the GSTIN as fictional (see gst_audit.gstin.is_fictional)
    body = f"{original[:2]}{letters[:3]}Q{letters[3]}{digits}{letters[0]}{original[12]}Z"
    good = body + checksum_char(body)
    if checksum_ok(original):
        return good
    wrong = CHARS[(CHARS.index(good[14]) + 7) % 36]  # keep it invalid, like the original
    return body + wrong


def anonymise(text: str) -> str:
    text = GSTIN_RE.sub(lambda m: fake_gstin(m.group(0)), text)
    text = PAN_RE.sub("XXXXX0000X", text)
    text = EMAIL_RE.sub("[email]", text)
    text = PHONE_RE.sub("[phone]", text)
    text = IFSC_RE.sub("[IFSC]", text)
    text = ACCOUNT_RE.sub(lambda m: m.group(1) + " [account]", text)
    return text


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(anonymise(src.read_text()))
    print(f"wrote {dst}")
