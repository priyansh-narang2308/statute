"""Prepare (NOT upload) an SFT file: invoice text -> extraction.v2 JSON, using the A3v2 system prompt.

Only train_dev is exported. dev / prompt_dev / hidden_test are never exported.
usage: PYTHONPATH=src python scripts/export_sft.py [--n N]  -> data/sft/train_dev_extraction.jsonl
"""
import argparse, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from evaluation.prompts import A3V2_SYSTEM, prompt_hash_v2

ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=0); a = ap.parse_args()
src = ROOT / "data" / "train_dev"; out = ROOT / "data" / "sft"; out.mkdir(exist_ok=True)
q = set((src / "quarantine.txt").read_text().split()) if (src / "quarantine.txt").exists() else set()
rows = 0
with open(out / "train_dev_extraction.jsonl", "w") as f:
    for p in sorted((src / "texts").glob("*.txt")):
        if p.stem in q:
            continue
        gold = json.loads((src / "clean" / f"{p.stem}.json").read_text())
        gold["movement"]["goods_movement"] = None  # never printed -> not learnable; do not teach guessing
        f.write(json.dumps({"id": p.stem, "messages": [
            {"role": "system", "content": A3V2_SYSTEM},
            {"role": "user", "content": "INVOICE TEXT:\n" + p.read_text()},
            {"role": "assistant", "content": json.dumps(gold, ensure_ascii=False)}]}, ensure_ascii=False) + "\n")
        rows += 1
        if a.n and rows >= a.n:
            break
d = hashlib.sha256((out / "train_dev_extraction.jsonl").read_bytes()).hexdigest()
(out / "README.txt").write_text(f"rows={rows} sha256={d} prompt=A3v2@{prompt_hash_v2()}\nLOCAL ONLY. Not uploaded. Upload needs explicit approval (operation P2).\n")
print(rows, d[:16])
