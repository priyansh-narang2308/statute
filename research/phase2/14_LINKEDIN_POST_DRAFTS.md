# 14 — LinkedIn Post Drafts (NOT published)

Rules for both posts:
- Tag **Adaption** (linkedin.com/company/adaption-labs) and **HackCulture**.
- Use the exact name "Adaptive Intelligence Challenge".
- No balances, keys, private data or test samples.
- No performance claims until measured.

**Timing:**
- **Post A:** Tue 24 Nov, 09:30–10:30 IST (weekday morning).
- **Post B:** Fri 27 Nov, before 18:00 IST, so it is in place well before the 28 Nov winner pick. Replace every `[[…]]` with real measured numbers, or delete the line.

---

## Post A — Research kickoff

> I've started the **Adaptive Intelligence Challenge** by @Adaption × @HackCulture: build a custom model end to end, from data to open-weights release.
>
> Before writing any training code, I spent the first days on research: reading the Invent paper, the AutoScientist API spec and past winning submissions.
>
> Three things changed how I'm approaching it:
> 1️⃣ Fine-tuning on synthetic data can **lose** to the base model. The Invent paper reports a case where an untuned model beat its fine-tune. So I'll measure baselines first.
> 2️⃣ The platform's displayed win rate isn't the same as held-out performance. My evaluation set stays private and independent.
> 3️⃣ The best datasets have labels you can *prove*, not just generate.
>
> So I'm building a model for a problem with verifiable answers: **auditing Indian GST invoices** after the September 2025 rate changes. Programmatic ground truth, a small open model that can run on a laptop, and everything released openly.
>
> Building in public from here. More soon.
>
> #AdaptiveIntelligenceChallenge #Adaption #HackCulture #MachineLearning #GST #OpenSource

## Post B — Week-1 build milestone (fill only with real results)

> Week 1 of the **Adaptive Intelligence Challenge** (@Adaption × @HackCulture): GST-Audit is taking shape.
>
> What exists today:
> ✅ A rule spec covering CGST Rule 46 invoice particulars + GST 2.0 rates (effective 22 Sep 2025), each with a citation
> ✅ A synthetic invoice generator + an **independent verifier** (separate code) that recomputes every label. Agreement on `[[N]]` invoices: `[[X]]`%.
> ✅ A `[[1,000]]`-invoice dev set: clean, single- and multi-error, OCR-noisy and bilingual cases
> ✅ First baselines on Adaption-hosted models + local 3–4B models. The best prompt-only finding-F1 was `[[x.xx]]`, so there is real room to improve. `[[Only include if measured.]]`
> ✅ `[[If E3 ran:]]` Invent a Dataset generated `[[N]]` business scenarios; `[[Y]]`% passed my verifier. That's how I'm combining generative data with verification.
>
> 📊 Screenshot: Adaption Visualize breakdown of baseline errors by error type `[[if done]]`
>
> Next: build the full training set and train with AutoScientist. The hidden test set stays offline.
>
> #AdaptiveIntelligenceChallenge #Adaption #HackCulture #BuildInPublic

**Screenshots to attach (B):**
- verifier agreement output (terminal)
- baseline table
- a Visualize chart
- an anonymised sample invoice from the **dev** set (never test)

No dashboard balance.
