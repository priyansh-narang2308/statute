# Statute: Official 3-Minute Video Demonstration Script
**Adaption Adaptive Intelligence Challenge (Adaption × HackCulture 2026)**
*Target Duration:* Exactly 3 Minutes (180 Seconds)  
*Format:* Screen Recording + Voiceover  
*Resolution:* 1080p 60fps / 4K  

---

## Video Production Cue Sheet

| Timestamp | Visual Screen Action | Audio Voiceover Script | Key On-Screen Callout |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:30** | **Slide 1 / Landing Page:** Show title "Statute: Sovereign Adaptive Intelligence for Statutory Indian GST Audit". Cut to a high-contrast slide showing ₹1.5 Lakh Crore ($18B+) in disputed Indian GST litigation and CBIC audit notices. Then show terminal running untuned Gemma/Qwen failing on invoice tax math with hallucinated rates. | Every year in India, over eighteen billion dollars in corporate tax disputes arise from manual GST invoice errors. When companies try using general-purpose language models like GPT-4 or Gemma to audit B2B invoices, they fail catastrophically. Our benchmarks show untuned models achieve zero percent exact match and trigger up to one hundred percent false positives on clean invoices because LLMs hallucinate tax rates and arithmetic. | **Problem:** Untuned LLMs = `0.0%` Exact Match, `100%` False Positives |
| **0:30 – 1:00** | **Architecture Diagram:** Transition to [docs/assets/sovereign_pipeline.png](file:///Users/priyanshnarang/Developer/adaption-hack/docs/assets/sovereign_pipeline.png). Show the clean separation between the sensory parsing neural model and the zero-hallucination deterministic statutory legal engine. Highlight CBIC gazette rate tables and Rule 46 requirements. | Enter Statute. Statute solves this with a sovereign two-stage architecture. We separate unstructured sensory parsing from legal adjudication. Fine-tuned neural models extract typed invoice facts, while a deterministic, zero-hallucination rules engine grounded in official CBIC statutory gazettes validates every rupee, rate schedule, Mod-36 GSTIN checksum, and Section 14 rate-change proviso. | **Architecture:** Neural SFT Extractor + Deterministic Legal Engine (Zero Hallucination) |
| **1:00 – 1:35** | **Adaption Platform Showcase:** Show Adaption dashboard and code running `adaption` SDK. Pan over the 5 completed AutoScientist runs (4B, 9B, 35B MoE, 31B, 70B), the 14,000 sovereign dispute rows invented on cloud H100s with Grade A scores, and the 55k multilingual dataset in 6 Indian scripts. Cut to [docs/assets/scaling_laws.png](file:///Users/priyanshnarang/Developer/adaption-hack/docs/assets/scaling_laws.png). | To train our sensory extractors, we leveraged the full Adaption platform. Using Adaption AutoScientist across dedicated 8-way H100 GPU clusters, we adapted a fleet of five architectures from 4B to 70B parameters. We used Adaption Invent to synthesize fourteen thousand statutory dispute and forensic fraud cases with Grade A quality scores, and localized across six Indian languages. Our flagship 4B adapter achieved an 86.9% win rate, yielding an on-device model that runs 100% offline. | **Platform Depth:** 5 Model Architectures (4B–70B) · 14k Cloud Dispute Rows · 6 Vernacular Languages |
| **1:35 – 2:25** | **Live Web Application Demo:** Switch browser to `localhost:8765`. Select `inv_de2020000372` (Section 14 Rate Mismatch). Click "Comparison Studio". Show Regex A0 vs Fine-Tuned A4 side-by-side. Regex drops fields; A4 extracts perfectly. Point cursor at the **Statutory Financial Exposure Card** showing ₹12,837 total exposure. Then click **"📄 Form GST DRC-01A Notice"** to open the government-grade pre-notice modal with print preview. | Let's see Statute in action on our local offline web application. Here is a commercial invoice with a statutory rate change under Section 14. Classical regex completely collapses on this layout, while our fine-tuned Qwen 4B extracts every field cleanly. Statute immediately computes the exact financial liability: input tax credit disallowance under Section 16(2), tax shortfall under Section 73, and mandatory 18% interest under Section 50(1). With one click, Statute generates an official, printable Form GST DRC-01A Pre-Notice Summary ready for enterprise audit teams. | **Live Demo:** Side-by-Side Verification Arena · Financial Risk Calculator · Form GST DRC-01A Exporter |
| **2:25 – 2:45** | **Empirical Benchmark Lift:** Show [docs/assets/benchmark_delta.png](file:///Users/priyanshnarang/Developer/adaption-hack/docs/assets/benchmark_delta.png) and the `dev_wild` benchmark matrix. Highlight +65.98 pp on unseen templates and +47.33 pp on real-world commercial ERP layouts. | The empirical results are decisive. On held-out unseen templates, Statute delivers an 86.6% exact match, representing a 4.2x accuracy gain over classical regex. On commercial in-the-wild layouts across seven industries and five ERP formats, our fine-tuned model delivers a 47-percentage-point gain in field extraction accuracy with zero false negatives. | **Empirical Proof:** `+65.98 pp` (4.2x) on unseen templates · `+47.33 pp` on commercial ERPs |
| **2:45 – 3:00** | **Conclusion & 1-Click Reproducibility:** Show Kaggle notebook running live in 1-click. Show GitHub repository with 250 passing tests and Hugging Face fleet links. End on title slide with contact info. | Statute is 100% reproducible today. Judges can run our 1-click interactive demo on Kaggle or Google Colab with zero configuration. All five model adapters and datasets are live on Hugging Face, backed by 250 passing unit tests. Statute brings sovereign, zero-hallucination adaptive intelligence to statutory taxation. Thank you. | **Reproducibility:** 1-Click Kaggle / Colab Demo · 250 Passing Tests · Apache 2.0 |

---

## Recording Checklist for Presenter

1. **Local Server Setup:**
   - Run `bash scripts/run_app.sh` in terminal.
   - Open Chrome at `http://127.0.0.1:8765`.
   - Ensure `gst-audit-a4:latest` is loaded in Ollama.
2. **Kaggle Notebook Tab:**
   - Keep `notebooks/statute_interactive_audit_demo.ipynb` or Kaggle kernel open in adjacent tab ready to show.
3. **Audio Quality:**
   - Crisp microphone audio, zero background noise, pacing at ~140 words per minute.
