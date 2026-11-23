# 04 — Dataset Schema & Synthetic Generation Spec

Schemas live in [`schemas/`](schemas/):
- `extraction.schema.json`: the model's target.
- `audit_output.schema.json`: the engine's output.
- `generator_metadata.schema.json`: generator-side truth, stored separately.

## 1. Training-row format (what is uploaded to Adaption **after approval**)

```json
{"messages": [
  {"role": "system", "content": "<fixed extraction instructions, v1>"},
  {"role": "user", "content": "<noisy invoice text>"},
  {"role": "assistant", "content": "<extraction.v1 JSON, minified>"}
]}
```

- The target is **extraction only**. Verdicts and findings are never in training targets for A4 (03). That keeps the rate table out of the weights.
- An optional A6 dataset (end-to-end audit target) is built from the same items for the comparison arm only.

## 2. Two independent programs

```mermaid
flowchart LR
  subgraph A["Generator A (gen/)"]
    A1[Sample scenario\nparties, HSN rows, dates, qty, prices] --> A2[Compute correct invoice]
    A2 --> A3[Inject 0..k defects]
    A3 --> A4[Render with template]
    A4 --> A5[Apply noise ops]
  end
  A5 --> T[(texts/*.txt)]
  A2 --> M[(meta/*.json\nintended facts & verdict)]
  subgraph B["Verifier B (verify/) — separate code, separate author-pass"]
    B1[Parse facts from CLEAN render\nvia structured sidecar] --> B2[Engine checks]
  end
  A4 --> S[(clean/*.json\nstructured sidecar, no labels)]
  S --> B1
  B2 --> R[(verify/*.json audit)]
  M -. compared only by .-> C{Agreement\nchecker}
  R -. .-> C
  C -->|disagree| Q[Quarantine + human triage]
  C -->|agree| D[(Accepted item)]
```

**Independence rules:**
1. Verifier B **never imports** generator code and **never opens** `meta/`.
   - It reads only the clean structured sidecar: the rendered field values before noise. It has no defect list and no intended verdict.
2. B is written from the law text in 01, not from A's code.
   - Ideally there is a time gap and a fresh session. A separate person is better still, if one is available.
3. Shared constants are limited to the GST state-code list and the rate table. Both are loaded from one versioned file with a hash. This is a deliberate shared dependency, documented as a **common-mode risk**: an error in the table fools both programs. Mitigation: golden cases (§5).
4. The **agreement checker** is the only component that reads both A's and B's output.
   - **Arithmetic** (line, totals, tax amounts, split): agreement must be **100%**. Any mismatch quarantines the item and triggers a bug hunt.
   - **Legal** (tax type, rate version, Rule 46 presence, NEEDS_REVIEW): must be 100% on accepted items. Disagreements are triaged by hand against the cited provision.

**What agreement does NOT prove:** that the shared rate table, or our reading of s.14 and s.10, is legally right. That is covered only by §5 golden cases traced to primary text, and stated as a limitation.

## 3. Fictional identities (no real taxpayers)

GSTIN format: `SS` state code + 10-char PAN + entity no. + `Z` + checksum.
- A random PAN-shaped string could belong to a real person.
- **Convention:** every synthetic PAN uses **`Q` as the 4th character**. `Q` is **not** among the PAN holder-type codes in common use (P, C, H, F, A, T, B, L, J, G; *secondary source, verify before use*). If confirmed, our GSTINs are structurally plausible but cannot match a real PAN.
- The engine has a `fictional_mode` flag that accepts `Q` in position 4. Production mode rejects it. This is documented.
- Checksums are computed correctly (mod-36 algorithm) for valid cases and corrupted for `GSTIN_CHECKSUM_INVALID` cases.
- Names come from a hand-made list of obviously fictional firms ("Kesar Valley Traders", "Nilgiri Bolt Works"), checked against no registry. Avoid famous brands.
- Addresses: real State and city names (needed for place of supply), with fictional street lines.

## 4. Scenario distribution (per split)

| Bucket | Share | Notes |
|---|---|---|
| Clean, in scope | 30% | Verdict PASS_CHECKED_SUBSET |
| 1 defect | 25% | One code from audit_output enum |
| 2–3 defects | 10% | Interacting (e.g. wrong tax type + wrong amount) |
| NEEDS_REVIEW, missing fact | 15% | Payment or supply date missing across a rate change; no delivery state; HSN outside the verified table |
| Ambiguity | 8% | Bill-to ≠ ship-to; two dates; illegible HSN |
| OUT_OF_SCOPE | 7% | RCM yes, SEZ, export endorsement, services line, IRN/QR present |
| Rate-change straddle (decidable) | 5% | All s.14 cases (a)(i)–(b)(iii), around 22 Sep 2025, 1 Feb 2026 and 1 Nov 2026 |

**Noise:** each item gets 0–4 noise ops. A separate **noise-heavy** dev slice (≥3 ops) is reported on its own.

## 5. Golden set (legal anchoring)
- **≥ 60 hand-written cases.** Each has its expected output traced to a quoted provision (s.14 case, s.10 clause, Rule 46 clause, notification S.No.).
- Includes the T14-1…T14-7 tests (01 §1) and every Rule 46 clause in the v1 subset.
- Both the generator and the verifier must reproduce these exactly before any dataset is accepted.
- Golden cases are **never** used for training.

## 6. Splits & leakage control

| Split | Size (target) | Held-out factors |
|---|---|---|
| train | 3,000–6,000 (≥1,000 is Adaption's SFT minimum for Qwen3.5-4B) | — |
| dev | 600 | — |
| hidden_test | 600 synthetic + 60 golden + **≥30 human-typed** invoices | **Reserved** templates (≥3), reserved HSN rows (≥20%), reserved state pairs, reserved noise combos, reserved firm-name list |

- The hidden test is generated with a **different seed range and the reserved factors**, and stored only locally (`data/hidden/`, gitignored).
- It is **never** uploaded to Adaption or any API, including for hosted baselines. Arm A5 runs only on dev.
- The human-typed set is typed by us from fictional scenarios, in our own layouts. It is a check that the model has not just learned the generator's style.
- Dedup: normalised-text MinHash between train and test, threshold 0.8. Report the overlap rate.

## 7. Licence & legal basis
- All text is self-generated. Rule and notification wording is quoted only as short references (Copyright Act s.52(1)(q) allows Gazette matter, not Acts; we quote short spans only).
- Release (later, after approval): CC-BY-4.0 for synthetic data. The Adaption ToS §9 licence applies to anything uploaded, so only train/dev are uploaded.
