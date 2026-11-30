"""Local web app for GST-Audit. Binds to 127.0.0.1 only; invoices never leave this machine.

run: PYTHONPATH=src uvicorn app.server:app --host 127.0.0.1 --port 8765
"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from gst_audit import ENGINE_VERSION
from gst_audit.rates import RateTable

from . import service

HERE = Path(__file__).resolve().parent
SAMPLES = json.loads((HERE / "samples" / "index.json").read_text())
SAMPLE_IDS = {s["id"] for s in SAMPLES}

app = FastAPI(title="GST-Audit", docs_url=None, redoc_url=None, openapi_url=None)


class AuditRequest(BaseModel):
    text: str = Field(..., max_length=service.MAX_CHARS + 1)
    reader: str = "rules"


class CompareRequest(BaseModel):
    text: str = Field(..., max_length=service.MAX_CHARS + 1)
    reader_a: str = "rules"
    reader_b: str = "gst-audit-a4:latest"


@app.get("/")
def index():
    return FileResponse(HERE / "static" / "index.html")


@app.get("/api/info")
def info():
    return {"engine_version": ENGINE_VERSION, "rules_version": RateTable().version,
            "readers": service.available_readers(), "max_chars": service.MAX_CHARS}


@app.get("/api/samples")
def samples():
    return SAMPLES


@app.get("/api/samples/{sample_id}")
def sample(sample_id: str):
    if sample_id not in SAMPLE_IDS:
        raise HTTPException(404, "unknown sample")
    return {"id": sample_id, "text": (HERE / "samples" / f"{sample_id}.txt").read_text()}


@app.post("/api/audit")
def audit(req: AuditRequest):
    try:
        return service.audit_text(req.text, req.reader)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:  # e.g. Ollama not running
        raise HTTPException(502, f"Reader failed: {e.__class__.__name__}: {e}")


@app.post("/api/compare")
def compare(req: CompareRequest):
    try:
        return service.audit_compare(req.text, req.reader_a, req.reader_b)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Comparison failed: {e.__class__.__name__}: {e}")


@app.post("/api/notice/drc01a")
def notice_drc01a(req: AuditRequest):
    try:
        res = service.audit_text(req.text, req.reader)
        audit = res.get("audit") or {}
        ext = res.get("extraction") or {}
        pen = res.get("penalties") or {}
        from .drc01a import generate_drc01a_notice
        return generate_drc01a_notice(audit, ext, pen)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Notice generation failed: {e.__class__.__name__}: {e}")
