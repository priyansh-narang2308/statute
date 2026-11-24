"""Build all local dataset splits, run Verifier B + agreement, leakage checks, freeze the Stage-0 subset.

Everything is local. data/hidden/ is gitignored and must never be uploaded.
usage: PYTHONPATH=src python scripts/build_datasets.py
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gen.generator import build  # noqa: E402
from verify.verify import verify_split  # noqa: E402
from evaluation.agree import check_split  # noqa: E402

SPLITS = [("train_dev", 1000, 101, ROOT / "data" / "train_dev"),
          ("train", 4000, 505, ROOT / "data" / "train"),  # fine-tuning split (only split ever exported for upload)
          ("dev", 600, 202, ROOT / "data" / "dev"),
          ("prompt_dev", 100, 303, ROOT / "data" / "prompt_dev"),
          ("hidden_test", 600, 909, ROOT / "data" / "hidden" / "hidden_test")]
HEADROOM_N = 120


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def split_digest(d: Path) -> str:
    h = hashlib.sha256()
    for sub in ("texts", "clean", "meta"):
        for p in sorted((d / sub).glob("*")):
            h.update(p.name.encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def main():
    manifest = {"splits": {}}
    keys = defaultdict(dict)  # split -> {text_hash/inv_key: id}
    for name, n, seed, d in SPLITS:
        if not (d / "meta").exists() or len(list((d / "meta").glob("*.json"))) != n:
            build(name, n, seed, d)
        v = verify_split(d)
        a = check_split(d)
        ag = json.loads((d / "agreement.json").read_text())
        quarantined = sorted(x["id"] for x in ag["disagreements"])
        (d / "quarantine.txt").write_text("\n".join(quarantined))
        metas = [json.loads(p.read_text()) for p in sorted((d / "meta").glob("*.json"))]
        stats = {"n": len(metas), "verify": v, "agreement": a, "quarantined": len(quarantined),
                 "scenario": dict(Counter(m["scenario"] for m in metas)),
                 "verdict": dict(Counter(m["intended_verdict"] for m in metas)),
                 "finding_codes": dict(Counter(f.split("@")[0] for m in metas for f in m["intended_findings"])),
                 "needs_review": dict(Counter(x for m in metas for x in m["intended_needs_review"])),
                 "out_of_scope": dict(Counter(x for m in metas for x in m["intended_out_of_scope"])),
                 "label_set": dict(Counter(m["template_id"][0] for m in metas)),
                 "line_format": dict(Counter(m["template_id"][2] for m in metas)),
                 "heavy_noise": sum(len(m["noise_ops"]) >= 3 for m in metas),
                 "seed": seed, "generator_version": metas[0]["generator_version"],
                 "digest_sha256": split_digest(d)}
        for p in sorted((d / "texts").glob("*.txt")):
            keys[name][hashlib.sha256(" ".join(p.read_text().split()).encode()).hexdigest()] = p.stem
        for p in sorted((d / "clean").glob("*.json")):
            c = json.loads(p.read_text())
            keys[name + ":inv"][(c["supplier"]["gstin"], c["invoice"]["number"])] = p.stem
            for party in ("supplier", "recipient"):
                g = c[party]["gstin"]
                if g:
                    keys[name + ":gstin"][g] = p.stem
        manifest["splits"][name] = stats
        print(name, json.dumps({k: stats[k] for k in ("n", "verify", "agreement", "quarantined")}))

    # leakage: identical normalised text, identical (supplier GSTIN, invoice no), shared GSTINs across splits
    names = [s[0] for s in SPLITS]
    leak = {}
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            leak[f"{x}|{y}"] = {
                "identical_text": len(set(keys[x]) & set(keys[y])),
                "same_supplier_gstin_and_invoice_no": len(set(keys[x + ":inv"]) & set(keys[y + ":inv"]) - {(None, None)}),
                "shared_gstin": len(set(keys[x + ":gstin"]) & set(keys[y + ":gstin"])),
            }
    manifest["leakage"] = leak

    # frozen Stage-0 subset of dev: stratified by scenario, excluding quarantined
    dev = ROOT / "data" / "dev"
    q = set((dev / "quarantine.txt").read_text().split())
    by = defaultdict(list)
    for p in sorted((dev / "meta").glob("*.json")):
        m = json.loads(p.read_text())
        if m["id"] not in q:
            by[m["scenario"]].append(m["id"])
    rng = random.Random(4242)
    total = sum(len(v) for v in by.values())
    chosen = []
    for scen, ids in sorted(by.items()):
        k = max(4, round(HEADROOM_N * len(ids) / total))
        chosen += rng.sample(ids, min(k, len(ids)))
    chosen = sorted(chosen)[:HEADROOM_N] if len(chosen) > HEADROOM_N else sorted(chosen)
    (dev / "headroom_ids.txt").write_text("\n".join(chosen))
    manifest["headroom_subset"] = {"n": len(chosen), "sha256": sha(dev / "headroom_ids.txt"), "rng_seed": 4242,
                                   "scenario": dict(Counter(json.loads((dev / "meta" / f"{i}.json").read_text())["scenario"] for i in chosen))}
    (ROOT / "data" / "MANIFEST.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps({"leakage": leak, "headroom": manifest["headroom_subset"]}, indent=1))


if __name__ == "__main__":
    main()
