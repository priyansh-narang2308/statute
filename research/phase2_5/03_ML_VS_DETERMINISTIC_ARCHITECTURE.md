# 03 — ML vs Deterministic Architecture

## Principle
If a function has an exact, checkable answer and a stable spec, it is **code**. The model is used only where the input is ambiguous natural text. Putting arithmetic or a fast-changing rate table into weights is a design error (00, B1 and B2).

## Split

| Component | Owner | Why |
|---|---|---|
| Reading noisy text, layout soup, OCR errors (O↔0, l↔1), merged columns | **ML** | No exact parser exists for arbitrary supplier formats |
| Field extraction (parties, GSTINs, dates, invoice no.) | **ML** | Labels vary ("Inv No", "Bill #", "चालान सं.") |
| Line-item table parsing (desc, HSN, qty, unit, rate, taxable, tax columns) | **ML** | Column alignment is lost in text |
| Normalisation (₹1,18,000.00 → 118000.00; 05·10·25 → 2025-10-05; state name → code) | **ML proposes, code validates** | The model maps; code checks the format |
| Missing-fact detection ("no delivery address", "payment date not stated") | **ML** | This is semantic: absent vs. present-but-unlabelled |
| Ambiguity flags (two dates, "Ship to" ≠ "Bill to") | **ML** | Semantic |
| Per-field confidence + abstention | **ML** (calibrated on dev) | Lets the engine route to NEEDS_REVIEW |
| Strict JSON output | **ML**, with schema validation and one retry | — |
| Arithmetic (line = qty × rate − discount; totals; tax = taxable × rate) | **Code** | Exact, with a ₹1 rounding tolerance (configurable) |
| CGST = SGST = rate/2 split; IGST vs CGST+SGST choice | **Code** | IGST ss.7, 8, 10 |
| Place of supply | **Code**, from ML-extracted delivery state | s.10(1)(a)–(c) |
| GSTIN structure + mod-36 checksum | **Code** | Exact algorithm |
| HSN→rate lookup by date (versioned) | **Code** | Rates change with every notification |
| Rate-transition (s.14) | **Code** | Decision table in 01 §1 |
| Rule 46 presence checks | **Code** over extracted fields | — |
| Finding codes + rule refs + verdict | **Code** | Traceable |
| Human-readable explanation | Template from code (optional LLM polish **off** by default) | Prevents hallucinated legal text |

```mermaid
flowchart TB
  subgraph ML["Fine-tuned ~4B model (on-device)"]
    X1[Raw invoice text] --> X2[Extraction JSON\nfields + lines + per-field confidence\n+ missing_facts + ambiguities + scope_flags]
  end
  X2 --> V{JSON schema valid?}
  V -- no, retry once --> ML
  V -- still no --> NR1[NEEDS_REVIEW: MODEL_OUTPUT_INVALID]
  V -- yes --> E
  subgraph E["Deterministic engine (Python, versioned tables)"]
    E1[Scope gate] --> E2[Rule 46 presence]
    E2 --> E3[GSTIN structure/checksum]
    E3 --> E4[Arithmetic]
    E4 --> E5[Place of supply → tax type]
    E5 --> E6[s.14 time of supply → rate version]
    E6 --> E7[HSN rate lookup]
    E7 --> E8[Findings + verdict + rule refs]
  end
  T[(rate_table.csv\nvalid_from/valid_to\nnotification, S.No)] --> E7
  E8 --> OUT[audit_output.json]
```

## Comparison arms (all evaluated on the same frozen dev and hidden sets; see 07)

| Arm | Extraction | Checks | Purpose |
|---|---|---|---|
| A0 Rules-only | Regex/heuristic parser (written by us, no ML) | Engine | Deterministic floor: how far code alone gets |
| A1 Untuned small model end-to-end | Base ~4B, plain prompt | **Model** does everything | What Phase 2 proposed |
| A2 Prompt-engineered small model end-to-end | Base ~4B, few-shot + schema + rate excerpt in context | Model | Strongest no-training end-to-end |
| A3 Untuned small model + engine (hybrid) | Base ~4B, extraction prompt | Engine | **The key baseline.** If this already wins, fine-tuning has no headroom. |
| A4 **Fine-tuned small model + engine** | Our SFT model | Engine | The proposed product |
| A5 Large hosted model + engine (optional, credits) | e.g. gemma-4-31b via the Responses API | Engine | Upper reference: is a big model needed? |
| A6 Fine-tuned end-to-end (optional) | SFT model trained to emit the final audit | Model | Shows why the split matters |

**The ML contribution claim is: A4 > A3 on extraction-dependent metrics, at on-device size, with calibrated abstention.** Nothing more.

## Why this is still an ML project (and not just a script)
- Supplier invoice text from small businesses has no standard layout. A0 is expected to fail on noisy and OCR inputs. **This must be measured, not assumed.**
- The model's real job is **knowing what it does not know**: flagging the missing payment date, the ambiguous ship-to, the illegible HSN. Abstention quality is a first-class metric (07).
- If A0 or A3 is within the pre-registered margin of A4, the ML contribution is **not defensible**, and the kill rule in 11 fires.
