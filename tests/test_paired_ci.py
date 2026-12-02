import json

from evaluation.paired_ci import paired


def _arm(tmp_path, name, vals):
    d = tmp_path / name
    d.mkdir()
    (d / "metrics.json").write_text(json.dumps({"_per_item": [{"id": f"i{k}", "exact": v, "verdict_ok": v} for k, v in enumerate(vals)]}))
    return d


def test_paired_delta_and_ci_bracket_the_mean(tmp_path):
    a = _arm(tmp_path, "a", [False] * 50 + [True] * 50)
    b = _arm(tmp_path, "b", [True] * 90 + [False] * 10)
    r = paired(a, b, b=2000)
    assert r["n"] == 100 and r["base"] == 0.5 and r["new"] == 0.9 and r["delta"] == 0.4
    lo, hi = r["delta_ci95"]
    assert lo <= 0.4 <= hi and lo > 0


def test_only_shared_ids_are_compared(tmp_path):
    a = _arm(tmp_path, "a", [True] * 10)
    b = _arm(tmp_path, "b", [False] * 4)
    assert paired(a, b, b=200)["n"] == 4
