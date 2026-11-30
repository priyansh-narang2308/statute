"""Local web app (src/app): API behaviour, sample verdicts, explanations coverage, money impact."""
import asyncio
import json
import re
from pathlib import Path

import httpx
import pytest

from app import explain, service
from app.server import app

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = json.loads((ROOT / "src" / "app" / "samples" / "index.json").read_text())


class _Client:
    """Sync wrapper over httpx's ASGI transport (the bundled starlette TestClient predates this httpx)."""

    def _call(self, method, url, **kw):
        async def go():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
                return await c.request(method, url, **kw)
        return asyncio.run(go())

    def get(self, url):
        return self._call("GET", url)

    def post(self, url, json=None):
        return self._call("POST", url, json=json)


client = _Client()


def _audit(text, reader="rules"):
    return client.post("/api/audit", json={"text": text, "reader": reader})


def test_index_and_info():
    assert client.get("/").status_code == 200
    info = client.get("/api/info").json()
    assert info["engine_version"] and info["rules_version"].startswith("rate_table@")
    assert info["readers"][0] == {"id": "rules", "label": "Rules (regex, instant)", "available": True}


@pytest.mark.parametrize("s", SAMPLES, ids=[s["id"] for s in SAMPLES])
def test_sample_gets_its_intended_verdict(s):
    text = client.get(f"/api/samples/{s['id']}").json()["text"]
    r = _audit(text)
    assert r.status_code == 200
    assert r.json()["audit"]["verdict"] == s["expected_verdict"]


def test_wrong_rate_sample_reports_rupee_impact():
    text = client.get("/api/samples/wrong-rate").json()["text"]
    x = _audit(text).json()["explained"]
    # IGST 5% charged on taxable 6,18,400 where 18% applies: (18 - 5) % of 6,18,400 = 80,392
    assert x["rate_impact_inr"] == 80392.0
    assert x["findings"][0]["title"] == "Wrong GST rate for this item"


def test_unknown_sample_is_404():
    assert client.get("/api/samples/../../etc/passwd").status_code == 404
    assert client.get("/api/samples/nope").status_code == 404


@pytest.mark.parametrize("payload,status", [
    ({"text": "   "}, 400),
    ({"text": "x" * (service.MAX_CHARS + 1)}, 400),
    ({"text": "x" * (service.MAX_CHARS + 2)}, 422),
    ({"text": "TAX INVOICE", "reader": "llama-unknown"}, 400),
])
def test_bad_requests_are_rejected(payload, status):
    assert client.post("/api/audit", json=payload).status_code == status


def test_uninstalled_model_reader_is_refused(monkeypatch):
    monkeypatch.setattr(service, "installed_ollama_models", lambda timeout=1.0: set())
    r = _audit("TAX INVOICE", reader="gst-audit-a4:latest")
    assert r.status_code == 400 and "not installed" in r.json()["detail"]


def test_unreadable_text_abstains_instead_of_guessing():
    r = _audit("hello, this is not an invoice").json()
    assert r["audit"]["verdict"] in {"NEEDS_REVIEW", "ISSUES_FOUND"}
    assert r["audit"]["verdict"] != "PASS_CHECKED_SUBSET"


def test_every_engine_code_has_a_plain_language_explanation():
    src = "".join((ROOT / "src" / "gst_audit" / f).read_text() for f in ("engine.py", "pos.py", "tos.py", "rates.py"))
    finding_codes = set(re.findall(r'c\.add\("([A-Z0-9_]+)"', src))
    assert finding_codes <= set(explain.FINDINGS), finding_codes - set(explain.FINDINGS)
    docs = (ROOT / "docs" / "RULES.md").read_text()
    review = re.findall(r"^- `([A-Z_]+)`", docs.split("## Needs-review reasons")[1].split("##")[0], re.M)
    oos = re.findall(r"^- `([A-Z_]+)`", docs.split("## Out-of-scope reasons")[1].split("##")[0], re.M)
    assumptions = re.findall(r"^- `([A-Z_]+)`", docs.split("## Reported assumptions")[1], re.M)
    assert set(review) <= set(explain.REVIEW)
    assert set(oos) <= set(explain.OUT_OF_SCOPE)
    assert set(assumptions) <= set(explain.ASSUMPTIONS)
    from gst_audit.engine import UNASSESSED
    assert set(UNASSESSED) <= set(explain.UNASSESSED)


def test_money_impact_sign_and_missing_data():
    ext = {"lines": [{"taxable_value": 1000.0}]}
    f = {"code": "RATE_MISMATCH_FOR_HSN_AND_DATE", "line_index": 0, "field": "cgst_rate", "expected": "9.0", "found": "6.0"}
    assert explain.money_impact(f, ext) == 30.0
    assert explain.money_impact({**f, "expected": "6.0", "found": "9.0"}, ext) == -30.0
    assert explain.money_impact(f, {"lines": [{"taxable_value": None}]}) is None
    assert explain.money_impact({**f, "code": "TAX_AMOUNT_ERROR"}, ext) is None


def test_penalties_on_clean_invoice():
    text = client.get("/api/samples/clean").json()["text"]
    res = _audit(text).json()
    pen = res["penalties"]
    assert pen["status"] == "COMPLIANT"
    assert pen["total_exposure_inr"] == 0.0
    assert pen["itc_disallowed_inr"] == 0.0
    assert pen["tax_shortfall_inr"] == 0.0
    assert pen["interest_exposure_inr"] == 0.0
    assert pen["penalty_risk_inr"] == 0.0


def test_penalties_on_wrong_rate():
    text = client.get("/api/samples/wrong-rate").json()["text"]
    res = _audit(text).json()
    pen = res["penalties"]
    assert pen["status"] == "ASSESSED"
    assert pen["tax_shortfall_inr"] == 80392.0
    assert pen["interest_exposure_inr"] > 0.0
    assert pen["penalty_risk_inr"] >= 10000.0
    expected_total = round(
        pen["itc_disallowed_inr"] + pen["tax_shortfall_inr"] + pen["interest_exposure_inr"] + pen["penalty_risk_inr"], 2
    )
    assert pen["total_exposure_inr"] == expected_total
    assert any("s.73" in prov for prov in pen["provisions_invoked"])
    assert any("s.50(1)" in prov for prov in pen["provisions_invoked"])


def test_penalties_on_bad_gstin():
    text = client.get("/api/samples/bad-gstin").json()["text"]
    res = _audit(text).json()
    pen = res["penalties"]
    assert pen["status"] == "ASSESSED"
    assert pen["itc_disallowed_inr"] > 0.0
    assert any("s.16(2)(a)" in prov for prov in pen["provisions_invoked"])


def test_compare_endpoint_same_reader():
    text = client.get("/api/samples/clean").json()["text"]
    r = client.post("/api/compare", json={"text": text, "reader_a": "rules", "reader_b": "rules"})
    assert r.status_code == 200
    j = r.json()
    assert j["comparison"]["verdict_match"] is True
    assert j["comparison"]["mismatch_count"] == 0
    assert j["comparison"]["exposure_diff_inr"] == 0.0
    assert "Full consensus" in j["comparison"]["summary"]


def test_compare_endpoint_uninstalled_reader(monkeypatch):
    monkeypatch.setattr(service, "installed_ollama_models", lambda timeout=1.0: set())
    text = client.get("/api/samples/clean").json()["text"]
    r = client.post("/api/compare", json={"text": text, "reader_a": "rules", "reader_b": "gst-audit-a4:latest"})
    assert r.status_code == 400
    assert "not installed" in r.json()["detail"]


def test_drc01a_notice_on_wrong_rate_sample():
    text = client.get("/api/samples/wrong-rate").json()["text"]
    res = _audit(text).json()
    assert res["audit"]["verdict"] == "ISSUES_FOUND"
    drc = res["drc01a"]
    assert drc is not None
    assert drc["form"] == "FORM GST DRC-01A"
    assert drc["rule_reference"] == "See Rule 142(1A)"
    assert "DRC-01A/STATUTE/" in drc["reference_number"]
    assert len(drc["tax_ascertained_table"]) >= 1
    assert drc["total_demand_inr"] > 0
    assert any("Section 73" in g["head"] for g in drc["grounds_of_summary"])


def test_drc01a_notice_on_bad_gstin_sample():
    text = client.get("/api/samples/bad-gstin").json()["text"]
    res = _audit(text).json()
    drc = res["drc01a"]
    assert drc is not None
    assert any("Section 16(2)" in g["head"] for g in drc["grounds_of_summary"])


def test_drc01a_api_endpoint():
    text = client.get("/api/samples/wrong-rate").json()["text"]
    r = client.post("/api/notice/drc01a", json={"text": text, "reader": "rules"})
    assert r.status_code == 200
    drc = r.json()
    assert drc["form"] == "FORM GST DRC-01A"
    assert drc["part"] == "PART A"
    assert "DRC-01A/STATUTE/" in drc["reference_number"]
    assert drc["total_demand_inr"] > 0

