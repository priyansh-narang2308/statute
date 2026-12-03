#!/usr/bin/env python3
"""Build the unseen-layout stress set: synthetic invoices in 8 text layouts never used in train/dev/hidden.

Facts and labels come from the same generator as every other split (fresh seed); only the text layout differs
(src/gen/render_ood.py). Output stays local and gitignored under data/hidden/ood_layouts.
usage: PYTHONPATH=src python scripts/build_ood_layouts.py [n] [seed]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evaluation.agree import check_split  # noqa: E402
from gen.generator import Gen  # noqa: E402
from gen.render_ood import render_ood  # noqa: E402
from verify.verify import verify_split  # noqa: E402

OUT = ROOT / "data" / "hidden" / "ood_layouts"


def main(n: int = 100, seed: int = 7171) -> None:
    g = Gen(seed, "ood_layouts")
    g.renderer = render_ood
    for sub in ("texts", "clean", "meta"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    for k in range(n):
        text, facts, meta = g.make(k)
        iid = f"inv_ood{seed % 1000:03d}{k:05d}"
        meta.update(id=iid, seed=seed)
        (OUT / "texts" / f"{iid}.txt").write_text(text)
        (OUT / "clean" / f"{iid}.json").write_text(json.dumps(facts, indent=1))
        (OUT / "meta" / f"{iid}.json").write_text(json.dumps(meta, indent=1))
    v = verify_split(OUT)
    a = check_split(OUT)
    metas = [json.loads(p.read_text()) for p in sorted((OUT / "meta").glob("*.json"))]
    print(json.dumps({"n": len(metas), "verify": v, "agreement": a,
                      "layouts": dict(Counter(m["template_id"][:2] for m in metas)),
                      "verdict": dict(Counter(m["intended_verdict"] for m in metas))}, indent=1))


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:3]))
