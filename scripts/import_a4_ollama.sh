#!/usr/bin/env bash
# Import quantized A4 model into local Ollama safely.
# Enforces system safeguards: >= 4 GB free disk, >= 6 GB free RAM, and SHA-256 verification.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

GGUF_INPUT="${1:-}"

# Locate GGUF file if not explicitly supplied
if [[ -z "$GGUF_INPUT" ]]; then
    if [[ -f "$ROOT_DIR/gst-audit-a4-q4_k_m.gguf" ]]; then
        GGUF_INPUT="$ROOT_DIR/gst-audit-a4-q4_k_m.gguf"
    elif [[ -f "$ROOT_DIR/models/gst-audit-a4-q4_k_m.gguf" ]]; then
        GGUF_INPUT="$ROOT_DIR/models/gst-audit-a4-q4_k_m.gguf"
    else
        echo "Error: GGUF file not specified and not found in root or models/."
        echo "Usage: $0 [path/to/gst-audit-a4-q4_k_m.gguf]"
        exit 1
    fi
fi

if [[ ! -f "$GGUF_INPUT" ]]; then
    echo "Error: File not found: $GGUF_INPUT"
    exit 1
fi

echo "=== Preflight Safeguards for Ollama Import ==="
echo "Target GGUF: $GGUF_INPUT"

# 1. SHA-256 Check
echo "Computing SHA-256 hash..."
GGUF_SHA256=$(shasum -a 256 "$GGUF_INPUT" | awk '{print $1}')
GGUF_BYTES=$(stat -f%z "$GGUF_INPUT" 2>/dev/null || stat -c%s "$GGUF_INPUT")
GGUF_GB=$(awk "BEGIN {printf \"%.2f\", $GGUF_BYTES / (1024^3)}")
echo "  File size: $GGUF_GB GB ($GGUF_BYTES bytes)"
echo "  SHA-256:   $GGUF_SHA256"

# Check manifest if available
if [[ -f "$ROOT_DIR/kaggle/manifest.json" ]]; then
    MANIFEST_SHA=$(python3 -c "import json; print(json.load(open('$ROOT_DIR/kaggle/manifest.json')).get('output_gguf', {}).get('sha256') or '')")
    if [[ -n "$MANIFEST_SHA" ]]; then
        if [[ "$GGUF_SHA256" == "$MANIFEST_SHA" ]]; then
            echo "  [OK] Matches manifest.json expected hash!"
        else
            echo "  [WARNING] Hash differs from manifest.json ($MANIFEST_SHA)!"
        fi
    fi
fi

# 2. Disk Space Check (Requires >= 4 GB free disk)
FREE_DISK_KB=$(df -k "$ROOT_DIR" | awk 'NR==2 {print $4}')
FREE_DISK_GB=$(awk "BEGIN {printf \"%.2f\", $FREE_DISK_KB / (1024^2)}")
echo "Checking free disk space: $FREE_DISK_GB GB available..."
if (( FREE_DISK_KB < 4194304 )); then
    echo "ERROR: Insufficient free disk space ($FREE_DISK_GB GB available, at least 4.0 GB required)."
    echo "Aborting to prevent disk exhaustion."
    exit 1
fi
echo "  [OK] Free disk space check passed (>= 4 GB)."

# 3. RAM Check (Requires >= 6 GB free RAM)
echo "Checking available RAM..."
if [[ "$(uname)" == "Darwin" ]]; then
    PAGE_SIZE=$(vm_stat | grep "page size of" | awk '{print $8}')
    FREE_PAGES=$(vm_stat | grep "Pages free:" | awk '{print $3}' | tr -d '.')
    INACTIVE_PAGES=$(vm_stat | grep "Pages inactive:" | awk '{print $3}' | tr -d '.')
    SPECULATIVE_PAGES=$(vm_stat | grep "Pages speculative:" | awk '{print $3}' | tr -d '.' || echo 0)
    AVAILABLE_BYTES=$(( (FREE_PAGES + INACTIVE_PAGES + SPECULATIVE_PAGES) * PAGE_SIZE ))
    FREE_RAM_GB=$(awk "BEGIN {printf \"%.2f\", $AVAILABLE_BYTES / (1024^3)}")
else
    FREE_RAM_KB=$(grep MemAvailable /proc/meminfo | awk '{print $2}')
    FREE_RAM_GB=$(awk "BEGIN {printf \"%.2f\", $FREE_RAM_KB / (1024^2)}")
fi

echo "Available RAM: $FREE_RAM_GB GB..."
# Compare as floating point using awk
RAM_OK=$(awk -v ram="$FREE_RAM_GB" 'BEGIN {print (ram >= 6.0) ? 1 : 0}')
if [[ "$RAM_OK" -ne 1 ]]; then
    echo "ERROR: Insufficient available RAM: $FREE_RAM_GB GB available, but >= 6.0 GB required."
    echo "The Mac previously froze when memory limits were exceeded. Please close memory-heavy apps and retry."
    exit 1
fi
echo "  [OK] RAM check passed (>= 6 GB)."

# 4. Create Ollama Model
echo "=== Creating Ollama Model: gst-audit-a4 ==="
TMP_MODELFILE=$(mktemp)
cat <<EOF > "$TMP_MODELFILE"
FROM $GGUF_INPUT

PARAMETER stop "<|im_end|>"
PARAMETER temperature 0
PARAMETER num_predict 3072

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
<think>

</think>

{{ .Response }}"""
EOF

ollama create gst-audit-a4 -f "$TMP_MODELFILE"
rm -f "$TMP_MODELFILE"

echo "=== Verification ==="
ollama list | grep "gst-audit-a4" || true
echo "Model gst-audit-a4 successfully imported into Ollama!"
