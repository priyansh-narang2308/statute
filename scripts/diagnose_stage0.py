"""Failure analysis for Stage-0 arms: field-level misses, verdict confusion, engine codes driving errors."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from evaluation.metrics import _flat, field_eq, gold_label, label_of
from evaluation.llm import parse_json
from evaluation.run_headroom import sanitize
from gst_audit.engine import Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction

eng = Engine(); split = ROOT / "data/dev"
out = {}
for arm in sys.argv[1:]:
    d = ROOT / "results/stage0" / arm
    miss, conf, fp_codes, raw_err = Counter(), Counter(), Counter(), Counter()
    for p in sorted((d / "raw").glob("*.json")):
        raw = json.loads(p.read_text()); iid = p.stem
        gold = json.loads((split / "clean" / f"{iid}.json").read_text())
        gl = gold_label(json.loads((split / "meta" / f"{iid}.json").read_text()))
        obj, ok = parse_json(raw.get("content"))
        if arm.startswith(("A0", "A3")):
            if obj is None: conf[(gl["verdict"], "NO_JSON")] += 1; continue
            for e in (validate_extraction(obj) or [])[:3]: raw_err[str(e)[:70]] += 1
            ext = sanitize(obj) if arm.startswith("A3") else obj
            if validate_extraction(ext): conf[(gl["verdict"], "INVALID")] += 1; continue
            gf, pf = _flat(gold), _flat(ext)
            for k, v in gf.items():
                if not field_eq(k, v, pf.get(k)): miss[".".join("#" if x.isdigit() else x for x in k.split("."))] += 1
            pl = label_of(json.loads(eng.audit(Extraction.model_validate(ext)).model_dump_json()))
        else:
            pl = label_of(obj) if isinstance(obj, dict) else None
        pv = pl["verdict"] if pl else "INVALID"
        conf[(gl["verdict"], pv)] += 1
        if pl:
            for c in set(pl["codes"]) - set(gl["codes"]): fp_codes[c] += 1
    out[arm] = {"verdict_confusion(gold->pred)": {f"{a}->{b}": n for (a, b), n in sorted(conf.items())},
                "top_field_misses": miss.most_common(15), "spurious_codes": fp_codes.most_common(10),
                "raw_schema_errors": raw_err.most_common(8)}
(ROOT / "results/stage0/diagnosis.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
