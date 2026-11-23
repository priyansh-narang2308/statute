"""JSON Schema generation (from the pydantic models) and validation.

python -m gst_audit.schema --write   # regenerates docs/schemas/*.schema.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema

from .models import Audit, Extraction

SCHEMA_DIR = Path(__file__).resolve().parents[2] / "docs" / "schemas"


def extraction_schema() -> dict:
    s = Extraction.model_json_schema()
    s["$id"] = "gst-audit/extraction.v2"
    return s


def audit_schema() -> dict:
    s = Audit.model_json_schema()
    s["$id"] = "gst-audit/audit_output.v2"
    return s


_validator = None


def validate_extraction(obj) -> list[str]:
    """Return a list of JSON-Schema error messages (empty = valid)."""
    global _validator
    if _validator is None:
        _validator = jsonschema.Draft202012Validator(extraction_schema())
    return [f"{'/'.join(map(str, e.path))}: {e.message}" for e in _validator.iter_errors(obj)]


if __name__ == "__main__":
    if "--write" in sys.argv:
        SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
        (SCHEMA_DIR / "extraction.v2.schema.json").write_text(json.dumps(extraction_schema(), indent=2))
        (SCHEMA_DIR / "audit_output.v2.schema.json").write_text(json.dumps(audit_schema(), indent=2))
        print("written", SCHEMA_DIR)
