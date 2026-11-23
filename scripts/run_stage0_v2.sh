#!/bin/bash
# Stage-0 run 2: A3v2 (prompt frozen after tuning on prompt_dev only) + retry of transport-failed items.
set -u
cd "$(dirname "$0")/.."
export PYTHONPATH=src
IDS=data/dev/headroom_ids.txt
OUT=results/stage0
python -m evaluation.run_headroom --split data/dev --ids $IDS --arm A3 --model gemma4:e2b --out $OUT/A3_gemma4_e2b > $OUT/logs/A3_gemma4_e2b_retry.log 2>&1
for M in gemma4:e2b qwen3.5:2b; do
  python -m evaluation.run_headroom --split data/dev --ids $IDS --arm A3v2 --model $M --out "$OUT/A3v2_${M//[:.]/_}" > "$OUT/logs/A3v2_${M//[:.]/_}.log" 2>&1
done
echo DONE > $OUT/logs/V2_DONE
