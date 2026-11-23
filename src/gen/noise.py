"""OCR-like and formatting noise. Noise never alters digits inside values (numbers, GSTINs,
dates), so the ground truth stays recoverable; it alters labels, spacing and layout."""
from __future__ import annotations

import random
import re

CONFUSE = {"o": "0", "O": "0", "l": "1", "I": "l", "S": "5", "B": "8", "e": "c", "rn": "m"}
BOILER = ["Bank: Fictional Co-op Bank, A/c 000000000000, IFSC FAKE0000000",
          "Terms: Goods once sold will not be taken back. Interest @18% p.a. on overdue bills.",
          "Subject to local jurisdiction. E.&O.E.", "Thank you for your business!",
          "Declaration: We declare that this invoice shows the actual price of the goods described."]
_VALUE = re.compile(r"[0-9]|[A-Z0-9]{15}")


def _ocr_word(w: str, rng: random.Random) -> str:
    if _VALUE.search(w):
        return w
    for a, b in CONFUSE.items():
        if a in w and rng.random() < 0.5:
            return w.replace(a, b, 1)
    return w


def apply_noise(text: str, rng: random.Random, heavy: bool) -> tuple[str, list[str]]:
    ops_all = ["OCR_CONFUSABLES", "COLUMN_MERGE", "LINE_WRAP", "DROP_LABEL", "EXTRA_BOILERPLATE", "WHITESPACE_JITTER"]
    k = rng.randint(3, 5) if heavy else rng.randint(0, 2)
    ops = rng.sample(ops_all, k)
    lines = text.split("\n")
    if "OCR_CONFUSABLES" in ops:
        lines = [" ".join(_ocr_word(w, rng) if rng.random() < 0.15 else w for w in ln.split(" ")) for ln in lines]
    if "COLUMN_MERGE" in ops:
        lines = [re.sub(r" {2,}", " ", ln) for ln in lines]
    if "LINE_WRAP" in ops:
        new = []
        for ln in lines:
            if len(ln) > 70 and rng.random() < 0.6:
                cut = ln.rfind(" ", 30, 70)
                if cut > 0:
                    new += [ln[:cut], ln[cut + 1:]]
                    continue
            new.append(ln)
        lines = new
    if "DROP_LABEL" in ops:
        lines = [re.sub(r"^(\s*)(GSTIN|GST No|GSTIN/UIN|GST): ", r"\1", ln) if rng.random() < 0.5 else ln for ln in lines]
    if "EXTRA_BOILERPLATE" in ops:
        for b in rng.sample(BOILER, rng.randint(1, 3)):
            lines.insert(rng.randint(0, len(lines)), b)
    if "WHITESPACE_JITTER" in ops:
        lines = [(" " * rng.randint(0, 4)) + ln + (" " * rng.randint(0, 3)) for ln in lines]
        lines = [ln for ln in lines if ln.strip() or rng.random() < 0.5]
    return "\n".join(lines), sorted(ops)
