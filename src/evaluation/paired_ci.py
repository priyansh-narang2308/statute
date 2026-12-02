"""Paired bootstrap 95% CIs for two arms scored on the same invoice IDs.

usage: python -m evaluation.paired_ci results/stage1/A0_rules_hidden_v2 results/stage1/A4_gst_audit_a4_hidden_v2
Reads `_per_item` from each arm's metrics.json; uses only IDs present in both.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path


def _load(d: Path) -> dict:
    return {r["id"]: r for r in json.loads((Path(d) / "metrics.json").read_text())["_per_item"]}


def _ci(xs: list[float], b: int, seed: int) -> tuple[float, float]:
    r = random.Random(seed)
    n = len(xs)
    means = sorted(sum(xs[r.randrange(n)] for _ in range(n)) / n for _ in range(b))
    return round(means[int(0.025 * b)], 4), round(means[int(0.975 * b) - 1], 4)


def paired(base_dir, new_dir, key: str = "exact", b: int = 10000, seed: int = 0) -> dict:
    a, c = _load(base_dir), _load(new_dir)
    ids = sorted(set(a) & set(c))
    if not ids:
        raise ValueError("no shared ids")
    xa = [float(a[i][key]) for i in ids]
    xc = [float(c[i][key]) for i in ids]
    diff = [y - x for x, y in zip(xa, xc)]
    return {"metric": key, "n": len(ids),
            "base": round(sum(xa) / len(ids), 4), "base_ci95": _ci(xa, b, seed),
            "new": round(sum(xc) / len(ids), 4), "new_ci95": _ci(xc, b, seed + 1),
            "delta": round(sum(diff) / len(ids), 4), "delta_ci95": _ci(diff, b, seed + 2)}


if __name__ == "__main__":
    out = {k: paired(sys.argv[1], sys.argv[2], key=k) for k in ("exact", "verdict_ok")}
    print(json.dumps(out, indent=1))
