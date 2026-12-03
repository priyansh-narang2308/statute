"""Local Ollama client (no network beyond localhost). Raw responses are always preserved by the caller."""
from __future__ import annotations

import json
import time

import requests

OLLAMA = "http://localhost:11434"
ALLOWED_MODELS = {"qwen3.5:2b", "gemma4:e2b", "gst-audit-a4:latest", "gst-audit-a4"}  # cached / local models only; never pull


def _inline_refs(node, defs):
    if isinstance(node, dict):
        if "$ref" in node:
            return _inline_refs(defs[node["$ref"].split("/")[-1]], defs)
        return {k: _inline_refs(v, defs) for k, v in node.items() if k not in ("$defs", "$id", "title", "description")}
    if isinstance(node, list):
        return [_inline_refs(v, defs) for v in node]
    return node


def extraction_format() -> dict:
    """extraction.v2 JSON schema with $refs inlined, for Ollama constrained decoding (format=<schema>)."""
    from gst_audit.schema import extraction_schema
    s = extraction_schema()
    return _inline_refs(s, s.get("$defs", {}))


def chat(model: str, system: str, user: str, seed: int = 0, num_ctx: int = 8192, timeout: int = 600,
         fmt: "str | dict" = "json") -> dict:
    if model not in ALLOWED_MODELS:
        raise ValueError(f"model {model} not in allowed cached set")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}] if system else [{"role": "user", "content": user}]
    body = {"model": model, "stream": False, "think": False, "format": fmt, "keep_alive": "30m",
            "options": {"temperature": 0, "seed": seed, "num_ctx": num_ctx, "num_predict": 3072},
            "messages": messages}
    t0 = time.time()
    r = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=timeout)
    r.raise_for_status()
    j = r.json()
    return {"content": j.get("message", {}).get("content", ""), "wall_s": round(time.time() - t0, 2),
            "prompt_eval_count": j.get("prompt_eval_count"), "eval_count": j.get("eval_count"),
            "done_reason": j.get("done_reason")}


def parse_json(s: str):
    try:
        return json.loads(s), True
    except (json.JSONDecodeError, TypeError):
        a, b = (s or "").find("{"), (s or "").rfind("}")
        if a >= 0 and b > a:
            try:
                return json.loads(s[a:b + 1]), True
            except json.JSONDecodeError:
                pass
    return None, False
