# Phase 3 · 01: Stage 0 headroom results (local, zero credits)

Run date: 23–24 Nov 2026. Every number below comes from script output:
- `results/headroom_2026-11-24.json` (written by `scripts/summarize_stage0.py`)
- `results/stage0/diagnosis.json` (written by `scripts/diagnose_stage0.py`)

Raw model responses are in `results/stage0_raw.tar.gz` (1,560 files, sha256 `e4b3c4a5…b914161`).

## Setup
- **Data:** frozen 120-invoice stratified subset of `dev`, listed in `data/dev/headroom_ids.txt`.
  - A0 was also run on the full 600-invoice dev set.
  - The subset is 120 rather than 600 because each extraction call takes about 18–32 s locally. This is a deviation from protocol 06 §5, which specifies the full dev set.
- **Models:** cached only, nothing downloaded.
  - `gemma4:e2b`: 5.1B total parameters, Q4_K_M.
  - `qwen3.5:2b`: 2.3B, Q8_0.
- **Decoding:** temperature 0, seed 0, JSON mode, thinking off.
- **Arms:**

  | Arm | What it does |
  |---|---|
  | A0 | Regex rules → engine |
  | A1 | Model audits end-to-end, minimal prompt |
  | A2 | Model audits end-to-end, with rules + verified rate rows + an example in the prompt |
  | A3 | Model extracts → engine. Prompt v1. |
  | A3v2 | Model extracts → engine. Prompt v2, tuned on `prompt_dev` only. |

- **Primary metric:** M4, the share of invoices where verdict, finding codes, review reasons and scope reasons all match the gold label exactly.

## Results (n = 120 unless stated)
| Arm | Field acc. (M1) | Code F1 (M3) | **M4 exact** | M4 heavy noise | M4 light noise | Verdict acc. | False-positive rate | False-negative rate | Schema-valid (raw) | Abstention F1 | s / invoice | ΔM4 vs A0 [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 rules, full dev (n=600) | 0.973 | 0.908 | **0.808** | 0.607 | 0.902 | 0.880 | 0.193 | 0.012 | 1.00 | 0.89 | <0.1 | — |
| A0 rules, subset | 0.961 | 0.867 | **0.783** | 0.667 | 0.846 | 0.867 | 0.234 | 0.020 | 1.00 | 0.90 | <0.1 | reference |
| A1 gemma4:e2b | — | 0.057 | 0.008 | 0.000 | 0.013 | 0.375 | 0.809 | 0.280 | 1.00 | 0.00 | 4.7 | −0.775 [−0.85, −0.70] |
| A1 qwen3.5:2b | — | 0.032 | 0.000 | 0.000 | 0.000 | 0.433 | 1.000 | 0.000 | 0.975 | 0.23 | 9.9 | −0.783 [−0.86, −0.71] |
| A2 gemma4:e2b | — | 0.086 | 0.017 | 0.024 | 0.013 | 0.408 | 0.830 | 0.180 | 1.00 | 0.00 | 3.4 | −0.767 [−0.85, −0.68] |
| A2 qwen3.5:2b | — | 0.025 | 0.008 | 0.000 | 0.013 | 0.417 | 0.979 | 0.000 | 1.00 | 0.08 | 5.3 | −0.775 [−0.85, −0.70] |
| A3 gemma4:e2b (v1) | 0.783 | 0.264 | 0.083 | 0.071 | 0.090 | 0.325 | 0.468 | 0.000 | 0.00* | 0.40 | 18.5 | −0.700 [−0.78, −0.62] |
| A3 qwen3.5:2b (v1) | 0.576 | 0.391 | 0.092 | 0.024 | 0.128 | 0.317 | 0.617 | 0.000 | 0.11* | 0.29 | 31.6 | −0.692 [−0.78, −0.60] |
| **A3v2 gemma4:e2b** | **0.933** | 0.556 | **0.258** | 0.143 | 0.321 | 0.550 | 0.681 | 0.000 | 0.53* | 0.48 | 18.7 | **−0.525 [−0.63, −0.42]** |

Notes:
- **"Raw" schema validity** is measured before the deterministic shape repair in `run_headroom.sanitize`. The repair only fixes types and formats: number strings, dates, booleans, unknown enum values. After repair, every A3/A3v2 output was valid except the ones scored as `EXTRACTION_INVALID`.
- **"False-positive rate"** is the share of gold-PASS invoices that got ISSUES_FOUND. **"False-negative rate"** is the share of gold-ISSUES invoices that got PASS. In A3, the false-negative rate is 0 because the engine flags almost everything when extraction is noisy, not because it is accurate.
- **A3v2 on qwen3.5:2b was not run** (user decision, 24 Nov, to save about 65 minutes). It is a pending follow-up.
- **Three A3-gemma calls hit Ollama HTTP 500 in run 1.** They were retried in run 2. The runner never scores transport errors.

## What the failures are
- **End-to-end (A1, A2):** the 2B-class models cannot audit.
  - They flag 81–100% of clean invoices.
  - They almost never produce the right finding codes (code F1 ≤ 0.09).
  - Adding the rules and rate rows to the prompt (A2) does not help.
  - This supports the Phase 2.5 decision that the checking must be code, not weights.
- **A3 v1:** the failures were mostly my prompt. Placeholder hints in the JSON template were copied into the outputs. For example, `scope_flags` was filled with SERVICES_PRESENT or SEZ, which produced 43 false OUT_OF_SCOPE verdicts.
- **A3v2:** fixed the prompt, tuned on `prompt_dev` only. Field accuracy rose to 0.93, but one wrong field still flips the verdict. The remaining errors, from `diagnosis.json`:

  | Error | Count | Effect |
  |---|---|---|
  | HSN dropped | 57 | `R46_MISSING_HSN` |
  | Supplier state guessed from the recipient (it is not printed) | 55 | `GSTIN_STATE_MISMATCH` |
  | Discount missed | 37 | `LINE_ARITHMETIC_ERROR` |
  | Lines merged or split (`lines.len`) | 17 | Arithmetic and totals errors |
  | Reverse-charge flag dropped | 24 | `R46_MISSING_RCM_FLAG` |

- **Attribution:** 100% of A3/A3v2 errors are extraction errors. Engine-table gaps account for none: running the gold extraction through the engine reproduces every gold label (generator/verifier agreement 1.0 on all splits). This is exactly the error class fine-tuning targets.
- **A0 rules-only:** strong on templates it was written for (0.90 on light noise). It drops to 0.61 on heavy noise, where OCR damage and line wraps break the patterns. A0 has never seen the hidden split's reserved templates. Its out-of-template score is **unmeasured**: the hidden split is held for the final evaluation.

## Interpretation (honest)
1. **Headroom exists in the narrow sense.** The best model arm (0.258) is far below the regex rules (0.783), and the errors are all of the fixable kind.
2. **The bar for a defensible ML contribution is the regex baseline, not the untuned model.**
   - The pre-registered H1 (07 §4) compares A4 with A3. Beating A3 by +10 pp would be easy, and that alone **does not** make the model useful.
   - A fine-tuned model is only worth shipping if it beats A0, especially on unseen layouts and heavy noise, where regex is weakest.
3. **2B results do not settle 4B.** Gemma4:e2b (5.1B total, Q4) did better than qwen3.5:2b. The fine-tuning target, Qwen3.5-4B, has not been measured locally: that needs a download, which is not approved.
4. **Synthetic only.** No human-typed or real invoices have been evaluated. Every number here holds for this generator's distribution.
