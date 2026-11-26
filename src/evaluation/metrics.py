"""Stage-0 metrics. Gold = generator clean sidecar (extraction) + agreed label (meta == verify).

M1 field exact-match accuracy (names/addresses fuzzy >= 0.85, money abs tol 0.01)
M2 required-field presence F1 (Rule 46 fields: present-vs-null agreement)
M3 finding-code macro-F1 (over codes; per-invoice code sets)
M4 invoice exact (verdict + finding set + review/oos reason sets)
M5 false-positive rate: gold PASS -> predicted ISSUES_FOUND
M6 false-negative rate: gold ISSUES_FOUND -> predicted PASS_CHECKED_SUBSET
M7 JSON/schema validity
M8 abstention: precision/recall of {NEEDS_REVIEW, OUT_OF_SCOPE} vs gold
M9 noise delta: M4 on heavy-noise (>=3 ops) minus light-noise items
Plus verdict accuracy and paired bootstrap CIs (in compare()).
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from difflib import SequenceMatcher

FUZZY = {"name", "address", "description"}
SKIP = {"goods_movement", "schema_version"}  # goods_movement is never printed on the document
REQUIRED = ["supplier.name", "supplier.address", "supplier.gstin", "recipient.name", "recipient.address", "recipient.gstin",
            "invoice.number", "invoice.issue_date", "invoice.reverse_charge", "invoice.declared_place_of_supply_state_code"]
ABSTAIN = {"NEEDS_REVIEW", "OUT_OF_SCOPE"}


def _flat(o, pre=""):
    out = {}
    if isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP or k in ("missing_facts", "ambiguities"):
                continue
            out.update(_flat(v, f"{pre}{k}."))
    elif isinstance(o, list):
        if pre.endswith("scope_flags."):
            out[pre[:-1]] = tuple(sorted(o))
        else:
            out[pre + "len"] = len(o)
            for i, v in enumerate(o):
                out.update(_flat(v, f"{pre}{i}."))
    else:
        out[pre[:-1]] = o
    return out


def _norm(s):
    return " ".join(str(s).lower().split())


def field_eq(path, g, p):
    if g is None or p is None:
        return g is None and p is None
    leaf = path.rsplit(".", 1)[-1]
    if leaf in FUZZY:
        return SequenceMatcher(None, _norm(g), _norm(p)).ratio() >= 0.85
    if isinstance(g, (int, float)) and not isinstance(g, bool):
        try:
            return abs(float(g) - float(p)) <= 0.011
        except (TypeError, ValueError):
            return False
    return _norm(g) == _norm(p)


def extraction_scores(gold: dict, pred: dict | None):
    gf = _flat(gold)
    if pred is None:
        return {"fields": len(gf), "correct": 0, "req_tp": 0, "req_fp": 0, "req_fn": sum(gf.get(k) is not None for k in REQUIRED)}
    pf = _flat(pred)
    correct = sum(field_eq(k, v, pf.get(k)) for k, v in gf.items())
    tp = fp = fn = 0
    for k in REQUIRED:
        gp, pp = gf.get(k) is not None, pf.get(k) is not None
        tp += gp and pp
        fp += pp and not gp
        fn += gp and not pp
    return {"fields": len(gf), "correct": correct, "req_tp": tp, "req_fp": fp, "req_fn": fn}


def label_of(audit: dict | None) -> dict | None:
    if audit is None:
        return None
    return {"verdict": audit.get("verdict"),
            "codes": sorted({f["code"] if isinstance(f, dict) else str(f).split("@")[0] for f in audit.get("findings", [])}),
            "needs_review": sorted(set(audit.get("needs_review_reasons", []))),
            "out_of_scope": sorted(set(audit.get("out_of_scope_reasons", [])))}


def gold_label(meta: dict) -> dict:
    return {"verdict": meta["intended_verdict"], "codes": sorted({f.split("@")[0] for f in meta["intended_findings"]}),
            "needs_review": sorted(meta["intended_needs_review"]), "out_of_scope": sorted(meta["intended_out_of_scope"])}


def aggregate(rows: list[dict]) -> dict:
    """rows: {id, gold_ext, pred_ext|None, gold_lab, pred_lab|None, valid_json, schema_valid, heavy}"""
    n = len(rows)
    ex = Counter()
    code_tp, code_fp, code_fn = Counter(), Counter(), Counter()
    m = Counter()
    per_item = []
    for r in rows:
        if "gold_ext" in r and r.get("score_extraction", True):
            s = extraction_scores(r["gold_ext"], r.get("pred_ext"))
            ex.update(s)
        g, p = r["gold_lab"], r["pred_lab"]
        pv = p["verdict"] if p else None
        gc, pc = set(g["codes"]), set(p["codes"]) if p else set()
        for c in gc | pc:
            code_tp[c] += c in gc and c in pc
            code_fp[c] += c in pc and c not in gc
            code_fn[c] += c in gc and c not in pc
        exact = bool(p) and p == g
        vok = pv == g["verdict"]
        m["verdict_ok"] += vok
        m["exact"] += exact
        m["valid_json"] += r.get("valid_json", True)
        m["schema_valid"] += r.get("schema_valid", True)
        m["gold_pass"] += g["verdict"] == "PASS_CHECKED_SUBSET"
        m["fp"] += g["verdict"] == "PASS_CHECKED_SUBSET" and pv == "ISSUES_FOUND"
        m["gold_issues"] += g["verdict"] == "ISSUES_FOUND"
        m["fn"] += g["verdict"] == "ISSUES_FOUND" and pv == "PASS_CHECKED_SUBSET"
        m["gold_abs"] += g["verdict"] in ABSTAIN
        m["pred_abs"] += pv in ABSTAIN
        m["abs_tp"] += g["verdict"] in ABSTAIN and pv in ABSTAIN
        m["heavy_n"] += r["heavy"]
        m["heavy_exact"] += r["heavy"] and exact
        m["light_exact"] += (not r["heavy"]) and exact
        per_item.append({"id": r["id"], "exact": exact, "verdict_ok": vok})
    codes = sorted(set(code_tp) | set(code_fp) | set(code_fn))
    f1s = {}
    for c in codes:
        tp, fp, fn = code_tp[c], code_fp[c], code_fn[c]
        f1s[c] = round(2 * tp / (2 * tp + fp + fn), 4) if (2 * tp + fp + fn) else 1.0
    # Include ALL codes in macro average — pure FP codes (gold=0, fp>0) must
    # penalise the score, not be silently dropped.
    gold_codes = codes  # was: [c for c in codes if code_tp[c] + code_fn[c] > 0]
    rt, rf, rn = ex["req_tp"], ex["req_fp"], ex["req_fn"]
    light_n = n - m["heavy_n"]
    return {
        "n": n,
        "M1_field_accuracy": round(ex["correct"] / ex["fields"], 4) if ex["fields"] else None,
        "M2_required_field_f1": round(2 * rt / (2 * rt + rf + rn), 4) if (2 * rt + rf + rn) else None,
        "M3_code_macro_f1": round(sum(f1s[c] for c in gold_codes) / len(gold_codes), 4) if gold_codes else None,
        "M3_per_code_f1": f1s,
        "M4_invoice_exact": round(m["exact"] / n, 4),
        "verdict_accuracy": round(m["verdict_ok"] / n, 4),
        "M5_false_positive_rate": round(m["fp"] / m["gold_pass"], 4) if m["gold_pass"] else None,
        "M6_false_negative_rate": round(m["fn"] / m["gold_issues"], 4) if m["gold_issues"] else None,
        "M7_json_validity": round(m["valid_json"] / n, 4),
        "M7_schema_validity": round(m["schema_valid"] / n, 4),
        "M8_abstention_precision": round(m["abs_tp"] / m["pred_abs"], 4) if m["pred_abs"] else None,
        "M8_abstention_recall": round(m["abs_tp"] / m["gold_abs"], 4) if m["gold_abs"] else None,
        "M9_noise_delta_exact": (round(m["heavy_exact"] / m["heavy_n"] - m["light_exact"] / light_n, 4)
                                  if m["heavy_n"] and light_n else None),
        "_per_item": per_item,
    }


def paired_bootstrap(a: list[bool], b: list[bool], iters=2000, seed=0):
    """Return mean(b - a) and 95% CI over items (paired)."""
    rng = random.Random(seed)
    n = len(a)
    diffs = [int(y) - int(x) for x, y in zip(a, b)]
    stats = []
    for _ in range(iters):
        s = [diffs[rng.randrange(n)] for _ in range(n)]
        stats.append(sum(s) / n)
    stats.sort()
    return {"mean_diff": round(sum(diffs) / n, 4), "ci95": [round(stats[int(0.025 * iters)], 4), round(stats[int(0.975 * iters)], 4)]}
