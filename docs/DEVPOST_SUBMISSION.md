# Hackathon Portal Submission Copy (Devpost / HackCulture)

## Project Name
**Statute**

## Tagline / One-Liner
Sovereign adaptive intelligence pairing Adaption-trained 4B–70B neural extractors with a deterministic Indian GST statutory compliance engine (`85.7%` vs `22.3%` regex exact match on 600 fresh unseen invoices, +63.3 pp [95% CI +59.2, +67.5]; `91.7%` vs `78.3%` on dev).

## Links to Include in Submission Form
- **GitHub Repository:** `https://github.com/priyansh-narang2308/statute`
- **Technical Submission Report:** `https://github.com/priyansh-narang2308/statute/blob/main/docs/SUBMISSION_REPORT.md`
- **Interactive 1-Click Reproducibility Notebook:** `https://github.com/priyansh-narang2308/statute/blob/main/notebooks/statute_interactive_audit_demo.ipynb`
- **Hugging Face Dataset:** `https://huggingface.co/datasets/priyansh2308/statute-indian-gst-sft`
- **Hugging Face Model Fleet (5 Fine-Tuned Architectures):**
  - Qwen3.5-4B (Flagship Local `A4` — 86.87% Adaption Win Rate): `https://huggingface.co/priyansh2308/gst-audit-qwen3.5-4b-lora`
  - Qwen3.5-9B (Deep LoRA `r=64`): `https://huggingface.co/priyansh2308/gst-audit-qwen3.5-9b-lora`
  - Qwen3.6-35B-A3B (MoE): `https://huggingface.co/priyansh2308/gst-audit-qwen3.6-35b-moe-lora`
  - Gemma-4-31B-it (55k Multilingual Corpus): `https://huggingface.co/priyansh2308/gst-audit-gemma-4-31b-lora`
  - Llama-3.3-70B-Instruct (53k Augmented Corpus): `https://huggingface.co/priyansh2308/gst-audit-llama-3.3-70b-lora`

---

## Elevator Pitch & Problem Statement
Auditing Indian Goods and Services Tax (GST) B2B invoices requires zero-hallucination precision across Rule 46 invoice particulars, Mod-36 GSTIN checksums, IGST Act Sections 7/8/10 Place of Supply, and CGST Act Section 14 rate-change time-of-supply rules (including the 4-working-day bank credit proviso).

General-purpose LLMs fail completely when asked to do end-to-end tax auditing from a prompt (`0.0%` exact match on hosted `gemma-4-26b-a4b-it`, `0.8%–1.7%` on local `gemma4:e2b`, triggering 81%–100% false positives on clean invoices). Conversely, classical regex extractors (`A0`) look brittlely strong on known dev layouts (`78.3%`) but collapse to **`17.5%` (`n=600`) / `20.6%` (`n=97`)** on unseen templates in our held-out `hidden_test` split.

## How We Built It (Adaption Platform + Deterministic Legal Engine)
1. **Strict Separation of Sensory Parsing and Legal Reasoning:** Language models only emit typed `extraction.v2` JSON; every rupee, rate, checksum, and statutory citation (`rule_ref`) is verified deterministically in `src/gst_audit/` (259 passing pytest unit tests). Uncovered regimes abstain cleanly (`NEEDS_REVIEW` / `OUT_OF_SCOPE`).
2. **Independent Data Pipeline:** Independent `Generator A` (`src/gen/`) and `Verifier B` (`src/verify/`) achieve `1.0` mathematical agreement while keeping `data/hidden/` out of training and uploads (per-item baseline outputs were committed by mistake on 27 Nov and removed on 2 Dec; a fresh hidden split will be used for the final number). Clean canonical SFT data (`3,939` train + `1,000` dev pairs) is published openly on Hugging Face.
3. **Full-Stack Adaption SDK Utilization:**
   - Scaled corpora with `datasets.adapt`, `datasets.augment`, `datasets.localize` across **6 Indian languages** (`hi, ta, mr, kn, te, gu`, up to 55,348 rows per corpus), `datasets.invent` (14,000 statutory dispute and forensic fraud rows across two Grade A jobs), and `datasets.custom_evals` (exploratory rubric scores 3.88 vs 3.26 / 10).
   - Trained **5 architectures across 3 model families (4B to 70B)** using **Adaption AutoScientist** on 8x H100 clusters.
   - Quantized our winning 4B adapter (`gst-audit-a4:latest`, 2.7 GB GGUF) for 100% offline execution inside our local FastAPI audit web app (`scripts/run_app.sh`).
4. **Post-Competition Championship Frontiers:**
   - **Frontier 1 (Synthetic ERP-Style Stress Set):** Generated 35 synthetic B2B invoices modelled on across 7 sectors and 5 ERP layouts (Tally, Zoho, SAP, Marg, Busy). On this benchmark, classical regex collapsed to 0.0% exact match and 43.64% field accuracy, whereas fine-tuned `A4` achieved 90.97% field accuracy and 31.4% exact match (verdict accuracy 48.6% vs 45.7%; false-positive rate remains high).
   - **Frontier 2 (Interactive Comparison Arena, Financial Risk Engine & Form DRC-01A Exporter):** Integrated interactive dual-reader side-by-side comparison, an automated financial exposure calculator (CGST Section 16, 73, 50, 122), and an official 1-click **Form GST DRC-01A Pre-Notice Exporter** with print/PDF styling.
   - **Frontier 4 (1-Click Kaggle / Colab Demo Notebook):** Self-contained executable demo notebook ([notebooks/statute_interactive_audit_demo.ipynb](file:///Users/priyanshnarang/Developer/adaption-hack/notebooks/statute_interactive_audit_demo.ipynb)) allowing judges to evaluate 5 pre-loaded commercial scenarios or paste custom invoices with zero local installation.
   - **Frontier 5 (Judge Pitch Deck & Video Demonstration):** Authored a second-by-second 3-minute video walkthrough script ([docs/DEMO_VIDEO_SCRIPT.md](file:///Users/priyanshnarang/Developer/adaption-hack/docs/DEMO_VIDEO_SCRIPT.md)) and an executive 10-slide championship deck with judge FAQ prep ([docs/PRESENTATION_DECK.md](file:///Users/priyanshnarang/Developer/adaption-hack/docs/PRESENTATION_DECK.md)) for the December 19 presentation.

## Key Results
- **Unseen-template result (`hidden_v2`, n=600):** **`85.7%` vs `22.3%` exact match on 600 fresh unseen invoices (`hidden_v2`), +63.3 pp (95% CI +59.2 to +67.5); verdict accuracy `92.2%` vs `52.0%`; `0` false negatives.**
- **91.67% Exact Match on Dev Subset (`n=120`):** `95.83%` verdict accuracy, `6.38%` false-positive rate (down from `68.1%` untuned / `23.4%` regex), and **`0.0%` false-negative rate**.
- **Unseen-layout stress test (`ood_layouts`, n=100):** on 100 synthetic invoices in 8 layouts never seen in any split (`ood_layouts`), `41%` vs `5%` exact (+36 pp, 95% CI +26 to +46), field accuracy `96.4%` vs `47.9%`, `0` false negatives. Main known weakness: on unfamiliar layouts the model sometimes leaves a unit or grand total blank, causing false "missing field" flags (false-positive rate `68.6%`).
- **Negative result we kept:** forcing a strict JSON schema at decode time made every raw output valid but cut accuracy, so we kept unconstrained decoding plus a deterministic repair step.
- **Synthetic ERP-style stress set (`n=35`):** field accuracy `90.97%` vs `43.64%` for regex; exact match `31.4%` vs `0%`.
