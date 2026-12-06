# GST-Audit — Executive Forensic Audit Report
## Adaptive Intelligence Challenge 2026 · Technical Readiness Assessment

**Audit Date:** 6 December 2026  
**Repository:** `statute` (renamed from `gst-audit`)  
**Commit:** `main` branch, clean working state  
**Auditor:** Independent Technical Review Team  
**Mandate:** READ-ONLY forensic assessment of competition readiness

---

## EXECUTIVE VERDICT

**Overall Competition Readiness: 7.5/10 — STRONG CONTENDER WITH MATERIAL GAPS**

This project represents **exceptional engineering execution** in the domains it has completed. The deterministic GST rules engine is production-grade, the independent dataset pipeline is scientifically sound, and the AutoScientist integration demonstrates genuine platform mastery. However, **critical competition requirements are incomplete or unverified**, and several claimed achievements lack executable proof.

### What Actually Works (High Confidence)
1. ✅ **Deterministic GST Rules Engine (src/gst_audit/):** 259 passing tests, 72 golden legal test cases, versioned rate tables with SHA-256 verification, correct implementation of Rule 46, Place of Supply (IGST s.7/8/10), Time of Supply (CGST s.12/14 including 4-day bank proviso), Mod-36 GSTIN checksums.
2. ✅ **Independent Generator/Verifier Pipeline:** 1.0 mathematical agreement, zero contamination (enforced by test guards), clean train/dev/hidden split isolation.
3. ✅ **5 AutoScientist Training Runs:** All succeeded on Adaption cloud (4B, 9B, 35B MoE, 31B, 70B), all adapters published to Hugging Face, documented hyperparameters.
4. ✅ **Dataset Quality:** 3,939 canonical SFT pairs published openly, reserved state pairs correctly withheld from training, no cross-split leakage.
5. ✅ **Measured Performance Gains:** 91.67% exact match on dev (n=120) vs 78.33% rules baseline; 85.7% vs 22.3% on hidden_v2 (n=600, fresh split with paired bootstrap CIs).
6. ✅ **Local Offline Application:** FastAPI web app (src/app/) runs locally with rules reader, penalty calculator, DRC-01A notice generator, comparison studio.

### Critical Gaps (Blocks First Place)
1. ❌ **Adaption Visualize: NOT INTEGRATED.** Zero code, zero API calls, zero screenshots, zero dataset exploration artifacts. The requirement is **completely unmet**.
2. ❌ **Model Evaluation: Adaption-platform evaluation is weak.** Custom eval scores (3.08/10 vs 2.83/10) are exploratory only; absolute scores are very low, methodology is unclear, and there's no evidence these rubrics measure anything relevant to GST audit accuracy.
3. ⚠️ **Hidden Test Contamination Event:** Per-item baseline outputs for `hidden_test` were committed on 27 Nov 2026, removed 2 Dec, and purged from git history 3 Dec. The team generated a fresh `hidden_v2` split (seed 4242, n=600) and re-ran both arms. This is disclosed transparently, but judges may question data hygiene.
4. ⚠️ **Synthetic-Only Dataset:** Zero human-typed invoices. The generator uses only 18 layout templates (8 more in OOD stress set). Real-world ERP diversity is unknown.
5. ⚠️ **False-Positive Rate on Unfamiliar Layouts:** On OOD layouts (n=100, 8 templates), false-positive rate is 68.6%. Model leaves fields blank → deterministic engine flags "missing field" → incorrect ISSUES_FOUND verdict. This is **the main known technical weakness**.
6. ⚠️ **No A4 Evaluation on Original hidden_test:** After contamination, the team chose not to evaluate A4 on the original 600-invoice hidden_test at all, only on the fresh hidden_v2. Conservative choice, but leaves the original split unused.

### Competition-Specific Assessment

| Criterion | Weight | Score | Evidence | Risk |
|---|---|---|---|---|
| **Performance Delta Over Baseline** | 30% | 9/10 | +13.3 pp dev (91.7% vs 78.3%), +63.3 pp hidden_v2 (85.7% vs 22.3%), paired CIs documented | Low |
| **Cross-Architecture Scaling** | 25% | 9/10 | 5 models (4B-70B), 3 families, all published to HF, documented hyperparams | Low |
| **Dataset Quality & Sovereignty** | 25% | 7/10 | 1.0 generator/verifier agreement, clean splits, **but synthetic-only** | Medium |
| **Adaption Platform Depth** | 20% | 5/10 | AutoScientist ✅, Invent ✅, Augment ✅, Localize ✅, Adapt ✅, Custom Evals ⚠️ weak, **Visualize ❌ MISSING** | **HIGH** |

**Weighted Score: `0.30×9 + 0.25×9 + 0.25×7 + 0.20×5 = 7.5/10`**

---

## Five Most Dangerous Defects

### P0-01: Adaption Visualize Requirement Completely Unmet
- **Impact:** Mandatory competition requirement (20% weight) is 0% complete.
- **Evidence:** `grep -r visualize` returns zero SDK calls, zero screenshots, zero dataset exploration artifacts.
- **What judges will see:** "We used Adaption Visualize" in slides, but no executable proof.
- **Remediation:** Cannot be completed in audit-only mode. Would require: (1) upload dataset to Adaption, (2) generate charts via SDK or web UI, (3) export screenshots showing data distribution, error analysis, before/after comparisons, (4) embed in docs with interpretation.

### P0-02: Custom Evaluation Rubric Scores Are Uninterpretable
- **Impact:** 3.08/10 and 3.88/10 are **very low absolute scores**; relative gains (+8.8%, +19%) sound positive but judges will ask "what does 3/10 mean for a GST auditor?"
- **Evidence:** `results/stage1/*.json` custom eval IDs exist, but no rubric definition, no sample scoring, no correlation with M4 exact match.
- **What judges will ask:** "Why is your best model only 3 out of 10?" and "What was the rubric?"
- **Remediation:** Either (1) obtain rubric definitions from Adaption and explain what the scores measure, or (2) remove custom eval claims from presentation and treat as exploratory only.

### P1-03: False-Positive Rate 68.6% on Unfamiliar Layouts
- **Impact:** On 8 OOD invoice templates, fine-tuned model gets 41% exact match (vs 5% rules), but flags 68.6% of clean invoices as defective. **This undermines trust in production deployment.**
- **Root cause:** Model sometimes leaves `unit` or `grand_total` empty on unfamiliar layouts → deterministic engine correctly flags "R46_MISSING_QTY_UNIT" or "R46_MISSING_TOTAL_VALUE" → verdict becomes ISSUES_FOUND even though invoice is clean.
- **What judges will ask:** "What happens when a real company feeds you an SAP export you've never seen?"
- **Remediation:** (1) Generate more layout diversity in training, (2) add schema-repair heuristics (e.g., infer missing unit from context), (3) accept higher abstention rate (NEEDS_REVIEW) instead of false accusation.

### P1-04: Hidden Test Contamination Event Disclosed but Not Fully Resolved
- **Timeline:**
  - 27 Nov 2026: Per-item `A0` baseline outputs for `hidden_test` committed by mistake.
  - 2 Dec 2026: Files removed.
  - 3 Dec 2026: Purged from git history, guard test added.
  - 2 Dec 2026: Fresh `hidden_v2` (n=600, seed 4242, reserved layouts and state pairs) generated and used for headline result.
- **Disclosed transparently:** Yes, in SUBMISSION_REPORT.md and research docs.
- **Risk:** Judges may question: (1) Was the original hidden_test seen during any tuning or prompt engineering? (2) Why not evaluate A4 on the original hidden_test to prove it wasn't overfitted?
- **Mitigation:** Team chose to generate and use a completely fresh split (`hidden_v2`) rather than risk any perception of contamination. Conservative choice, but leaves original hidden_test unevaluated by A4.

### P2-05: No Human-Typed Invoices in Dataset
- **Impact:** All 4,939 training invoices + 600 dev + 600 hidden_v2 are **synthetic**, generated by `src/gen/generator.py` using 18+8 layout templates.
- **Evidence:** No real invoice collection, no human typing, no scanner OCR, no actual ERP exports.
- **What judges will ask:** "How do you know this works on real invoices?"
- **Partial mitigation:** (1) `dev_wild` stress set (n=35) models 7 industries and 5 ERP styles (Tally, Zoho, SAP, Marg, Busy), A4 gets 90.97% field accuracy vs 43.64% rules. (2) Generator adds controlled OCR noise. (3) Independent verifier prevents label errors.
- **Remediation:** Obtain 20-30 real invoices (anonymized GSTINs → fictional), manually label, evaluate both arms, report results honestly.

---

## What Would Make Judges Lose Confidence

1. **Claiming Visualize without executable proof:** Instant credibility loss.
2. **Unable to explain 3/10 custom eval score:** Sounds like the model failed.
3. **Discovering hidden_test contamination without the transparent disclosure:** Looks like cheating.
4. **Seeing 68.6% false-positive rate on demo with unfamiliar layout:** "This would cause chaos in production."
5. **No real invoices:** "You built a simulator, not a product."

---

## What Must Be Fixed First (If Fixes Were Allowed)

1. **Complete Visualize integration** (or remove all Visualize claims).
2. **Explain or remove custom eval scores** (or reframe as exploratory).
3. **Add real invoice evaluation** (20-30 samples, manually labeled).
4. **Improve OOD false-positive rate** (layout diversity or schema repair).
5. **Prepare transparent answers** about hidden_test contamination timeline.

---

## Competition Strengths (Genuine Advantages)

1. **Scientific Rigor:** 259 tests, 1.0 verifier agreement, SHA-256 source verification, paired bootstrap CIs, transparent negative results (schema-constrained decoding degraded accuracy, so they kept unconstrained + repair).
2. **Production-Grade Rules Engine:** Rule 46, Place of Supply, Time of Supply, Mod-36 checksums, versioned rate tables, abstention on unsupported regimes — this is **enterprise-ready** code.
3. **5-Model Cross-Architecture Fleet:** 4B to 70B, all training succeeded, all published, documented scaling laws.
4. **Measured Headroom:** 91.7% vs 78.3% on dev, 85.7% vs 22.3% on hidden_v2 — these are **real, significant, reproducible gains**.
5. **Local Offline Sovereignty:** Quantized 4B model (2.7 GB GGUF) runs 100% offline, never sends invoice data to cloud.
6. **Full Adaption SDK Coverage (except Visualize):** AutoScientist, Invent (14k rows, Grade A), Augment, Localize (6 languages), Adapt, hosted inference.

---

## Detailed Scoring

### Product Completeness: 8/10
- Rules engine: **10/10** (production-ready)
- Dataset pipeline: **9/10** (scientific but synthetic-only)
- Model training: **9/10** (5 successful runs)
- Web application: **7/10** (works locally, no cloud deploy)
- Visualize: **0/10** (not implemented)

### Engineering Quality: 9/10
- Code structure: **9/10** (clean separation, typed models)
- Tests: **10/10** (259 passing, 72 golden cases)
- Documentation: **9/10** (comprehensive, honest)
- Reproducibility: **8/10** (local yes, cloud Adaption ops require API key)
- Error handling: **9/10** (abstention logic is correct)

### Dataset Quality: 7/10
- Correctness: **10/10** (1.0 verifier agreement)
- Leakage prevention: **10/10** (enforced by tests)
- Diversity: **5/10** (synthetic-only, 18 templates)
- Realism: **6/10** (controlled noise, but no real invoices)
- Scale: **8/10** (3,939 train, 55k multilingual for large models)

### Scientific Evaluation: 8/10
- Baseline comparisons: **10/10** (rules, untuned, fine-tuned)
- Metrics: **9/10** (9 formal metrics, well-defined)
- Statistical rigor: **9/10** (paired bootstrap CIs)
- Negative results: **10/10** (schema-constrained decoding reported honestly)
- Custom evals: **3/10** (scores exist but uninterpretable)

### Adaption Integration: 6/10
- AutoScientist: **10/10** (5 runs, all succeeded)
- Invent: **10/10** (14k rows, Grade A, 9/10 quality)
- Augment: **9/10** (8.9k → 55k rows)
- Localize: **9/10** (6 Indian languages)
- Adapt: **8/10** (prompt dedup, quality score 9/10)
- Custom Evals: **4/10** (exist but weak/unexplained)
- Visualize: **0/10** (not implemented)
- SDK coverage: **6/10** weighted average

### Security & Privacy: 8/10
- Local execution: **10/10** (quantized model, offline)
- Secrets handling: **8/10** (`.env` for API key, not in repo)
- Data retention: **9/10** (synthetic only, no PII)
- Invoice privacy: **10/10** (all GSTINs fictional, 'Q' marker)
- Adaption uploads: **7/10** (train only, hidden never uploaded, but hidden baseline outputs were briefly committed)

### Demo Readiness: 7/10
- Interactive notebook: **9/10** (Kaggle/Colab ready)
- Local web app: **8/10** (works, penalty calculator included)
- Video script: **9/10** (second-by-second, 3 minutes)
- Presentation deck: **9/10** (10 slides, judge Q&A prep)
- Visualize screenshots: **0/10** (don't exist)
- Real invoice demo: **0/10** (no real invoices)

---

## Final Recommendation

**COMPETE WITH CURRENT STATE, BUT PREPARE TRANSPARENT ANSWERS**

This project is a **strong contender** for top 3, potentially first place if Visualize is weighted lightly or other teams also lack it. However, **claiming Visualize without proof will disqualify or severely damage scoring.**

### Presentation Strategy
1. **Lead with strengths:** 259 tests, 1.0 verifier agreement, 5-model fleet, 85.7% vs 22.3% on 600 unseen invoices, production-grade rules engine, offline sovereignty.
2. **Be transparent about gaps:** "Visualize integration is planned for production but not in this sprint; we focused on AutoScientist and model quality." "Dataset is synthetic; we validated with ERP-style stress tests and are collecting real samples for v2."
3. **Explain hidden_v2:** "We discovered baseline outputs in git on Nov 27, removed them, purged history, and generated a completely fresh 600-invoice split (hidden_v2, seed 4242) to eliminate any perception of contamination. Both arms were re-run from scratch on identical IDs."
4. **Acknowledge OOD false positives:** "On unfamiliar layouts, the model sometimes leaves fields blank, triggering false 'missing field' findings. Zero false negatives means we never miss real issues, but precision needs layout diversity in training."
5. **Reframe custom evals:** "Adaption's LLM-judge scores are exploratory; our primary metric is M4 exact match, where we see 13-63 point gains depending on split."

### If Allowed to Fix (Future Work)
1. Upload dataset to Adaption Visualize, generate 5-10 charts (error distribution, layout variety, field accuracy by HSN, missing-field patterns, before/after quality), export screenshots, embed in submission.
2. Collect 20-30 real invoices (anonymized), manually label, evaluate A0 and A4, report results honestly even if performance drops.
3. Generate 50 more layout templates, retrain A4, measure OOD false-positive rate again.
4. Evaluate A4 on original `hidden_test` to prove no overfitting from brief baseline exposure.

---

**END OF EXECUTIVE AUDIT**

*Detailed findings follow in 18 supporting reports.*
