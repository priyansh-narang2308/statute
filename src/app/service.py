"""Audit pipeline for the local app: invoice text -> extraction.v2 -> engine -> explained report.

Readers (how invoice text becomes structured facts):
  rules        regex parser (A0). Instant, no model.
  <ollama tag> a local Ollama model from READERS below, only if already present in `ollama list`.
Nothing leaves this machine: Ollama is called on localhost only, and no model is ever pulled.
"""
from __future__ import annotations

import json
import time

from typing import Any
import requests

from evaluation import prompts
from evaluation.llm import OLLAMA, parse_json
from evaluation.rules_parser import extract as rules_extract
from evaluation.run_headroom import sanitize
from gst_audit import ENGINE_VERSION
from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

from .drc01a import generate_drc01a_notice
from .explain import explain
from .penalties import calculate_financial_exposure

MAX_CHARS = 20_000
# Model readers the app may use, with the exact prompt each was built/evaluated with.
READERS = {
    "gemma4:e2b": {"label": "gemma4:e2b (untuned, prompt A3v2)", "prompt": "A3V2"},
    "gst-audit-a4:latest": {"label": "Fine-tuned Qwen3.5-4B (A4)", "prompt": "SFT"},
}

# Real invoices carry real GSTINs, so the app turns off the synthetic-data guard used for the benchmark.
ENGINE = Engine(config=Config(fictional_mode=False))


def installed_ollama_models(timeout: float = 1.0) -> set[str]:
    try:
        r = requests.get(f"{OLLAMA}/api/tags", timeout=timeout)
        r.raise_for_status()
        return {m["name"] for m in r.json().get("models", [])}
    except Exception:
        return set()


def available_readers() -> list[dict]:
    out = [{"id": "rules", "label": "Rules (regex, instant)", "available": True}]
    have = installed_ollama_models()
    for tag, info in READERS.items():
        out.append({"id": tag, "label": info["label"], "available": tag in have})
    return out


def _model_extract(text: str, tag: str) -> tuple[dict | None, dict]:
    if tag not in READERS:
        raise ValueError(f"unknown reader {tag!r}")
    if tag not in installed_ollama_models():
        raise ValueError(f"{tag} is not installed in Ollama")
    if READERS[tag]["prompt"] == "SFT":  # fine-tuned: one user turn, exactly as trained
        messages = [{"role": "user", "content": prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + text}]
    else:
        messages = [{"role": "system", "content": prompts.A3V2_SYSTEM},
                    {"role": "user", "content": "INVOICE TEXT:\n" + text}]
    body = {"model": tag, "stream": False, "think": False, "format": "json", "keep_alive": "5m",
            "options": {"temperature": 0, "seed": 0, "num_ctx": 8192, "num_predict": 3072}, "messages": messages}
    r = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=300)
    r.raise_for_status()
    content = r.json().get("message", {}).get("content", "")
    obj, _ = parse_json(content)
    return obj, {"raw_chars": len(content)}


def audit_text(text: str, reader: str = "rules") -> dict:
    text = (text or "").strip()
    if not text:
        raise ValueError("Paste the invoice text first.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Invoice text is too long ({len(text):,} characters; limit {MAX_CHARS:,}).")
    t0 = time.perf_counter()
    if reader == "rules":
        obj, meta = rules_extract(text), {}
    else:
        obj, meta = _model_extract(text, reader)
    t_read = time.perf_counter() - t0

    ext = None
    if obj is not None:
        ext = obj if not validate_extraction(obj) else sanitize(obj)
        if validate_extraction(ext):
            ext = None
    t1 = time.perf_counter()
    if ext is None:
        audit = {"schema_version": "audit_output.v2", "engine_version": ENGINE_VERSION, "verdict": "NEEDS_REVIEW",
                 "tax_type": "UNDETERMINED", "findings": [], "needs_review_reasons": ["EXTRACTION_INVALID"],
                 "out_of_scope_reasons": [], "assumptions": [], "unassessed_particulars": []}
    else:
        audit = json.loads(ENGINE.audit(Extraction.model_validate(ext)).model_dump_json())
    t_audit = time.perf_counter() - t1
    penalties = calculate_financial_exposure(audit, ext or {})
    drc01a = generate_drc01a_notice(audit, ext or {}, penalties) if audit.get("verdict") == "ISSUES_FOUND" else None
    return {"reader": reader, "extraction": ext, "audit": audit, "explained": explain(audit, ext or {}),
            "penalties": penalties, "drc01a": drc01a,
            "timing_ms": {"read": round(t_read * 1000, 1), "audit": round(t_audit * 1000, 1)}, "reader_meta": meta}


def audit_compare(text: str, reader_a: str = "rules", reader_b: str = "gst-audit-a4:latest") -> dict:
    """Runs two distinct readers on the same invoice text and performs deep comparative analysis."""
    res_a = audit_text(text, reader_a)
    res_b = audit_text(text, reader_b)

    aud_a, aud_b = res_a.get("audit") or {}, res_b.get("audit") or {}
    ext_a, ext_b = res_a.get("extraction") or {}, res_b.get("extraction") or {}
    pen_a, pen_b = res_a.get("penalties") or {}, res_b.get("penalties") or {}

    verd_a, verd_b = aud_a.get("verdict"), aud_b.get("verdict")
    exp_a = pen_a.get("total_exposure_inr", 0.0)
    exp_b = pen_b.get("total_exposure_inr", 0.0)

    # Granular comparison of extracted legal particulars
    diffs = []

    def _cmp_field(path: str, label: str, va: Any, vb: Any):
        match = (va == vb) or (va is None and vb is None)
        diffs.append({"field": path, "label": label, "val_a": va, "val_b": vb, "match": match})

    sup_a = ext_a.get("supplier") or {}
    sup_b = ext_b.get("supplier") or {}
    _cmp_field("supplier.gstin", "Supplier GSTIN", sup_a.get("gstin"), sup_b.get("gstin"))
    _cmp_field("supplier.name", "Supplier Name", sup_a.get("name"), sup_b.get("name"))

    rec_a = ext_a.get("recipient") or {}
    rec_b = ext_b.get("recipient") or {}
    _cmp_field("recipient.gstin", "Recipient GSTIN", rec_a.get("gstin"), rec_b.get("gstin"))
    _cmp_field("recipient.name", "Recipient Name", rec_a.get("name"), rec_b.get("name"))

    inv_a = ext_a.get("invoice") or {}
    inv_b = ext_b.get("invoice") or {}
    _cmp_field("invoice.number", "Invoice Number", inv_a.get("number"), inv_b.get("number"))
    _cmp_field("invoice.issue_date", "Invoice Date", inv_a.get("issue_date"), inv_b.get("issue_date"))
    _cmp_field("invoice.place_of_supply", "Place of Supply",
               inv_a.get("declared_place_of_supply_state_code"), inv_b.get("declared_place_of_supply_state_code"))

    lines_a = ext_a.get("lines") or []
    lines_b = ext_b.get("lines") or []
    _cmp_field("lines.count", "Item Line Count", len(lines_a), len(lines_b))

    tot_a = ext_a.get("totals") or {}
    tot_b = ext_b.get("totals") or {}
    _cmp_field("totals.taxable_total", "Taxable Total", tot_a.get("taxable_total"), tot_b.get("taxable_total"))
    _cmp_field("totals.grand_total", "Grand Total", tot_a.get("grand_total"), tot_b.get("grand_total"))

    findings_a = aud_a.get("findings", [])
    findings_b = aud_b.get("findings", [])

    verdict_match = (verd_a == verd_b)
    mismatches = [d for d in diffs if not d["match"]]

    if verdict_match:
        if not mismatches:
            summary = f"Full consensus: Both readers produced verdict {verd_a} with matching extracted particulars."
        else:
            summary = f"Concordant verdict: Both readers concluded {verd_a}, but differed on {len(mismatches)} extracted fields."
    else:
        summary = f"Divergence detected: Reader A ({reader_a}) concluded {verd_a} while Reader B ({reader_b}) concluded {verd_b}."

    return {
        "reader_a": res_a,
        "reader_b": res_b,
        "comparison": {
            "verdict_match": verdict_match,
            "verdict_a": verd_a,
            "verdict_b": verd_b,
            "findings_count_a": len(findings_a),
            "findings_count_b": len(findings_b),
            "exposure_a_inr": exp_a,
            "exposure_b_inr": exp_b,
            "exposure_diff_inr": round(abs(exp_a - exp_b), 2),
            "extraction_diffs": diffs,
            "mismatch_count": len(mismatches),
            "summary": summary,
        },
    }
