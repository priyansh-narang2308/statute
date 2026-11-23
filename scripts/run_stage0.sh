#!/bin/bash
# Stage-0 headroom: cached local models only. Resumable (raw outputs are cached per item).
set -u
cd "$(dirname "$0")/.."
export PYTHONPATH=src
IDS=data/dev/headroom_ids.txt
OUT=results/stage0
python -m evaluation.run_headroom --split data/dev --arm A0 --out $OUT/A0_rules_fulldev > $OUT/logs/A0_full.log 2>&1
python -m evaluation.run_headroom --split data/dev --ids $IDS --arm A0 --out $OUT/A0_rules_subset > $OUT/logs/A0_subset.log 2>&1
for M in qwen3.5:2b gemma4:e2b; do
  for A in A2 A1 A3; do
    python -m evaluation.run_headroom --split data/dev --ids $IDS --arm $A --model $M --out "$OUT/${A}_${M//[:.]/_}" > "$OUT/logs/${A}_${M//[:.]/_}.log" 2>&1
  done
done
echo DONE > $OUT/logs/ALL_DONE
