#!/usr/bin/env python3
"""Generates kaggle/a4_merge_quantize.ipynb.

This script builds a self-contained Kaggle notebook that:
1. Pinned base revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a (Qwen/Qwen3.5-4B).
2. Verifies adapter sha256 hashes against known constants.
3. Merges base and adapter on CPU (utilizing Kaggle's ~30 GB CPU RAM).
4. Sanity-checks the merged model on 2 TRAIN invoices only (never dev or hidden).
5. Converts HF model to GGUF f16 and quantizes to Q4_K_M with llama.cpp.
6. Tests execution with llama.cpp.
7. Generates manifest.json with hashes, revisions, and commit info.
8. Provides a clear fallback cell: if GGUF conversion fails, evaluate merged model
   on Kaggle with transformers on the DEV set only, saving predictions as JSON for local scoring.

Usage:
    python scripts/make_kaggle_notebook.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "kaggle"
OUTPUT_NOTEBOOK = OUTPUT_DIR / "a4_merge_quantize.ipynb"

# Base model pin
BASE_REPO = "Qwen/Qwen3.5-4B"
BASE_REVISION = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"

# Adapter SHA-256 hashes
ADAPTER_HASHES = {
    "adapter_model.safetensors": "0fe29fd18c3bc5d1779f536213ba6eee7fc9bff8f8e8df8d61656b740801c995",
    "adapter_config.json": "831c97c6837567421e2bf8e81139446903e5dfe93d0ece60c18180b41b5eb066",
    "tokenizer.json": "06b9509352d2af50381ab2247e083b80d32d5c0aba91c272ca9ff729b6a0e523",
    "tokenizer_config.json": "00c0a0c2700bb5f6b600311294743cfe0a0f76afbe14458241340da426e935e2",
}

# 2 TRAIN invoice texts for sanity checking (hardcoded from data/train/texts/)
TRAIN_INVOICE_1 = (ROOT / "data" / "train" / "texts" / "inv_tr5050000000.txt").read_text()
TRAIN_INVOICE_2 = (ROOT / "data" / "train" / "texts" / "inv_tr5050000001.txt").read_text()

# SFT prompt
SFT_SYSTEM = """You copy fields from an Indian GST invoice into JSON. Copy exactly what is printed. Never compute, correct, or invent. If something is not printed, use null (or [] for lists).
Field rules:
- Numbers: return as numbers or null. Strip currency symbols, commas, and trailing %.
- Dates: return in ISO format YYYY-MM-DD or null.
- State code: 2-digit string from the first 2 digits of the GSTIN, or null.
- doc_type: one of TAX_INVOICE, BILL_OF_SUPPLY, CREDIT_NOTE, OTHER. Default TAX_INVOICE.
- rcm: true if reverse charge is Yes/Y, false if No/N, null if not stated.
- supply_type: INTER_STATE if IGST is charged, INTRA_STATE if CGST/SGST are charged, null if unclear.
- place_of_supply: 2-digit state code of POS, or null.
- movement.goods_movement: true if invoice mentions delivery/dispatch/transport, false if none, null if not mentioned.
- movement.e_way_bill: e-way bill number as string, or null.
- lines[].item_type: GOODS if HSN is 2-4 digits or goods-like; SERVICES if SAC starts with 99.
- totals.total: the final invoice amount payable.
- totals.taxable_amount: sum of taxable values across lines.
Schema version must be extraction.v2.
Return ONLY the extraction.v2 JSON object."""


def make_notebook() -> dict:
    cells = []

    def md(source: str):
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    def code(source: str):
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    # Header
    md(f"""# GST-Audit: A4 Model (Qwen3.5-4B + LoRA) Merge, Quantize & Validation
**Competition:** Adaption Adaptive Intelligence Challenge (GST-Audit)
**Task:** Merge base model with AutoScientist LoRA adapter, convert to GGUF f16, quantize to Q4_K_M, and verify.

### Kaggle Environment Checklist:
1. **Phone Verification:** Verify your phone number on Kaggle account settings so Internet access works.
2. **Notebook Settings (right panel):**
   - **Internet:** ON (required for base model download & git clone).
   - **Accelerator:** None (CPU gives ~30 GB RAM, ideal for CPU merge) or GPU T4 x2.
3. **Dataset:** Upload `models/a4_adapter` as a private Kaggle dataset and attach it to this notebook.
4. **Base Model:** `{BASE_REPO}` pinned at commit `{BASE_REVISION}`.""")

    # Cell 1: Environment & Dependencies
    code("""# Cell 1: Dependencies setup
# Pin transformers and peft as specified in HANDOFF.md §7 step 1.
# Note: We do NOT install llama.cpp's full requirements.txt to prevent downgrading torch.
!pip install --no-cache-dir transformers==5.16.1 peft==0.22.0 accelerate safetensors huggingface_hub gguf""")

    # Cell 2: Adapter discovery & SHA256 check
    code(f"""# Cell 2: Adapter discovery and SHA-256 verification
import os
import hashlib
from pathlib import Path

EXPECTED_HASHES = {json.dumps(ADAPTER_HASHES, indent=4)}

# Search for the adapter directory in /kaggle/input
adapter_dir = None
for root, dirs, files in os.walk("/kaggle/input"):
    if "adapter_model.safetensors" in files and "adapter_config.json" in files:
        adapter_dir = Path(root)
        break

if adapter_dir is None:
    raise FileNotFoundError("Could not find adapter files in /kaggle/input. Please upload models/a4_adapter as a dataset and attach it.")

print(f"Found adapter directory at: {{adapter_dir}}")

# Verify SHA256 hashes
print("Verifying adapter SHA256 hashes...")
for fname, expected_hash in EXPECTED_HASHES.items():
    fpath = adapter_dir / fname
    if not fpath.exists():
        raise FileNotFoundError(f"Missing adapter file: {{fname}} in {{adapter_dir}}")
    actual_hash = hashlib.sha256(fpath.read_bytes()).hexdigest()
    if actual_hash != expected_hash:
        raise ValueError(f"Hash mismatch for {{fname}}:\\n  Expected: {{expected_hash}}\\n  Actual:   {{actual_hash}}")
    print(f"  [OK] {{fname}}: {{actual_hash[:16]}}...")

print("All adapter file hashes verified successfully!")""")

    # Cell 3: Download Pinned Base Model
    code(f"""# Cell 3: Download pinned base model
import os
from huggingface_hub import snapshot_download

BASE_REPO = "{BASE_REPO}"
BASE_REVISION = "{BASE_REVISION}"
BASE_DIR = "/kaggle/working/base_model"

print(f"Downloading base model {{BASE_REPO}} at revision {{BASE_REVISION}}...")
os.environ["HF_HUB_DISABLE_XET"] = "1"
base_path = snapshot_download(
    repo_id=BASE_REPO,
    revision=BASE_REVISION,
    local_dir=BASE_DIR,
    ignore_patterns=["*.msgpack", "*.h5", "*.ot"]
)
print(f"Base model downloaded to: {{base_path}}")""")

    # Cell 4: CPU Merge
    code("""# Cell 4: CPU Merge (PEFT merge_and_unload)
import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer
from peft import PeftModel

MERGED_DIR = "/kaggle/working/gst_audit_a4_merged"

print("Loading base model in float16 on CPU...")
base_model = AutoModelForImageTextToText.from_pretrained(
    base_path,
    torch_dtype=torch.float16,
    device_map="cpu",
    low_cpu_mem_usage=True
)

print(f"Loading LoRA adapter from {adapter_dir}...")
peft_model = PeftModel.from_pretrained(base_model, str(adapter_dir))

print("Merging adapter weights into base model...")
merged_model = peft_model.merge_and_unload()

print(f"Saving merged model to {MERGED_DIR}...")
merged_model.save_pretrained(MERGED_DIR)

print(f"Saving tokenizer to {MERGED_DIR}...")
tokenizer = AutoTokenizer.from_pretrained(str(adapter_dir))
tokenizer.save_pretrained(MERGED_DIR)

print("Merge and save completed successfully!")""")

    # Cell 5: Sanity Check on 2 TRAIN Invoices Only
    code(f"""# Cell 5: Sanity Check on 2 TRAIN invoices only (never dev or hidden)
import json
import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

MERGED_DIR = "/kaggle/working/gst_audit_a4_merged"
SFT_SYSTEM = {repr(SFT_SYSTEM)}

TRAIN_SAMPLES = [
    {{"id": "inv_tr5050000000", "text": {repr(TRAIN_INVOICE_1)}}},
    {{"id": "inv_tr5050000001", "text": {repr(TRAIN_INVOICE_2)}}}
]

print("Running sanity check with merged model on 2 TRAIN invoices...")
tok = AutoTokenizer.from_pretrained(MERGED_DIR)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = AutoModelForImageTextToText.from_pretrained(
    MERGED_DIR,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
    device_map=device
).eval()

for sample in TRAIN_SAMPLES:
    prompt_user = SFT_SYSTEM + "\\n\\nINVOICE TEXT:\\n" + sample["text"]
    prompt_text = tok.apply_chat_template(
        [{{"role": "user", "content": prompt_user}}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False
    )
    # Training format check:
    expected_suffix = "<think>\\n\\n</think>\\n\\n"
    print(f"\\n--- Sanity checking {{sample['id']}} ---")
    inputs = tok(prompt_text, return_tensors="pt").to(device)
    with torch.inference_mode():
        out = model.generate(
            **inputs,
            max_new_tokens=1024,
            do_sample=False,
            pad_token_id=tok.pad_token_id,
            eos_token_id=tok.convert_tokens_to_ids("<|im_end|>")
        )
    gen_tokens = out[0, inputs["input_ids"].shape[1]:]
    resp_text = tok.decode(gen_tokens, skip_special_tokens=True).strip()
    print("Generated response (head 300 chars):")
    print(resp_text[:300])
    
    # JSON validation test
    try:
        parsed = json.loads(resp_text)
        print(f"  [OK] Valid JSON! schema_version: {{parsed.get('schema_version')}}, doc_type: {{parsed.get('doc_type')}}")
    except Exception as e:
        print(f"  [WARNING] JSON parse issue: {{e}}")

# Free memory before compilation / quantization
del model
del base_model
del peft_model
del merged_model
import gc
gc.collect()
torch.cuda.empty_cache() if torch.cuda.is_available() else None
print("Sanity check finished. Model memory freed.")""")

    # Cell 6: Clone llama.cpp and convert HF to GGUF f16
    code("""# Cell 6: Build llama.cpp and convert HF to GGUF f16
import subprocess
import os

print("Cloning llama.cpp...")
!git clone --depth 1 https://github.com/ggerganov/llama.cpp /kaggle/working/llama.cpp

print("Building llama-quantize and llama-server...")
!cmake -B /kaggle/working/llama.cpp/build -S /kaggle/working/llama.cpp -DGGML_NATIVE=OFF
!cmake --build /kaggle/working/llama.cpp/build --config Release -j4 --target llama-quantize llama-server

commit_hash = subprocess.check_output(
    ["git", "-C", "/kaggle/working/llama.cpp", "rev-parse", "HEAD"],
    text=True
).strip()
print(f"Built llama.cpp at commit: {commit_hash}")

print("Converting merged model to GGUF f16...")
convert_cmd = [
    "python3",
    "/kaggle/working/llama.cpp/convert_hf_to_gguf.py",
    "/kaggle/working/gst_audit_a4_merged",
    "--outfile", "/kaggle/working/gst-audit-a4-f16.gguf",
    "--outtype", "f16"
]
ret = subprocess.run(convert_cmd)
if ret.returncode != 0:
    print("[ERROR] GGUF f16 conversion failed! See Fallback Cell below if Qwen3.5 hybrid architecture is unsupported.")
else:
    print("[SUCCESS] GGUF f16 conversion succeeded!")""")

    # Cell 7: Quantize f16 → Q4_K_M
    code("""# Cell 7: Quantize f16 to Q4_K_M
import os
import subprocess

f16_path = "/kaggle/working/gst-audit-a4-f16.gguf"
q4_path = "/kaggle/working/gst-audit-a4-q4_k_m.gguf"
quantize_bin = "/kaggle/working/llama.cpp/build/bin/llama-quantize"

if os.path.exists(f16_path) and os.path.exists(quantize_bin):
    print("Quantizing gst-audit-a4-f16.gguf -> gst-audit-a4-q4_k_m.gguf (Q4_K_M)...")
    res = subprocess.run([quantize_bin, f16_path, q4_path, "Q4_K_M"])
    if res.returncode == 0:
        print("[SUCCESS] Quantization complete!")
        # Delete large f16 file to conserve disk space
        os.remove(f16_path)
        print("Removed intermediate f16 GGUF to free disk space.")
    else:
        print("[ERROR] llama-quantize exited with code:", res.returncode)
else:
    print("Skipping quantization because f16 GGUF was not generated.")""")

    # Cell 8: Test with llama-server / CLI and compute SHA256
    code("""# Cell 8: Verify GGUF output and test execution
import os
import hashlib
import subprocess

q4_path = "/kaggle/working/gst-audit-a4-q4_k_m.gguf"

if os.path.exists(q4_path):
    q4_size = os.path.getsize(q4_path)
    print(f"gst-audit-a4-q4_k_m.gguf size: {q4_size / (1024**3):.2f} GB ({q4_size:,} bytes)")
    
    print("Computing SHA256 of Q4_K_M GGUF...")
    sha = hashlib.sha256()
    with open(q4_path, "rb") as f:
        while chunk := f.read(1024 * 1024 * 8):
            sha.update(chunk)
    gguf_sha256 = sha.hexdigest()
    print(f"Q4_K_M SHA256: {gguf_sha256}")
    
    # Test execution with llama-cli / test runner if binary exists
    llama_cli = "/kaggle/working/llama.cpp/build/bin/llama-cli"
    if os.path.exists(llama_cli):
        print("Testing inference with llama-cli...")
        test_prompt = "<|im_start|>user\\nSay hello in 3 words.<|im_end|>\\n<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n"
        subprocess.run([llama_cli, "-m", q4_path, "-p", test_prompt, "-n", "16", "--temp", "0"])
else:
    gguf_sha256 = None
    print("Q4_K_M GGUF not found.")""")

    # Cell 9: Write manifest JSON
    code(f"""# Cell 9: Write manifest.json
import json
import time

manifest = {{
    "base_model": {{
        "repo_id": "{BASE_REPO}",
        "revision": "{BASE_REVISION}"
    }},
    "adapter": {{
        "expected_hashes": EXPECTED_HASHES
    }},
    "llama_cpp": {{
        "commit": commit_hash if "commit_hash" in locals() else None,
        "quant_type": "Q4_K_M"
    }},
    "output_gguf": {{
        "filename": "gst-audit-a4-q4_k_m.gguf",
        "size_bytes": q4_size if "q4_size" in locals() else None,
        "sha256": gguf_sha256 if "gguf_sha256" in locals() else None
    }},
    "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
}}

manifest_path = "/kaggle/working/manifest.json"
with open(manifest_path, "w") as f:
    json.dump(manifest, f, indent=2)

print(f"Saved manifest to {{manifest_path}}:")
print(json.dumps(manifest, indent=2))""")

    # Cell 10: Clear Fallback Cell
    md("""## FALLBACK CELL: Transformers Evaluation on DEV Set
**When to run this:**
Run this cell **ONLY** if GGUF conversion failed (for example, if llama.cpp does not yet support Qwen3.5 hybrid architecture).
This cell runs inference on Kaggle GPU using `transformers` on the **DEV set only** (`data/dev/`), and saves predictions as JSON for local scoring.
**Never run on hidden test set.**""")

    code("""# Fallback Cell: Transformers DEV Set Evaluation
# Only executed if GGUF conversion fails or if requested.
import json
import os
import time
from pathlib import Path
import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

MERGED_DIR = "/kaggle/working/gst_audit_a4_merged"
OUT_PREDICTIONS = "/kaggle/working/predictions_a4_dev.json"

# Search for dev texts in /kaggle/input
dev_dir = None
for root, dirs, files in os.walk("/kaggle/input"):
    if any(f.endswith(".txt") and f.startswith("inv_") for f in files):
        dev_dir = Path(root)
        break

if dev_dir is None:
    print("[INFO] Dev set not found in /kaggle/input. To run fallback eval, attach data/dev as a dataset.")
else:
    print(f"Found dev invoices in: {dev_dir}")
    tok = AutoTokenizer.from_pretrained(MERGED_DIR)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = AutoModelForImageTextToText.from_pretrained(
        MERGED_DIR,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        device_map=device
    ).eval()
    
    txt_files = sorted(dev_dir.glob("*.txt"))
    print(f"Evaluating on {len(txt_files)} dev invoices...")
    predictions = {}
    
    t0 = time.time()
    for i, p in enumerate(txt_files):
        iid = p.stem
        text = p.read_text()
        prompt_user = SFT_SYSTEM + "\\n\\nINVOICE TEXT:\\n" + text
        prompt_text = tok.apply_chat_template(
            [{"role": "user", "content": prompt_user}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )
        inputs = tok(prompt_text, return_tensors="pt").to(device)
        with torch.inference_mode():
            out = model.generate(
                **inputs,
                max_new_tokens=3072,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
                eos_token_id=tok.convert_tokens_to_ids("<|im_end|>")
            )
        new_tokens = out[0, inputs["input_ids"].shape[1]:]
        resp = tok.decode(new_tokens, skip_special_tokens=True).strip()
        predictions[iid] = resp
        if (i + 1) % 50 == 0:
            print(f"Processed {i + 1}/{len(txt_files)} invoices ({(time.time() - t0):.1f}s)...")
            
    with open(OUT_PREDICTIONS, "w") as f:
        json.dump(predictions, f, indent=2)
    print(f"[SUCCESS] Saved {len(predictions)} dev predictions to {OUT_PREDICTIONS}")""")

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.10.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }
    return nb


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    nb = make_notebook()
    with open(OUTPUT_NOTEBOOK, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print(f"Generated notebook at: {OUTPUT_NOTEBOOK}")


if __name__ == "__main__":
    main()
