"""Local runner for arm A4: Qwen3.5-4B base + the AutoScientist LoRA adapter, via transformers + peft.

Offline only: both directories must already be on disk (models/, gitignored). Nothing is fetched.
The prompt is rebuilt exactly as it was trained: AutoScientist turned each prompt/completion row into
one user message (prompt) and one assistant message (completion), rendered by the adapter's chat
template with an empty <think></think> block. So generation uses a single user turn with
enable_thinking=False, greedy decoding.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

ROOT = Path(__file__).resolve().parents[2]
BASE_DIR = ROOT / "models" / "qwen3_5_4b_base"
ADAPTER_DIR = ROOT / "models" / "a4_adapter"
MODEL_ID = "a4:qwen3.5-4b-lora-5f7ec2d2"

_state: dict = {}


def _load():
    if "model" in _state:
        return _state
    import torch
    from peft import PeftModel
    from transformers import AutoModelForImageTextToText

    for d in (BASE_DIR, ADAPTER_DIR):
        if not d.exists():
            raise FileNotFoundError(f"{d} missing (local-only; download needs approval)")
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = tokenizer()
    base = AutoModelForImageTextToText.from_pretrained(BASE_DIR, dtype=torch.bfloat16, local_files_only=True)
    model = PeftModel.from_pretrained(base, ADAPTER_DIR, local_files_only=True).merge_and_unload()
    model.to(device).eval()
    _state.update(tok=tok, model=model, device=device, torch=torch)
    return _state


def tokenizer():
    if "tok" not in _state:
        from transformers import AutoTokenizer
        _state["tok"] = AutoTokenizer.from_pretrained(ADAPTER_DIR, local_files_only=True)
    return _state["tok"]


def build_prompt_text(user: str) -> str:
    return tokenizer().apply_chat_template([{"role": "user", "content": user}], tokenize=False,
                                        add_generation_prompt=True, enable_thinking=False)


def generate(user: str, max_new_tokens: int = 3072) -> dict:
    s = _load()
    tok, model, torch = s["tok"], s["model"], s["torch"]
    text = build_prompt_text(user)
    enc = tok(text, return_tensors="pt").to(s["device"])
    t0 = time.time()
    with torch.inference_mode():
        out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                             eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"), pad_token_id=tok.pad_token_id)
    new = out[0, enc["input_ids"].shape[1]:]
    hit_eos = bool(len(new)) and int(new[-1]) == tok.convert_tokens_to_ids("<|im_end|>")
    return {"content": tok.decode(new, skip_special_tokens=True).strip(), "wall_s": round(time.time() - t0, 2),
            "prompt_eval_count": int(enc["input_ids"].shape[1]), "eval_count": int(len(new)),
            "done_reason": "stop" if hit_eos else "length"}
