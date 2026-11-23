"""Agreement checker: the ONLY component that reads both generator meta and verifier output.

Arithmetic codes must agree 100%; any disagreement quarantines the item.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ARITH = {"LINE_ARITHMETIC_ERROR", "TAX_AMOUNT_ERROR", "TOTAL_ARITHMETIC_ERROR"}


def label_of(audit: dict) -> dict:
    return {
        "verdict": audit["verdict"],
        "findings": sorted({f"{f['code']}@{f['line_index']}" for f in audit["findings"]}),
        "needs_review": sorted(set(audit["needs_review_reasons"])),
        "out_of_scope": sorted(set(audit["out_of_scope_reasons"])),
    }


def check_split(split_dir: Path) -> dict:
    stats = Counter()
    disagreements = []
    for mp in sorted((split_dir / "meta").glob("*.json")):
        meta = json.loads(mp.read_text())
        ver = json.loads((split_dir / "verify" / mp.name).read_text())
        if "schema_errors" in ver:
            stats["schema_invalid"] += 1
            disagreements.append({"id": mp.stem, "why": "schema", "detail": ver["schema_errors"][:3]})
            continue
        got = label_of(ver)
        want = {"verdict": meta["intended_verdict"],
                "findings": sorted(f.replace("@None", "@None") for f in meta["intended_findings"]),
                "needs_review": meta["intended_needs_review"], "out_of_scope": meta["intended_out_of_scope"]}
        arith_got = {f for f in got["findings"] if f.split("@")[0] in ARITH}
        arith_want = {f for f in want["findings"] if f.split("@")[0] in ARITH}
        stats["n"] += 1
        stats["arith_agree"] += arith_got == arith_want
        ok = got == want
        stats["full_agree"] += ok
        if not ok:
            disagreements.append({"id": mp.stem, "scenario": meta["scenario"], "want": want, "got": got})
    res = dict(stats)
    res["arith_agreement_rate"] = round(stats["arith_agree"] / max(stats["n"], 1), 4)
    res["full_agreement_rate"] = round(stats["full_agree"] / max(stats["n"], 1), 4)
    (split_dir / "agreement.json").write_text(json.dumps({"summary": res, "disagreements": disagreements}, indent=1))
    return res


if __name__ == "__main__":
    print(check_split(Path(sys.argv[1])))
