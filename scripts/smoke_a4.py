"""Smoke test for arm A4 on a few TRAIN items (never dev/hidden): JSON validity, exact match vs gold, speed.

usage: PYTHONPATH=src python scripts/smoke_a4.py [N]
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluation import hf_local  # noqa: E402
from evaluation.llm import parse_json  # noqa: E402
from evaluation.prompts import SFT_SYSTEM  # noqa: E402
from evaluation.run_headroom import sanitize  # noqa: E402

n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
split = ROOT / "data" / "train"
ids = sorted(p.stem for p in (split / "texts").glob("*.txt"))[:n]
t0 = time.time()
hf_local._load()
print(f"load {time.time() - t0:.1f}s on {hf_local._state['device']}", flush=True)
for iid in ids:
    gold = json.loads((split / "clean" / f"{iid}.json").read_text())
    gold["movement"]["goods_movement"] = None
    r = hf_local.generate(SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + (split / "texts" / f"{iid}.txt").read_text())
    obj, ok = parse_json(r["content"])
    same = ok and sanitize(obj) == sanitize(gold)
    print(json.dumps({"id": iid, "json_ok": ok, "exact_match_after_sanitize": same, "wall_s": r["wall_s"],
                      "in_tok": r["prompt_eval_count"], "out_tok": r["eval_count"], "done": r["done_reason"],
                      "tok_per_s": round(r["eval_count"] / r["wall_s"], 1)}), flush=True)
    if not same:
        print("  head:", (r["content"] or "")[:300].replace("\n", " "), flush=True)
