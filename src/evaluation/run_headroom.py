"""Stage-0 headroom runner. Resumable; every raw model response is kept under <out>/raw/.

usage: python -m evaluation.run_headroom --split data/dev --ids data/dev/headroom_ids.txt --arm A3 --model qwen3.5:2b
arms: A0 rules-only | A1 untuned e2e | A2 prompt-engineered e2e | A3 hybrid (model extraction -> engine)
      A4 fine-tuned hybrid: Ollama gst-audit-a4:latest, prompt SFT_SYSTEM
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from pathlib import Path

from gst_audit import ENGINE_VERSION
from gst_audit.engine import Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

from . import prompts
from .llm import chat, extraction_format, parse_json
from .metrics import aggregate, gold_label, label_of
from .rules_parser import extract as rules_extract, parse_date

ROOT = Path(__file__).resolve().parents[2]
ENUMS = {"doc_type": {"TAX_INVOICE", "BILL_OF_SUPPLY", "CREDIT_NOTE", "OTHER"}}
LINE_KEYS = list(prompts.EXTRACT_TEMPLATE["lines"][0])
PARTY_KEYS = ["name", "address", "gstin", "state_code"]


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", "").replace("%", "").replace("₹", "").replace("Rs.", "").strip())
    except ValueError:
        return None


def _str(v):
    if v is None or isinstance(v, (dict, list)):
        return None
    s = str(v).strip()
    return s or None


def _date(v):
    s = _str(v)
    if not s:
        return None
    return parse_date(s) or (s if len(s) == 10 and s[4] == "-" else None)


def _party(p):
    if not isinstance(p, dict):
        return None
    out = {k: _str(p.get(k)) for k in PARTY_KEYS}
    if out["state_code"] and len(out["state_code"]) == 1:
        out["state_code"] = "0" + out["state_code"]
    return out


def sanitize(o: dict) -> dict:
    """Deterministic shape repair of model extraction (types/keys only; never changes values' meaning)."""
    o = o if isinstance(o, dict) else {}
    inv = o.get("invoice") if isinstance(o.get("invoice"), dict) else {}
    tot = o.get("totals") if isinstance(o.get("totals"), dict) else {}
    mov = o.get("movement") if isinstance(o.get("movement"), dict) else {}
    rc = inv.get("reverse_charge")
    if isinstance(rc, str):
        rc = {"yes": True, "true": True, "no": False, "false": False}.get(rc.strip().lower())
    lines = []
    for ln in o.get("lines") or []:
        if not isinstance(ln, dict):
            continue
        d = {k: _num(ln.get(k)) for k in LINE_KEYS}
        d["description"], d["hsn"], d["unit"] = _str(ln.get("description")), _str(ln.get("hsn")), _str(ln.get("unit"))
        if d["hsn"]:
            d["hsn"] = d["hsn"].replace(" ", "")
        lines.append(d)
    from gst_audit.models import MissingFact, ScopeFlag
    flags = [f for f in (o.get("scope_flags") or []) if isinstance(f, str) and f in ScopeFlag.__members__]
    mfs = [f for f in (o.get("missing_facts") or []) if isinstance(f, str) and f in MissingFact.__members__]
    ship = _party(o.get("ship_to"))
    if ship and not any(ship.values()):
        ship = None
    doc = o.get("doc_type") if o.get("doc_type") in ENUMS["doc_type"] else "TAX_INVOICE"
    return {"schema_version": "extraction.v2", "doc_type": doc, "scope_flags": sorted(set(flags)),
            "supplier": _party(o.get("supplier")) or dict.fromkeys(PARTY_KEYS),
            "recipient": _party(o.get("recipient")) or dict.fromkeys(PARTY_KEYS), "ship_to": ship,
            "movement": {"goods_movement": mov.get("goods_movement") if isinstance(mov.get("goods_movement"), bool) else None,
                         "dispatch_state_code": _str(mov.get("dispatch_state_code"))},
            "invoice": {"number": _str(inv.get("number")), "issue_date": _date(inv.get("issue_date")),
                        "supply_date": _date(inv.get("supply_date")), "payment_book_date": _date(inv.get("payment_book_date")),
                        "payment_bank_credit_date": _date(inv.get("payment_bank_credit_date")),
                        "declared_place_of_supply_state_code": _str(inv.get("declared_place_of_supply_state_code")),
                        "reverse_charge": rc if isinstance(rc, bool) else None},
            "lines": lines,
            "other_charges": [{"label": _str(c.get("label")) or "charge", "amount": _num(c.get("amount")) or 0.0}
                              for c in (o.get("other_charges") or []) if isinstance(c, dict) and _num(c.get("amount"))],
            "totals": {k: _num(tot.get(k)) for k in prompts.EXTRACT_TEMPLATE["totals"]},
            "missing_facts": sorted(set(mfs)), "ambiguities": []}


ABSTAIN_INVALID = {"verdict": "NEEDS_REVIEW", "codes": [], "needs_review": ["EXTRACTION_INVALID"], "out_of_scope": []}


def run(split: Path, ids: list[str], arm: str, model: str | None, out: Path, seed: int = 0) -> dict:
    if arm in ("A4", "A4s") and not model:
        model = "gst-audit-a4:latest"
    eng = Engine()
    (out / "raw").mkdir(parents=True, exist_ok=True)
    rows = []
    for i, iid in enumerate(ids):
        text = (split / "texts" / f"{iid}.txt").read_text()
        meta = json.loads((split / "meta" / f"{iid}.json").read_text())
        gold_ext = json.loads((split / "clean" / f"{iid}.json").read_text())
        rawp = out / "raw" / f"{iid}.json"
        cached = json.loads(rawp.read_text()) if rawp.exists() else None
        if cached is not None and not cached.get("error"):  # transport errors are retried, never cached as results
            raw = cached
        elif arm == "A0":
            raw = {"content": json.dumps(rules_extract(text)), "wall_s": 0}
            rawp.write_text(json.dumps(raw))
        elif arm in ("A4", "A4s"):
            model_name = model or "gst-audit-a4:latest"
            prompt_text = prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text
            try:  # one user turn = the exact training prompt (SFT_SYSTEM + blank line + invoice)
                fmt = extraction_format() if arm == "A4s" else "json"  # A4s: schema-constrained decoding
                raw = chat(model_name, system="", user=prompt_text, seed=seed, fmt=fmt)
            except Exception as e:  # keep the failure as data
                raw = {"content": None, "error": repr(e)}
            raw.update(id=iid, arm=arm, model=model_name)
            rawp.write_text(json.dumps(raw))
        else:
            system = {"A1": prompts.A1_SYSTEM, "A2": prompts.A2_SYSTEM, "A3": prompts.A3_SYSTEM, "A3v2": prompts.A3V2_SYSTEM}[arm]
            try:
                raw = chat(model, system, "INVOICE TEXT:\n" + text, seed=seed)
            except Exception as e:  # keep the failure as data
                raw = {"content": None, "error": repr(e)}
            raw.update(id=iid, arm=arm, model=model)
            rawp.write_text(json.dumps(raw))
        obj, valid_json = parse_json(raw.get("content"))
        row = {"id": iid, "gold_ext": gold_ext, "gold_lab": gold_label(meta), "valid_json": valid_json,
               "heavy": len(meta["noise_ops"]) >= 3, "wall_s": raw.get("wall_s")}
        if arm in ("A0", "A3", "A3v2", "A4", "A4s"):
            raw_errs = validate_extraction(obj) if obj is not None else ["no json"]
            ext = sanitize(obj) if (obj is not None and arm != "A0") else obj
            errs = validate_extraction(ext) if ext is not None else ["no json"]
            row["schema_valid"] = not raw_errs
            row["pred_ext"] = ext if not errs else None
            row["pred_lab"] = label_of(json.loads(eng.audit(Extraction.model_validate(ext)).model_dump_json())) if not errs else ABSTAIN_INVALID
        else:
            row["score_extraction"] = False
            ok = isinstance(obj, dict) and obj.get("verdict") in prompts.VERDICTS
            row["schema_valid"] = ok
            if ok:
                obj.setdefault("findings", [])
                obj["findings"] = [f for f in obj["findings"] if isinstance(f, dict) and "code" in f] if isinstance(obj["findings"], list) else []
                for k in ("needs_review_reasons", "out_of_scope_reasons"):
                    obj[k] = [x for x in obj.get(k) or [] if isinstance(x, str)]
            row["pred_lab"] = label_of(obj) if ok else ABSTAIN_INVALID
        rows.append(row)
        if (i + 1) % 10 == 0:
            print(f"[{arm} {model}] {i + 1}/{len(ids)}", flush=True)
    res = aggregate(rows)
    walls = [r["wall_s"] for r in rows if r.get("wall_s")]
    res["mean_wall_s"] = round(sum(walls) / len(walls), 2) if walls else None
    res["manifest"] = {"arm": arm, "model": model, "split": str(split), "n_ids": len(ids), "seed": seed,
                       "prompt_hash": prompts.prompt_hash(), "prompt_hash_v2": prompts.prompt_hash_v2(), "prompt_hash_sft": prompts.prompt_hash_sft(), "engine_version": ENGINE_VERSION,
                       "python": platform.python_version(), "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
                       "ollama_version": _ollama_version()}
    (out / "metrics.json").write_text(json.dumps(res, indent=1))
    return res


def _ollama_version():
    try:
        return subprocess.run(["ollama", "--version"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True)
    ap.add_argument("--ids")
    ap.add_argument("--arm", required=True, choices=["A0", "A1", "A2", "A3", "A3v2", "A4", "A4s"])
    ap.add_argument("--model")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    split = Path(a.split)
    ids = ([l.strip() for l in open(a.ids) if l.strip()] if a.ids else sorted(p.stem for p in (split / "meta").glob("*.json")))
    r = run(split, ids, a.arm, a.model, Path(a.out))
    print(json.dumps({k: v for k, v in r.items() if not k.startswith("_") and k != "M3_per_code_f1"}, indent=1))
