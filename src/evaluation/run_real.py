"""Real-invoice benchmark: hand-labelled, anonymised invoices in data/real/ (local only, gitignored).

Layout:
  data/real/texts/<id>.txt     anonymised invoice text (scripts/anonymise_invoice.py)
  data/real/labels/<id>.json   {"verdict": ..., "codes": [...], "needs_review": [...], "out_of_scope": [...],
                                "reviewed_by": "<name>", "draft": false}

usage:
  python -m evaluation.run_real draft     # write DRAFT labels from model+engine, for a human to check and correct
  python -m evaluation.run_real eval      # score A0 (regex) vs A4s (fine-tuned, constrained) on REVIEWED labels only

A draft label (draft: true) is never scored: a human must check it against docs/RULES.md and set draft to false.
Only aggregate metrics are written to results/real/ (no invoice text).
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

from . import prompts
from .llm import chat, extraction_format, parse_json
from .metrics import label_of
from .rules_parser import extract as rules_extract
from .run_headroom import sanitize

ROOT = Path(__file__).resolve().parents[2]
REAL = ROOT / "data" / "real"
OUT = ROOT / "results" / "real"
ENGINE = Engine(config=Config(fictional_mode=False))
INVALID = {"verdict": "NEEDS_REVIEW", "codes": [], "needs_review": ["EXTRACTION_INVALID"], "out_of_scope": []}


def predict(arm: str, text: str) -> dict:
    if arm == "A0":
        obj = rules_extract(text)
    else:
        raw = chat("gst-audit-a4:latest", "", prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text, fmt=extraction_format())
        obj, _ = parse_json(raw.get("content"))
        obj = sanitize(obj) if obj is not None else None
    if obj is None or validate_extraction(obj):
        return INVALID
    return label_of(json.loads(ENGINE.audit(Extraction.model_validate(obj)).model_dump_json()))


def _ids() -> list[str]:
    return sorted(p.stem for p in (REAL / "texts").glob("*.txt"))


def draft() -> None:
    (REAL / "labels").mkdir(parents=True, exist_ok=True)
    for iid in _ids():
        p = REAL / "labels" / f"{iid}.json"
        if p.exists():
            continue
        lab = predict("A4s", (REAL / "texts" / f"{iid}.txt").read_text())
        p.write_text(json.dumps({**lab, "reviewed_by": None, "draft": True}, indent=1))
        print("draft", iid, lab["verdict"])


def _ci(xs: list[float], b: int = 10000) -> tuple[float, float]:
    r = random.Random(0)
    m = sorted(sum(xs[r.randrange(len(xs))] for _ in xs) / len(xs) for _ in range(b))
    return round(m[int(0.025 * b)], 4), round(m[int(0.975 * b) - 1], 4)


def evaluate() -> dict:
    rows = []
    for iid in _ids():
        lp = REAL / "labels" / f"{iid}.json"
        if not lp.exists():
            continue
        gold = json.loads(lp.read_text())
        if gold.get("draft", True) or not gold.get("reviewed_by"):
            continue
        g = {k: sorted(gold.get(k, [])) if k != "verdict" else gold["verdict"] for k in ("verdict", "codes", "needs_review", "out_of_scope")}
        text = (REAL / "texts" / f"{iid}.txt").read_text()
        row = {"id": iid}
        for arm in ("A0", "A4s"):
            p = predict(arm, text)
            row[arm] = {"exact": p == g, "verdict_ok": p["verdict"] == g["verdict"]}
        rows.append(row)
    if not rows:
        raise SystemExit("no reviewed labels yet (labels with draft:false and reviewed_by set)")
    out = {"n": len(rows)}
    for k in ("exact", "verdict_ok"):
        a = [float(r["A0"][k]) for r in rows]
        c = [float(r["A4s"][k]) for r in rows]
        out[k] = {"A0": round(sum(a) / len(a), 4), "A4s": round(sum(c) / len(c), 4),
                  "delta": round((sum(c) - sum(a)) / len(a), 4), "delta_ci95": _ci([y - x for x, y in zip(a, c)])}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "metrics.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "eval"
    if cmd == "draft":
        draft()
    else:
        print(json.dumps(evaluate(), indent=1))
