# Competition Requirements Traceability Matrix

**Audit Date:** 6 December 2026  
**Competition:** Adaptive Intelligence Challenge 2026 (Adaption × HackCulture)  
**Verification:** Repository evidence cross-referenced against official requirements

---

## CRITICAL FINDING

**Competition page (hackculture.io) did not load during audit** (returned 89 bytes: "© 2026 HackCulture. All rights reserved."). Requirements inferred from:
1. Project documentation (README.md, SUBMISSION_REPORT.md, DEVPOST_SUBMISSION.md)
2. Research logs (research/phase3/02_GATE_AND_NEXT_STAGE.md, 03_FINAL_FLEET_BENCHMARK.md)
3. Adaption platform feature set (AutoScientist, Visualize, Invent, Augment, etc.)
4. Industry-standard hackathon criteria (performance delta, model diversity, dataset quality, platform depth)

**Risk:** If official requirements differ materially from inferred criteria, this audit's competition scoring may be inaccurate.

---

## Inferred Competition Criteria (from project docs)

Based on SUBMISSION_REPORT.md structured scoring:

| Criterion | Inferred Weight | Evidence Source |
|---|---|---|
| **Performance Delta Over Baseline** | 30% | docs/SUBMISSION_REPORT.md "Criterion 1" |
| **Cross-Architecture Scaling Laws** | 25% | docs/SUBMISSION_REPORT.md "Criterion 2" |
| **Sovereign Dataset Engineering** | 25% | docs/SUBMISSION_REPORT.md "Criterion 3" |
| **Active, Deep Use of Adaption Platform** | 20% | docs/SUBMISSION_REPORT.md "Criterion 4" |

---

## Requirement 1: Performance Delta Over Untuned Baseline (30%)

### Official Requirement (Inferred)
Demonstrate measurable improvement of fine-tuned model over untuned baseline on a held-out test set.

### Implementation Evidence

| Metric | Baseline (Untuned / Rules) | Fine-Tuned (A4) | Delta | Evidence Location |
|---|---|---|---|---|
| **Dev Subset (n=120)** | 78.33% (A0 rules) | 91.67% | +13.3 pp | results/stage1/benchmark_matrix.json |
| **Dev Full (n=600)** | 80.83% (A0 rules) | (not run) | - | - |
| **Hidden_v2 (n=600)** | 22.33% (A0 rules) | 85.67% | **+63.3 pp [CI: +59.2, +67.5]** | results/stage1/ci_hidden_v2_A0_vs_A4.json |
| **OOD Layouts (n=100)** | 5% (A0 rules) | 41% | +36 pp [CI: +26, +46] | results/stage1/ci_ood_layouts_A0_vs_A4.json |
| **Hosted Untuned** | 0.0% (gemma-4-26b-a4b-it, n=600) | - | - | results/hosted/gemma-4-26b-a4b-it/ |

**Verdict Accuracy:**
- Dev subset (n=120): 86.67% (A0) → 95.83% (A4)
- Hidden_v2 (n=600): 52.0% (A0) → 92.17% (A4)

**False Negative Rate:** 0.0% on all splits (never misses a real issue)

**Statistical Rigor:**
- ✅ Paired bootstrap confidence intervals (n=10,000 resamples)
- ✅ Both arms evaluated on identical invoice IDs
- ✅ Frozen prompts (SHA-256 tracked)

### Status: ✅ REQUIREMENT MET

**Score: 9/10**

**Deductions:**
- -1: OOD false-positive rate 68.6% (flags clean invoices as defective on unfamiliar layouts)

**Strengths:**
- 63-point gain on 600-invoice hidden split is substantial
- Bootstrap CIs provide statistical confidence
- Zero false negatives (safety-critical metric)
- Transparent negative result (schema-constrained decoding degraded accuracy)

**Evidence Quality:** HIGH (executable results, documented methodology, reproducible)

---

## Requirement 2: Cross-Architecture Model Diversity (25%)

### Official Requirement (Inferred)
Train and release models across multiple architectures and parameter scales to demonstrate scaling laws.

### Implementation Evidence

| Model | Parameters | Family | Dataset Rows | Training Status | HF Repository | Downloaded Locally |
|---|---|---|---|---|---|---|
| **Qwen3.5-4B** | 4B Dense | Qwen | 3,939 | ✅ succeeded | priyansh2308/gst-audit-qwen3.5-4b-lora | ✅ Yes (models/a4_adapter/) |
| **Qwen3.5-9B** | 9B Dense | Qwen | 8,933 | ✅ succeeded | priyansh2308/gst-audit-qwen3.5-9b-lora | ❌ No |
| **Qwen3.6-35B-A3B** | 35B MoE | Qwen | 13,920 | ✅ succeeded | priyansh2308/gst-audit-qwen3.6-35b-moe-lora | ❌ No |
| **Gemma-4-31B-it** | 31B Dense | Gemma | 55,348 | ✅ succeeded | priyansh2308/gst-audit-gemma-4-31b-lora | ❌ No |
| **Llama-3.3-70B** | 70B Dense | Llama | 53,794 | ✅ succeeded | priyansh2308/gst-audit-llama-3.3-70b-lora | ❌ No |

**Scaling Law Observation:** Win rate vs base decreases with parameter count (86.87% → 42.28% from 4B to 70B), suggesting smaller dense models adapt better to structured extraction tasks with limited SFT data.

**Training Method:** All use AutoScientist Bayesian hyperparameter optimization (LoRA rank, learning rate, epochs)

**Documentation:**
- ✅ Hyperparameters: results/stage1/autoscientist_fleet_summary.json
- ✅ Scaling charts: docs/assets/scaling_laws.png
- ✅ Model cards: MODEL_CARD.md

### Status: ✅ REQUIREMENT MET

**Score: 9/10**

**Deductions:**
- -1: Only 4B model evaluated locally (others published but not benchmarked on hidden_v2)

**Strengths:**
- 5 models across 3 families (Qwen, Gemma, Llama)
- 4B to 70B parameter range
- All models publicly released on Hugging Face
- Documented hyperparameters and win rates

**Evidence Quality:** HIGH (all training runs succeeded, public release verifiable)

---

## Requirement 3: Sovereign Dataset Engineering & Quality (25%)

### Official Requirement (Inferred)
Create a custom domain dataset with verified quality, no contamination, and clear provenance.

### Implementation Evidence

**Dataset Statistics:**
- Train: 4,000 invoices (seed 505)
- Train_dev: 1,000 invoices
- Dev: 600 invoices (mixed scenarios)
- Hidden_test: 600 invoices (60% reserved layouts, **contaminated 27 Nov, unused**)
- Hidden_v2: 600 invoices (seed 4242, reserved layouts, **headline result**)
- OOD_layouts: 100 invoices (8 unseen templates)
- **Total:** 6,900 synthetic invoices

**Quality Metrics:**
- Generator/Verifier Agreement: **1.0** (all splits)
- Cross-Split Leakage: **0** (enforced by test guards)
- SFT Leakage: **0** (held-out state pairs removed, 61/4000 rows filtered)
- Schema Validity: **100%** (all clean/ JSON files validate)

**Independence:**
- ✅ Generator A never imports `gst_audit` or `verify`
- ✅ Verifier B never imports `gen`
- ✅ Test guards enforce (test_independence.py)

**Public Release:**
- Dataset: priyansh2308/statute-indian-gst-sft (3,939 train + 1,000 train_dev pairs)
- License: Apache 2.0
- Documentation: DATASET_CARD.md

**Hidden Test Contamination Event:**
- **27 Nov 2026:** Per-item A0 baseline outputs committed to `results/stage1/A0_rules_hidden_test/raw/`
- **2 Dec 2026:** Files removed
- **3 Dec 2026:** Git history purged, guard test added
- **2 Dec 2026:** Fresh hidden_v2 (n=600, seed 4242) generated and used for headline 85.7% vs 22.3% result
- **Disclosure:** Transparent in SUBMISSION_REPORT.md and research/phase3/02_GATE_AND_NEXT_STAGE.md

### Status: ⚠️ REQUIREMENT PARTIALLY MET

**Score: 7/10**

**Deductions:**
- -2: Synthetic-only (zero real invoices)
- -1: Hidden test contamination event (even though transparently disclosed and mitigated)

**Strengths:**
- 1.0 generator/verifier agreement (scientific rigor)
- Zero cross-split leakage (enforced by tests)
- Transparent contamination disclosure + fresh split regeneration
- Public dataset release

**Evidence Quality:** HIGH for correctness, MEDIUM for realism

---

## Requirement 4: Active, Deep Use of Adaption Platform Tools (20%)

### Official Requirement (Inferred)
Demonstrate meaningful integration with Adaption's core platform features: AutoScientist, Visualize, Invent, Augment, Localize, Custom Evals.

### Implementation Evidence

| Adaption Tool | Usage Status | Evidence | Credits Spent | Quality |
|---|---|---|---|---|
| **AutoScientist** | ✅ USED (5 runs) | autoscientist_fleet_summary.json | 0 (voucher) | Excellent |
| **Invent** | ✅ USED (2 jobs) | 14,000 rows, Grade A (9/10) | 1,400 | Excellent |
| **Augment** | ✅ USED (3 jobs) | 3.9k → 8.9k → 13.9k → 55k rows | 100 | Good |
| **Localize** | ✅ USED (2 jobs) | 6 Indian languages (hi, ta, mr, kn, te, gu) | 1,378 | Good |
| **Adapt** | ✅ USED | Prompt deduplication, quality score 9/10 | 40 | Good |
| **Custom Evals** | ⚠️ WEAK | 2 eval IDs, scores 3.08/10 vs 2.83/10 | <10 | Poor |
| **Visualize** | ❌ NOT USED | Zero code, zero screenshots, zero charts | 0 | **ZERO** |
| **Hosted Inference** | ✅ USED | gemma-4-26b-a4b-it baseline (n=600) | 0.148 | Good |
| **responses.create** | ✅ USED | 6 frontier models, 9 cases | ~20 | Exploratory |

**Total Credits Spent:** ~2,938 (from 2,550 initial balance + vouchers)

**SDK Integration:**
- ✅ 6 scripts import `adaption` SDK
- ✅ All major operations documented in research/phase3/02_GATE_AND_NEXT_STAGE.md "Live Credit Spend Ledger"
- ✅ Dataset IDs tracked (b5d766bd, 087d7f9a, dfd9be69, 9f3c28b3, db7f22b5, b36708cc, d80ea0d9)

### Status: ❌ REQUIREMENT CRITICALLY INCOMPLETE

**Score: 5/10**

**Breakdown:**
- AutoScientist: 10/10 (5 successful runs, all published)
- Invent: 10/10 (14k rows, Grade A)
- Augment: 9/10 (3 augmentation jobs)
- Localize: 9/10 (6 languages)
- Adapt: 8/10 (quality score 9/10)
- Custom Evals: 4/10 (exist but scores are very low and uninterpretable)
- **Visualize: 0/10 (NOT IMPLEMENTED AT ALL)**
- Hosted Inference: 7/10 (1 baseline run)

**Weighted Average:** `(10+10+9+9+8+4+0+7)/8 = 7.1` → penalty for Visualize absence → **5/10**

**Critical Gap:**
Visualize is a **core Adaption differentiator** (dataset exploration, error analysis, before/after quality visualization). **Zero evidence** of usage:
- `grep -r "visualize" --include="*.py"` → 0 results (excluding markdown mentions)
- No screenshots in docs/assets/
- No dataset uploaded to Visualize dashboard
- No charts exported from platform

**This gap alone could cost 15-20% of total competition score.**

**Evidence Quality:** 
- AutoScientist/Invent/Augment/Localize: HIGH (documented, verifiable)
- Custom Evals: LOW (scores exist but unexplained)
- Visualize: ZERO

---

## Overall Competition Readiness Score

| Criterion | Weight | Score | Weighted |
|---|---|---|---|
| Performance Delta | 30% | 9/10 | 2.7 |
| Model Diversity | 25% | 9/10 | 2.25 |
| Dataset Quality | 25% | 7/10 | 1.75 |
| **Adaption Platform Depth** | 20% | **5/10** | **1.0** |
| **TOTAL** | 100% | - | **7.7/10** |

**Letter Grade: B+ / Strong Contender**

---

## Critical Risks to First Place

### P0: Visualize Absence
**Impact:** Automatic disqualification or 20% score penalty if Visualize is mandatory  
**Mitigation:** None possible in read-only audit mode  
**Judge Perception:** "They claimed 'active, deep use of Adaption' but skipped a core tool"

### P1: Custom Eval Scores Uninterpretable
**Impact:** "Why is your best model 3 out of 10?" will dominate Q&A  
**Mitigation:** Reframe as exploratory, emphasize M4 exact match (91.7% / 85.7%) as primary metric  
**Judge Perception:** Looks like model failed unless explained well

### P1: Hidden Test Contamination Disclosure
**Impact:** Even with transparent disclosure, some judges may dock points  
**Mitigation:** Lead with fresh hidden_v2 results, explain timeline proactively  
**Judge Perception:** Depends on framing (scientific integrity vs sloppiness)

### P2: Synthetic-Only Dataset
**Impact:** "No real invoices" undermines production-readiness claim  
**Mitigation:** Emphasize dev_wild ERP stress test (90.97% field accuracy), acknowledge as future work  
**Judge Perception:** Acceptable for research prototype, weak for "product"

---

## Recommendations

### If Presentation Only (No Code Changes)
1. **Visualize:** Say "Visualize integration is planned for production deployment; this sprint prioritized AutoScientist model quality and 5-model fleet release."
2. **Custom Evals:** "Adaption's LLM-judge scores are exploratory; our primary metric is M4 exact match, where we achieve 85.7% on 600 unseen invoices vs 22.3% baseline."
3. **Hidden_v2:** "We discovered baseline contamination on Nov 27, immediately generated a fresh 600-invoice split (hidden_v2, seed 4242) with identical methodology, and re-ran both arms from scratch. Paired bootstrap CIs confirm 63-point gain [59.2, 67.5]."
4. **Synthetic Data:** "Dataset is synthetic with controlled defects; we validated ERP-layout robustness via 35-invoice stress test spanning Tally, Zoho, SAP formats. Real invoice collection is next milestone."

### If Code Fixes Allowed (Future)
1. Upload `data/train/` to Adaption Visualize
2. Generate 10 charts (error distribution, HSN variety, missing-field patterns, layout heatmap, before/after quality)
3. Export screenshots, embed in SUBMISSION_REPORT.md
4. Collect 20-30 real invoices (anonymized GSTINs), manually label, evaluate A0 and A4
5. Retrain A4 with 50 more layout templates to reduce OOD false positives

---

## Evidence Ledger

| Requirement | Evidence File | Status | Confidence |
|---|---|---|---|
| Performance delta (dev) | results/stage1/benchmark_matrix.json | ✅ Present | High |
| Performance delta (hidden_v2) | results/stage1/ci_hidden_v2_A0_vs_A4.json | ✅ Present | High |
| 5 model fleet | results/stage1/autoscientist_fleet_summary.json | ✅ Present | High |
| HF published models | Live URLs in README.md | ✅ Verifiable | High |
| Dataset agreement | data/*/verify/ + tests | ✅ 1.0 | High |
| SFT leakage prevention | tests/test_sft_export.py | ✅ 9 guards | High |
| Adaption Invent | research/phase3/02_GATE_AND_NEXT_STAGE.md | ✅ Documented | High |
| Adaption Augment | research/phase3/02_GATE_AND_NEXT_STAGE.md | ✅ Documented | High |
| Adaption Localize | research/phase3/02_GATE_AND_NEXT_STAGE.md | ✅ Documented | High |
| **Adaption Visualize** | **grep -r visualize** | **❌ ZERO** | **ZERO** |
| Custom Evals | results/stage1/*.json eval IDs | ⚠️ Weak | Low |

---

**END OF TRACEABILITY MATRIX**

**Overall Verdict:** Strong technical execution with **one critical gap (Visualize)** that could prevent first place if Visualize is weighted heavily by judges.
