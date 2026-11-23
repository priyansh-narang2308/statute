# 07 — Evaluation & Statistical Plan (pre-registration)

Written **before any model output exists**. Any change after the first scored run must be logged in `results/DEVIATIONS.md` with a reason.

## 1. Metrics

| ID | Metric | Unit | Definition |
|---|---|---|---|
| M1 | Field exact match | per field | Normalised value equal to truth (numbers ±0.01, dates ISO, GSTIN exact). Reported per field and as a macro average over fields. |
| M2 | Required-field F1 | per invoice → mean | Over Rule 46 v1 fields: present & correct = TP; extracted when absent = FP; missed = FN |
| M3 | Finding-code macro-F1 | per code → macro | Set of (code, line_index) predicted vs truth, F1 per code, unweighted mean. **Per-code table always shown** (class imbalance). |
| **M4** | **Invoice-level exact correctness** (primary) | binary per invoice | Verdict equal **and** finding-code set equal **and** NEEDS_REVIEW reason set equal |
| M5 | False-positive rate | per invoice | Share of truly clean invoices with ≥1 ERROR |
| M6 | False-negative rate | per invoice | Share of defective invoices with verdict PASS_CHECKED_SUBSET |
| M7 | JSON validity | per output | Parses + validates against the schema on the first try (before the retry) |
| M8 | Abstention quality | binary | Precision / recall / F1 of `NEEDS_REVIEW`; plus **"wrong confident"** = share of NEEDS_REVIEW-truth items given a confident ISSUES or PASS verdict |
| M9 | Noise robustness | Δ | M4(clean) − M4(noise-heavy) |
| M10 | Golden-set pass | count / 60 | Must be 60/60 for the engine-on-truth; reported for the model arms |

M6 and "wrong confident" are the **safety metrics**. A model that improves M4 but raises M6 by > 2 pp is not an improvement.

## 2. Unit of analysis & tests
- **Unit = invoice.** Fields and findings inside an invoice are correlated, so they are resampled together.
- **Paired bootstrap:** 10,000 resamples of invoices, the same resample applied to both arms. Report Δ with a 95% percentile CI.
- **Binary paired metric (M4):** McNemar exact test on discordant pairs, as a cross-check of the bootstrap.
- **Class imbalance:** macro-F1 (M3) plus a per-code table. Codes with < 20 positive instances in a split are reported as "insufficient n" and excluded from the macro average, and the list is shown.
- **Multiplicity:** one primary hypothesis (H1 below). Everything else is descriptive; no p-hunting.

## 3. Hypotheses
- **H1 (primary):** A4 (fine-tuned + engine) > A3 (untuned + engine) on M4, hidden test.
- H2 (secondary, descriptive): A4 ≥ A5 (large hosted + engine) − 5 pp on M4 (dev only; the hidden set never leaves the machine).
- H3 (descriptive): A4 > A6 (fine-tuned end-to-end) on M4, showing the value of the split.

## 4. What counts as a meaningful improvement (fixed now)
H1 is **supported** only if all hold on the hidden test:
1. Δ M4 (A4 − A3) ≥ **+10 pp**, and the 95% bootstrap CI lower bound ≥ **+3 pp**.
2. Δ M6 (FN rate) ≤ **+2 pp** (no safety regression).
3. "Wrong confident" rate does not increase.
4. M7 JSON validity ≥ 0.98.
5. The gain holds on the **human-typed** subset in direction (n≈30 is too small for significance; reported as a sanity check).

Anything less is reported honestly as "no meaningful improvement".

## 5. Power: no generic formula
A sample-size formula needs the discordant-pair rate, which is unknown until data exists. Procedure:
1. After headroom Stage 0/1, take A3's per-invoice correctness on dev.
2. **Simulate** A4 at Δ = +10 pp under several assumed correlation levels between arm outcomes (observed concordance ±0.1).
3. Estimate the power of the paired bootstrap at hidden-set n = 600 (+ golden).
4. If power < 0.8, grow the synthetic hidden set (cheap, local). This is decided **before** scoring A4.

## 6. Reporting
- One table: arms × metrics × slices, with CIs.
- One figure: M4 by slice per arm.
- One figure: reliability diagram of field confidence (calibration).
- Failure gallery: 10 examples per arm, fictional data only.
- All numbers come from `results/*.json`, produced by one script, with commit hash.
