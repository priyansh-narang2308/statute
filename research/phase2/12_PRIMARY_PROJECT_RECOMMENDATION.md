# 12 — Primary Project Recommendation

## Recommendation (conditional on gate G1)

| Role | Project | Why |
|---|---|---|
| **Primary** | **C01: "GST-Audit": an on-device GST invoice compliance auditor** | Top score under every weighting; fully programmatic ground truth; real rule change (GST 2.0) creates a principled specialisation reason; synthetic data avoids licence and privacy issues; small open base allows zero-cash independent evaluation and an on-device privacy story |
| **Fallback** | C02: numeric claim-vs-table checker | Same verifier-first engineering, so most code is reusable; switch if G1 fails |
| **Alternative** | C03: scheme eligibility reasoner (≤10 central schemes) | Highest social impact; pursue only if C01 is blocked and time allows |

**Gate G1:** C01 is confirmed only if E1 shows that the best ≤4B base scores below about 0.6 finding-F1 prompt-only on the dev slice. No credits are needed for this.

## Final decision questions (C01)

| Question | Answer |
|---|---|
| What are we building? | A ~4B open model, fine-tuned on Adaption, that reads an Indian GST invoice (text, OCR'd, bilingual) and returns a structured, rule-cited compliance audit: expected tax, supply type, findings, verdict |
| Who needs it? | MSME accountants, CA firms, AP teams verifying supplier invoices before claiming input tax credit |
| Why does it matter? | Defective invoices risk ITC denial and a penalty of ₹10,000 or the tax amount (s.122, secondary source). Rates changed on 22 Sep 2025. |
| Why a specialised model? | Stale base knowledge (pre-GST-2.0), multi-step rule arithmetic, messy input, a strict output contract, and confidentiality (runs locally). **Headroom still to be measured (E1).** |
| What does the dataset teach? | Extraction → date-aware rule application → calibrated findings with evidence, including saying "compliant" when nothing is wrong |
| Where does data come from? | A self-written programmatic generator + official rule sources + Invent for surface vocabulary (verified) |
| How do we prove correctness? | An independent verifier recomputes every label; a hidden local test with reserved templates, HSN codes and state pairs plus hand-built invoices |
| Why will it beat the baseline? | Hypothesis: the small base lacks post-2025 rates and makes arithmetic/tax-type errors that fine-tuning on verified examples corrects. **Unproven until E4.** We test against prompt-only and hybrid baselines. |
| Adaption contribution | **Adaptive Data:** Invent (vocabulary + measured spec adherence), raw local upload, Expand/translate for Hindi variants (optional) · **Adaptive Intelligence:** AutoScientist SFT (+DPO on failure-weighted pairs if ≥12k rows), custom rubric eval for explanations · **Adaptive Interfaces:** Visualize over dataset distributions and dev-set error analysis |
| Free stack | Python, Ollama/MLX, HF/Kaggle/GitHub free tiers, Gradio (file 03) |
| Credits needed | Week 1 ≤ 150. Total planned spend ≤ 1,400 (file 15). Keep ≥ 1,150 of 2,550 in reserve. |
| Week 1 build | Spec + generator + verifier + dev set + E1 headroom + E2 hosted baselines (+E3 Invent probe if approved) |
| What will judges remember? | Side-by-side: "the base model charged IGST on an intra-state sale and used the old 12% rate; GST-Audit caught both, with rule citations, running offline on a laptop." Plus a verified dataset with a 0% label-error audit. |
| How is it released? | HF + Kaggle: merged weights (Apache-2.0 base) + adapter + GGUF/MLX quant + dataset (CC-BY-4.0, synthetic) + datasheet + eval harness on GitHub. **Pending** the organizer answer on the Enterprise-only "commercial licence" line. |
