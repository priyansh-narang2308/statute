"""Verifier B: runs the deterministic engine on the generator's clean sidecars.

INDEPENDENCE RULES (enforced by tests/test_independence.py):
  * must not import `gen`
  * reads only <split>/clean/*.json - never <split>/meta/
Writes <split>/verify/<id>.json (audit_output.v2).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from gst_audit.engine import Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction


def verify_split(split_dir: Path) -> dict:
    eng = Engine()
    out = split_dir / "verify"
    out.mkdir(exist_ok=True)
    n = bad = 0
    for p in sorted((split_dir / "clean").glob("*.json")):
        obj = json.loads(p.read_text())
        errs = validate_extraction(obj)
        if errs:
            bad += 1
            (out / p.name).write_text(json.dumps({"schema_errors": errs}))
            continue
        audit = eng.audit(Extraction.model_validate(obj))
        (out / p.name).write_text(audit.model_dump_json(indent=1))
        n += 1
    return {"verified": n, "schema_invalid": bad}


if __name__ == "__main__":
    print(verify_split(Path(sys.argv[1])))
