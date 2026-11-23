# 11 — Phase 3 Build Gate: the kill-test

**Verdict: CONDITIONAL GO, for a reshaped GST-Audit.** We build the local, zero-credit Week 1 pieces now. We spend credits on training **only if** the headroom test (06) lands in the GO or CONDITIONAL band.

The Phase 2 version (a model that "audits" end-to-end and learns rates) **fails** this review and is retired. See 00, B1 and B2.

## The ten questions

| # | Question | Answer | Confidence |
|---|---|---|---|
| 1 | **Is it worth building?** | **Yes, as a scoped pre-check.** There is a real legal mechanism here: s.14's three-date rule, s.10's delivery-based place of supply, and three amendments to the rate table in 14 months. Plain-PDF invoices from small suppliers are not covered by the IRP. Demand is **not** proven: 0 interviews. | Medium |
| 2 | **Is there a defensible ML contribution?** | **Only a narrow one:** turning noisy, unlabelled invoice text into strict JSON, and knowing when a fact is missing (calibrated abstention). The checks themselves are code. It is defensible **only if** A4 beats A3 by the margin in 07 §4. | **Unproven.** This is the main risk. |
| 3 | **Is a custom model required?** | Not for correctness: a large hosted model plus the engine may match it. The case for a custom model is **on-device size + privacy + strict schema + abstention**. If A3 at 4B is already ≥ 0.90, it is **not** required. 06 decides. | Low–medium |
| 4 | **Can the dataset be built legally and technically?** | **Yes.** It is fully synthetic. Identities are fictional, using a Q-marker PAN convention that must be verified. Law is quoted in short spans (Gazette matter is allowed under s.52(1)(q)). The generator and verifier are independent, with 100% arithmetic agreement and 60 legally anchored golden cases. Limitation: both programs share one rate table (common-mode risk). | High |
| 5 | **Is the rules engine traceable?** | **Yes, by design.** Every finding carries a rule_ref. Every rate row carries notification + S.No. + verification date. A traceability table links check → rule → test. Five provisions were read verbatim today. Notification entries are still secondary and must be upgraded before use (10, Mon). | High for design; medium for current content |
| 6 | **Can local hardware test the base model?** | **Partly today, fully with a download.** `qwen3.5:2b` and `gemma4:e2b` are cached, giving a zero-download Stage 0. A true 4B test needs a `qwen3.5:4b` pull, size UNKNOWN until shown. Evaluating the fine-tuned model needs about 8 GB more for a bf16 merge. 17 GB free is tight but workable. | Medium |
| 7 | **Can Adaption be integrated within existing credits?** | **Probably.** The hosted baseline costs ≈0.3–2.4 credits. Training is Qwen3.5-4B SFT via AutoScientist (≥1,000 rows; we plan 3–6k), and its **price is UNKNOWN** (no estimate in the docs). The cap: stop if a quote exceeds 300. A balance of 2,550 leaves a wide margin unless training is far more expensive than expected. | Medium |
| 8 | **Is zero cash feasible?** | **Yes.** There is no payment method on file, so no charge is possible. All tooling is free: Python, Ollama, HF free tier, GitHub. | High |
| 9 | **What must change before implementation?** | (a) Hybrid architecture: no rates in weights. (b) Verdicts renamed: no "COMPLIANT". (c) s.14 and s.10 logic plus NEEDS_REVIEW. (d) Amount-in-words demoted to INFO. (e) Scope cut to domestic B2B goods, non-e-invoice. (f) Pre-registered bands (06 §5) and the success margin (07 §4). (g) Verify the rate rows against gazette PDFs. (h) Banner and post fixed (12). (i) Run interviews before claiming demand. | — |
| 10 | **What exact result makes us abandon it?** | **Any one of these:** (1) Stage 0 or 1 lands in the **NO-GO band**: best untuned + engine ≥ 0.90 M4, noisy ≥ 0.85, abstention F1 ≥ 0.85. (2) **A0 rules-only ≥ 0.85** on the noise-heavy slice. (3) After training, H1 fails 07 §4: Δ < +10 pp, or CI lower bound < +3 pp, or an FN-rate regression > 2 pp. In that case we publish the negative result honestly and do not spin it. (4) The AutoScientist quote is > 300 credits for one run. (5) ≥ 4 of 5 interviewees say supplier-invoice checking is not a pain. Effect: the product story collapses, although the ML result could still be published. | Fixed now |

## Comparison: is GST-Audit still the best choice?

Re-scored after the corrections. The C02/C03 rows are Phase 2 concepts re-examined with the same lens, i.e. "is the checking deterministic, and what is left for ML?":

| Concept | What is left for the model after an honest split | Headroom risk | Ground truth | Judge appeal | Overall |
|---|---|---|---|---|---|
| **GST-Audit (reshaped)** | Noisy invoice → strict JSON + missing-fact abstention | **Medium–high**: invoice extraction is a well-trodden task for LLMs | Programmatic + golden | High (concrete, Indian, law-cited, offline) | **Best of the three, conditional** |
| C02 numeric claim-vs-table checker | Map a free-text claim to a table cell + compute | **High**: the same extraction-then-compute shape, and big models already do it | Programmatic | Medium (more generic) | Fallback |
| C03 scheme-eligibility reasoner | Read a citizen's free-text situation → facts → rules | Medium: eliciting facts from vague narratives is harder for small models | Hand-built rules for ≤10 schemes; legal research heavy | High social impact | Alternative |

**Important correlation:** if GST-Audit fails headroom because small models already extract well, **C02 will likely fail for the same reason.**

The fallback should therefore move toward where small models are *known* to struggle: **abstention and missing-fact detection from vague text**, which is C03's core.

**Updated fallback order:**
1. **C03-lite.** Same engine pattern, with ≤5 central schemes whose criteria are in official PIB/ministry text. The model's job is to extract facts from a free-text situation and flag the missing ones.
2. C02.

**Cheap insurance:** in Week 1 (Thu), run a 100-item headroom probe for C03-lite's fact-extraction on the cached 2B models. It costs zero credits and about 3 hours, so the fallback is not chosen blind.

## Is it "the best solution of all time"?
No, and we should not say that. It is the strongest option **among the ones we examined**, after removing two design flaws that a sharp judge would have caught. Whether it is *good* depends on one number we do not have yet: the Stage 0/1 headroom result.

## Gate checklist before Phase 3 credits

- [ ] You accept 02 (scope) and 03 (architecture)
- [ ] Rate rows upgraded to PRIMARY-VERBATIM
- [ ] Engine: 150 tests + golden 60/60
- [ ] Generator/verifier agreement: 100% arithmetic
- [ ] Headroom Stage 0 (and Stage 1 if approved) in the GO or CONDITIONAL band
- [ ] P2 + P4 pre-flight shown and approved by you
