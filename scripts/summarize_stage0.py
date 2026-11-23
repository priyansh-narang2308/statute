"""Compile all Stage-0 arms into results/headroom_<date>.json with slices and paired-bootstrap CIs vs A0."""
import json, sys, time
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from evaluation.metrics import paired_bootstrap

S0 = ROOT / "results" / "stage0"
arms = sorted(p.parent.name for p in S0.glob("*/metrics.json") if p.parent.name != "tuning")
meta = {p.stem: json.loads(p.read_text()) for p in (ROOT / "data/dev/meta").glob("*.json")}
ref = {r["id"]: r["exact"] for r in json.loads((S0 / "A0_rules_subset/metrics.json").read_text())["_per_item"]}
out = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"), "primary_metric": "M4_invoice_exact", "arms": {}}
for a in arms:
    m = json.loads((S0 / a / "metrics.json").read_text())
    per = m.pop("_per_item")
    sl = defaultdict(list)
    for r in per:
        mt = meta[r["id"]]
        sl["noise_heavy" if len(mt["noise_ops"]) >= 3 else "noise_light"].append(r["exact"])
        sl["scenario:" + mt["scenario"]].append(r["exact"])
    m["slices_M4"] = {k: {"n": len(v), "M4": round(sum(v) / len(v), 4)} for k, v in sorted(sl.items())}
    p, r = m.get("M8_abstention_precision"), m.get("M8_abstention_recall")
    m["M8_abstention_f1"] = round(2 * p * r / (p + r), 4) if p and r else 0.0
    if a != "A0_rules_subset" and len(per) == len(ref) and all(x["id"] in ref for x in per):
        ids = [x["id"] for x in per]
        mine = {x["id"]: x["exact"] for x in per}
        m["vs_A0_subset_paired_bootstrap_M4"] = paired_bootstrap([ref[i] for i in ids], [mine[i] for i in ids])
    m.pop("M3_per_code_f1", None)
    out["arms"][a] = m
fn = ROOT / "results" / f"headroom_{time.strftime('%Y-%m-%d')}.json"
fn.write_text(json.dumps(out, indent=1))
print(fn.name)
hdr = ["arm", "n", "M1", "M2", "M3", "M4", "heavy", "light", "verdict", "FP", "FN", "JSON", "schema", "abstF1", "wall_s", "ΔM4 vs A0 [95% CI]"]
print(" | ".join(hdr))
for a, m in out["arms"].items():
    b = m.get("vs_A0_subset_paired_bootstrap_M4")
    print(" | ".join(str(x) for x in [a, m["n"], m["M1_field_accuracy"], m["M2_required_field_f1"], m["M3_code_macro_f1"], m["M4_invoice_exact"],
          m["slices_M4"].get("noise_heavy", {}).get("M4"), m["slices_M4"].get("noise_light", {}).get("M4"), m["verdict_accuracy"],
          m["M5_false_positive_rate"], m["M6_false_negative_rate"], m["M7_json_validity"], m["M7_schema_validity"], m["M8_abstention_f1"],
          m["mean_wall_s"], f"{b['mean_diff']} {b['ci95']}" if b else "-"]))
