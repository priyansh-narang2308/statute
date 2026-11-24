"""Prepare (NOT upload) the SFT file: invoice text -> extraction.v2 JSON, with the short SFT prompt.

Only the training split is exported. dev / prompt_dev / hidden_test are refused.
Rows are excluded if they are quarantined, or if the supplier/recipient state pair is one the
hidden test holds out (see HOLDOUT_STATE_PAIRS), so the hidden test's state-pair slice stays
unseen in training.

usage: PYTHONPATH=src python scripts/export_sft.py [--split train] [--format chat|prompt_completion] [--n N]
       -> data/sft/<split>_extraction[_pc].jsonl + matching .manifest.json

Formats:
  chat               {"id", "messages": [system, user, assistant]} (generic SFT tooling)
  prompt_completion  {"id", "prompt", "completion"}: what Adaption AutoScientist reads. Its
                     column_mapping silently ignores a chat column, so chat data must not be uploaded.
                     prompt = SFT_SYSTEM + blank line + "INVOICE TEXT:\n" + text.
LOCAL ONLY. Uploading is Adaption operation P2 and needs explicit approval.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluation.prompts import SFT_SYSTEM, prompt_hash_sft  # noqa: E402
from gen.generator import RESERVED_STATE_PAIRS  # noqa: E402

EXPORTABLE = {"train", "train_dev"}
# The generator compares *sorted* pairs against RESERVED_STATE_PAIRS, but two of its three entries are
# written unsorted ("24","08") and ("33","32"), so only 27-29 is actually withheld from non-hidden
# splits. The generator is left byte-stable (fixing it would change every split); exporting filters
# on the normalised pairs instead.
HOLDOUT_STATE_PAIRS = {tuple(sorted(p)) for p in RESERVED_STATE_PAIRS}


def state_pair(clean: dict) -> tuple:
    s = (clean["supplier"].get("gstin") or "")[:2]
    r = (clean["recipient"].get("gstin") or "")[:2]
    return tuple(sorted((s, r)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="train")
    ap.add_argument("--format", choices=["chat", "prompt_completion"], default="chat")
    ap.add_argument("--n", type=int, default=0)
    a = ap.parse_args()
    if a.split not in EXPORTABLE:
        sys.exit(f"refusing to export split {a.split!r}: only {sorted(EXPORTABLE)} may be exported")
    src = ROOT / "data" / a.split
    out = ROOT / "data" / "sft"
    out.mkdir(exist_ok=True)
    q = set((src / "quarantine.txt").read_text().split()) if (src / "quarantine.txt").exists() else set()
    suffix = "" if a.format == "chat" else "_pc"
    dest = out / f"{a.split}_extraction{suffix}.jsonl"
    excluded = Counter()
    verdicts = Counter()
    rows = 0
    with open(dest, "w") as f:
        for p in sorted((src / "texts").glob("*.txt")):
            if p.stem in q:
                excluded["quarantined"] += 1
                continue
            gold = json.loads((src / "clean" / f"{p.stem}.json").read_text())
            if state_pair(gold) in HOLDOUT_STATE_PAIRS:
                excluded["holdout_state_pair"] += 1
                continue
            gold["movement"]["goods_movement"] = None  # never printed -> not learnable; do not teach guessing
            user = "INVOICE TEXT:\n" + p.read_text()
            target = json.dumps(gold, ensure_ascii=False)
            if a.format == "chat":
                row = {"id": p.stem, "messages": [{"role": "system", "content": SFT_SYSTEM},
                                                  {"role": "user", "content": user},
                                                  {"role": "assistant", "content": target}]}
            else:
                row = {"id": p.stem, "prompt": SFT_SYSTEM + "\n\n" + user, "completion": target}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            verdicts[json.loads((src / "meta" / f"{p.stem}.json").read_text())["intended_verdict"]] += 1
            rows += 1
            if a.n and rows >= a.n:
                break
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    manifest = {"file": dest.name, "split": a.split, "format": a.format, "rows": rows, "sha256": digest, "bytes": dest.stat().st_size,
                "system_prompt": f"SFT@{prompt_hash_sft()}", "target": "extraction.v2 JSON (no verdicts)",
                "excluded": dict(excluded), "holdout_state_pairs": sorted(HOLDOUT_STATE_PAIRS),
                "verdict_mix_of_source_items": dict(verdicts),
                "status": "LOCAL ONLY. Not uploaded. Upload = Adaption operation P2, needs explicit approval."}
    (out / f"{a.split}_extraction{suffix}.manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
