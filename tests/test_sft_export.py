"""Safeguards on the fine-tuning export (scripts/export_sft.py) and the frozen prompts."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "export_sft.py"


def _load_export():
    spec = importlib.util.spec_from_file_location("export_sft", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("split", ["dev", "prompt_dev", "hidden_test", "hidden/hidden_test"])
def test_export_refuses_evaluation_splits(split):
    r = subprocess.run([sys.executable, str(SCRIPT), "--split", split], capture_output=True, text=True,
                       env={"PYTHONPATH": str(ROOT / "src"), "PATH": ""}, cwd=ROOT)
    assert r.returncode != 0 and "refusing" in (r.stderr + r.stdout)


def test_holdout_pairs_are_normalised_and_complete():
    m = _load_export()
    assert m.HOLDOUT_STATE_PAIRS == {("27", "29"), ("08", "24"), ("32", "33")}
    for s, r in [("24", "08"), ("08", "24"), ("33", "32"), ("29", "27")]:
        clean = {"supplier": {"gstin": s + "ABCQD1234E1Z5"}, "recipient": {"gstin": r + "ABCQD1234E1Z5"}}
        assert m.state_pair(clean) in m.HOLDOUT_STATE_PAIRS


def test_generator_reserved_pair_bug_is_documented_not_silently_changed():
    """Two generator entries are unsorted, so the generator only withholds 27-29. Changing the constant
    would regenerate every split; if someone fixes it, the dataset manifest must be rebuilt too."""
    from gen.generator import RESERVED_STATE_PAIRS
    assert ("24", "08") in RESERVED_STATE_PAIRS and ("33", "32") in RESERVED_STATE_PAIRS


def test_sft_prompt_has_rules_but_no_example():
    from evaluation.prompts import A3V2_SYSTEM, SFT_SYSTEM
    assert "EXAMPLE INVOICE" not in SFT_SYSTEM and "EXAMPLE OUTPUT" not in SFT_SYSTEM
    assert SFT_SYSTEM.endswith("Return ONLY the extraction.v2 JSON object.")
    rules = SFT_SYSTEM[: -len("Return ONLY the extraction.v2 JSON object.")]
    assert A3V2_SYSTEM.startswith(rules)


def test_frozen_prompt_hashes():
    """Stage-0 results cite these hashes; A4 must be evaluated with SFT@8e8d734a16eb."""
    from evaluation.prompts import prompt_hash_sft, prompt_hash_v2
    if not (ROOT / "data" / "prompt_dev" / "texts" / "inv_pr3030000004.txt").exists():
        pytest.skip("prompt_dev not built (A3v2 embeds its example)")
    assert prompt_hash_v2() == "5a0e1fbd4cd1"
    assert prompt_hash_sft() == "8e8d734a16eb"


def test_local_sft_file_if_present_has_no_holdout_pairs_or_eval_ids():
    f = ROOT / "data" / "sft" / "train_extraction.jsonl"
    if not f.exists():
        pytest.skip("SFT file not exported locally")
    m = _load_export()
    from evaluation.prompts import SFT_SYSTEM
    for line in f.open():
        row = json.loads(line)
        assert row["id"].startswith("inv_tr")
        assert row["messages"][0]["content"] == SFT_SYSTEM
        assert m.state_pair(json.loads(row["messages"][2]["content"])) not in m.HOLDOUT_STATE_PAIRS


def test_local_prompt_completion_file_if_present_matches_adaption_columns():
    f = ROOT / "data" / "sft" / "train_extraction_pc.jsonl"
    if not f.exists():
        pytest.skip("prompt/completion file not exported locally")
    m = _load_export()
    from evaluation.prompts import SFT_SYSTEM
    for line in f.open():
        row = json.loads(line)
        assert set(row) == {"id", "prompt", "completion"} and row["id"].startswith("inv_tr")
        assert row["prompt"].startswith(SFT_SYSTEM + "\n\nINVOICE TEXT:\n")
        gold = json.loads(row["completion"])
        assert gold["schema_version"] == "extraction.v2"
        assert m.state_pair(gold) not in m.HOLDOUT_STATE_PAIRS


def test_a4_inference_prompt_matches_training_rows():
    """A4 is evaluated on exactly what it was trained on: one user turn holding the uploaded prompt,
    then the assistant turn opened with an empty think block (as the adapter's template renders it)."""
    adapter = ROOT / "models" / "a4_adapter"
    if not (adapter / "tokenizer_config.json").exists():
        pytest.skip("A4 adapter not downloaded locally")
    from transformers import AutoTokenizer
    from evaluation.prompts import SFT_SYSTEM
    tok = AutoTokenizer.from_pretrained(adapter, local_files_only=True)
    user = SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + "TAX INVOICE\nInvoice No: X-1"
    text = tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    assert text == "<|im_start|>user\n" + user + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    pc = ROOT / "data" / "sft" / "train_extraction_pc.jsonl"
    if pc.exists():
        row = json.loads(pc.open().readline())
        txt = (ROOT / "data" / "train" / "texts" / f"{row['id']}.txt").read_text()
        assert row["prompt"] == SFT_SYSTEM + "\n\nINVOICE TEXT:\n" + txt
