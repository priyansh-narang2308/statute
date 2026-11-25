"""Audit pipeline for the local app: invoice text -> extraction.v2 -> engine -> explained report.

Readers (how invoice text becomes structured facts):
  rules        regex parser (A0). Instant, no model.
  <ollama tag> a local Ollama model from READERS below, only if already present in `ollama list`.
Nothing leaves this machine: Ollama is called on localhost only, and no model is ever pulled.
"""
from __future__ import annotations

import json
import time

import requests

from evaluation import prompts
from evaluation.llm import OLLAMA, parse_json
from evaluation.rules_parser import extract as rules_extract
from evaluation.run_headroom import sanitize
from gst_audit import ENGINE_VERSION
from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

from .explain import explain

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
    return {"reader": reader, "extraction": ext, "audit": audit, "explained": explain(audit, ext or {}),
            "timing_ms": {"read": round(t_read * 1000, 1), "audit": round(t_audit * 1000, 1)}, "reader_meta": meta}
