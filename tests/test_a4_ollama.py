"""Tests for arm A4 with local Ollama: model allowlist, single-turn prompt format, and headroom runner integration."""
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from evaluation import llm
from evaluation import prompts
from evaluation.run_headroom import run

ROOT = Path(__file__).resolve().parents[1]


def test_a4_model_in_allowed_models():
    assert "gst-audit-a4:latest" in llm.ALLOWED_MODELS
    assert "gst-audit-a4" in llm.ALLOWED_MODELS


def test_chat_rejects_unallowed_model():
    with pytest.raises(ValueError, match="not in allowed cached set"):
        llm.chat("unallowed-model:latest", "", "hello")


def test_chat_sends_single_user_turn_when_system_is_empty():
    with patch("requests.post") as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "message": {"content": '{"schema_version": "extraction.v2"}'},
            "prompt_eval_count": 100,
            "eval_count": 50,
            "done_reason": "stop"
        }
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        res = llm.chat("gst-audit-a4:latest", system="", user="INVOICE TEXT: test invoice")

        mock_post.assert_called_once()
        sent_body = mock_post.call_args[1]["json"]
        assert sent_body["model"] == "gst-audit-a4:latest"
        assert sent_body["messages"] == [{"role": "user", "content": "INVOICE TEXT: test invoice"}]
        assert sent_body["format"] == "json"
        assert sent_body["options"]["temperature"] == 0
        assert res["content"] == '{"schema_version": "extraction.v2"}'


def test_chat_sends_system_and_user_when_system_is_provided():
    with patch("requests.post") as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "message": {"content": "{}"},
            "prompt_eval_count": 10,
            "eval_count": 5,
            "done_reason": "stop"
        }
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        llm.chat("qwen3.5:2b", system="You are a system.", user="User prompt")

        sent_body = mock_post.call_args[1]["json"]
        assert sent_body["messages"] == [
            {"role": "system", "content": "You are a system."},
            {"role": "user", "content": "User prompt"}
        ]


def test_run_headroom_a4_invokes_chat_with_sft_prompt(tmp_path):
    mock_extraction_json = {
        "schema_version": "extraction.v2",
        "doc_type": "TAX_INVOICE",
        "scope_flags": [],
        "supplier": {"name": "Test Supplier", "address": "1 Road", "gstin": "27ABCQD1234E1Z5", "state_code": "27"},
        "recipient": {"name": "Test Buyer", "address": "2 Road", "gstin": "27PQRQS5678T1Z5", "state_code": "27"},
        "ship_to": None,
        "movement": {"goods_movement": None, "dispatch_state_code": None},
        "invoice": {
            "number": "INV-123",
            "issue_date": "2026-01-15",
            "supply_date": None,
            "payment_book_date": None,
            "payment_bank_credit_date": None,
            "declared_place_of_supply_state_code": "27",
            "reverse_charge": False,
        },
        "lines": [{
            "description": "PVC Pipe",
            "hsn": "3917",
            "qty": 1.0,
            "unit": "NOS",
            "unit_price": 100.0,
            "discount": None,
            "taxable_value": 100.0,
            "cgst_rate": 9.0,
            "cgst_amount": 9.0,
            "sgst_rate": 9.0,
            "sgst_amount": 9.0,
            "utgst_rate": None,
            "utgst_amount": None,
            "igst_rate": None,
            "igst_amount": None,
        }],
        "other_charges": [],
        "totals": {
            "taxable_total": 100.0,
            "cgst_total": 9.0,
            "sgst_total": 9.0,
            "utgst_total": None,
            "igst_total": None,
            "round_off": None,
            "grand_total": 118.0,
            "amount_in_words_value": 118.0,
        },
        "missing_facts": [],
        "ambiguities": [],
    }

    import json
    with patch("evaluation.run_headroom.chat") as mock_chat:
        mock_chat.return_value = {
            "content": json.dumps(mock_extraction_json),
            "wall_s": 0.25,
            "prompt_eval_count": 250,
            "eval_count": 120,
            "done_reason": "stop"
        }

        # Run on 1 train item in a controlled test
        train_dir = ROOT / "data" / "train"
        if not train_dir.exists():
            pytest.skip("data/train not present")
        train_ids = [sorted(p.stem for p in (train_dir / "meta").glob("*.json"))[0]]

        out_dir = tmp_path / "a4_test_out"
        res = run(train_dir, train_ids, arm="A4", model=None, out=out_dir)

        mock_chat.assert_called_once()
        call_args = mock_chat.call_args
        model_called = call_args[0][0]
        assert model_called == "gst-audit-a4:latest"
        assert call_args[1]["system"] == ""
        assert call_args[1]["user"].startswith(prompts.SFT_SYSTEM + "\n\nINVOICE TEXT:\n")

        assert res["manifest"]["arm"] == "A4"
        assert res["manifest"]["model"] == "gst-audit-a4:latest"
        assert (out_dir / "metrics.json").exists()


def test_modelfile_and_import_script_exist():
    modelfile = ROOT / "Modelfile"
    assert modelfile.exists()
    content = modelfile.read_text()
    assert "FROM" in content
    assert 'PARAMETER stop "<|im_end|>"' in content
    assert "PARAMETER temperature 0" in content
    assert "<think>\n\n</think>" in content

    script = ROOT / "scripts" / "import_a4_ollama.sh"
    assert script.exists()
    assert script.stat().st_mode & 0o111  # executable


def test_kaggle_notebook_embeds_frozen_sft_prompt():
    import json as _json
    nb = _json.loads((ROOT / "kaggle" / "a4_merge_quantize.ipynb").read_text())
    src = "".join("".join(c["source"]) for c in nb["cells"])
    assert repr(prompts.SFT_SYSTEM) in src
    assert prompts.prompt_hash_sft() in src
