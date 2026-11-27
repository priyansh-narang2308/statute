#!/usr/bin/env bash
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

URL_FILE="/tmp/gguf_signed_url.txt"
TARGET="models/gst-audit-a4-q4_k_m.gguf"
EXPECTED_BYTES=2741241632

mkdir -p models

while true; do
    CUR_BYTES=$(stat -f%z "$TARGET" 2>/dev/null || echo 0)
    if (( CUR_BYTES >= EXPECTED_BYTES )); then
        echo "Download complete! ($CUR_BYTES bytes)"
        break
    fi
    echo "Resuming download at $CUR_BYTES bytes..."
    curl -L -C - \
        --speed-time 15 \
        --speed-limit 50000 \
        --connect-timeout 20 \
        --retry 5 \
        --retry-delay 2 \
        --retry-connrefused \
        -o "$TARGET" \
        "$(cat "$URL_FILE")" || true
    sleep 1
done

echo "Verifying SHA-256..."
shasum -a 256 "$TARGET"
