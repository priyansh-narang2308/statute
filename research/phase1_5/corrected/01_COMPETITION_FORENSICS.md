> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/01_COMPETITION_FORENSICS.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Prize: ₹1,50,000/₹1,00,000/₹50,000 INR; USD wording removed (#2).
> - 19 Dec = 'Announcement of Top 10 Performers' with evaluation scores; NO live presentation stated (#1).
> - Timezone evidence: 2026-12-21T18:29Z is Event endDate, not deadline; deadline = 2026-12-17T18:29Z (#3).
> - Registrations 474 / impressions 2,613 as of 2026-11-23 (#4).
> - Eligibility: re-graded UNKNOWN; HackCulture T&C 18+ or 13–18 with consent (#24).

---

# 01 — Competition Forensics: Adaptive Intelligence Challenge

Access date for all sources: **2026-11-20**. Labels: VERIFIED / CORROBORATED / INFERRED / UNKNOWN / CONFLICTING.

Primary source: https://hackculture.io/hackathons/adaptive-intelligence-challenge (rendered page text, all FAQ items expanded, and the 6 embedded event images, captured via browser). Event ID in asset URLs: `6af9bc9f5be0411abaf67ce6`.

---

## 1.1 Official facts

| # | Topic | Finding | Label |
|---|---|---|---|
| 1 | Description | "Build a custom model. Set new benchmarks. Release open weights." Build a custom model through Adaption's full system, "from data to release, with the goal of setting new state-of-the-art benchmarks and releasing weights openly." | VERIFIED |
| 2 | Organizers | **Adaption** = Organizer. **HackCulture** = Innovation Partner (platform/operations). Judging = "Adaption's judges / judging panel". | VERIFIED |
| 3 | Objectives | Create or refine a dataset → train/customize with AutoScientist → analyze with Visualize → release open weights on HF + Kaggle. "Aim for a measurable performance improvement over a baseline." "Create a model that solves a real-world problem in your own domain." | VERIFIED |
| 4 | Problem statement | Single theme: **"Build, Customize & Release Your Model."** Goal: "build, train, and release a model that demonstrates your chosen capabilities and intended behaviour." Domain is open. | VERIFIED |
| 5 | Tracks | One track/theme only. No domain categories (unlike the earlier AutoScientist Challenge). | VERIFIED |
| 6 | Eligibility | "Open globally to builders, researchers, engineers and domain experts. The challenge is aimed at working professionals." | VERIFIED (ambiguity: see discrepancies) |
| 7 | Registration | Register on HackCulture; **signing up on Adaption "through the link shared after registration is mandatory"**. Registration window 19 Nov 18:00 → 17 Dec 23:59 IST. | VERIFIED |
| 8 | Participation | **Individual only.** "Each participant registers, builds and submits on their own." | VERIFIED |
| 9 | Submission requirements | Brief idea description + **Kaggle link + Hugging Face link** (required). Optional: GitHub repo, social post links, additional URL. Rules §3: final model "released with open weights and submitted on both Kaggle and Hugging Face"; "include a model card, documentation and enough detail for the results to be reproduced." | VERIFIED |
| 10 | Deadline & timezone | Submission window **10 Dec 2026 18:00 → 17 Dec 2026 23:59 IST (UTC+05:30) = 18:29 UTC 17 Dec**. Timezone verified from page ISO timestamps: `2026-11-19T12:30:00Z` ↔ "19 Nov 06:00 PM", `2026-12-21T18:29:00Z` ↔ "21 Dec 11:59 PM". | VERIFIED |
| 11 | Judging criteria | (1) Measurable performance improvement over baseline; (2) Quality and originality of the adapted training dataset; (3) Real-world applicability and impact; (4) Technical implementation and use of Adaptive Data, AutoScientist and Visualize; (5) Open release quality (model card, documentation, reproducibility) and submission on Kaggle and HF. | VERIFIED |
| 12 | Weights | **Not published.** No rubric points or ordering weights. | UNKNOWN |
| 13 | Demo requirements | No demo required at submission. Shortlisted finalists **present live to Adaption's judges on 19 Dec 11:00–18:00 IST**. Demo/presentation is therefore decisive for final ranking. | VERIFIED (presentation); demo format UNKNOWN |
| 14 | Dataset requirements | "Create or refine a dataset"; judged on "quality and originality of the **adapted** training dataset". No explicit requirement to *publish* the dataset (contrast: earlier AutoScientist Challenge required it). | VERIFIED text; dataset-publication obligation UNKNOWN (strongly advisable — INFERRED) |
| 15 | Model requirements | Custom model trained via Adaption; open weights; model card. No base-model, size, or modality restriction stated. | VERIFIED |
| 16 | Mandatory technology | Adaptive Data, AutoScientist and Visualize named in criterion 4. Adaption signup mandatory. | VERIFIED |
| 17 | External models / APIs | "Participants may use third-party tools, libraries, APIs or other resources where permitted… in accordance with their applicable terms and licenses." | VERIFIED |
| 18 | Open-source release | Open weights on both Kaggle and Hugging Face. License not specified. | VERIFIED / license UNKNOWN |
| 19 | IP / licensing | Not specified beyond "original work" and third-party license compliance. | UNKNOWN |
| 20 | Prizes | Winner $1,500; 1st runner-up $1,000; 2nd runner-up $500 ("$3K prize pool"); participation certificate. Weekly goodies: Logitech MX Keypad (wk1), Logitech MX Master 4 (wk2), Marshall speaker (wk3). | VERIFIED (currency CONFLICTING, see below) |
| 21 | Disqualification | Plagiarism, falsification, impersonation, misrepresentation of work; rule violations; false/misleading info; misconduct. Submissions **cannot be modified after submission**. Organizers may change rules/criteria. | VERIFIED |

### Schedule (all IST)

| Phase | Window |
|---|---|
| Registration (Live) | 19 Nov 18:00 → 17 Dec 23:59 |
| Weekly challenge 1 | 23–28 Nov (winner Sat 28 Nov) |
| Weekly challenge 2 | 29 Nov–05 Dec (winner Sat 05 Dec) |
| AMA 1 | 3 Dec 18:00 |
| Weekly challenge 3 | 06–12 Dec (winner Sat 12 Dec) |
| Build & Final Submission | 10 Dec 18:00 → 17 Dec 23:59 |
| AMA 2 | 16 Dec 18:00 |
| Evaluations & Judging (shortlisting) | 18 Dec 10:00 → 19 Dec 22:00 |
| Finalist presentations | 19 Dec 11:00 → 18:00 |
| Winner announcement | 21 Dec |

Competitive landscape snapshot (page sidebar, 2026-11-20): **7 registrations, 165 impressions**. Field is small *today*; it will grow (VERIFIED snapshot; growth INFERRED).

### Weekly challenges (separate activity)
- Winner = top Adaption **token/credit usage** in that week's window **plus** a LinkedIn post tagging Adaption and HackCulture. No HackCulture submission needed. Registered participants only. (VERIFIED from page + images "How to win".)
- This directly conflicts with credit conservation. Treat as optional; never let it drain the final-project budget (see 08).

---

## 1.2 Competition identity & discrepancy report

Related Adaption events found (all **independent, earlier** events — not the same competition):

| Event | Dates | Host | Key differences |
|---|---|---|---|
| Uncharted Data Challenge | Apr 10 – May 1, 2026 | Adaption | Dataset-only; weighted criteria 40/35/25 (underserved domain / scarce data / under-resourced language); $20K |
| AutoScientist Challenge Part 1 & 2 | Jun 8 – Aug 10, 2026 | Adaption | 10–12 categories; **judged on Adaption's undisclosed held-out test sets**; required dataset + weights on HF & Kaggle; $50K (terms) vs $60K (blog) |
| HackIndia AI Agents Hackathon (w/ Adaption) | ~Jun 2026 | HackIndia | Separate event |
| LovHack S3 (Adaption sponsor) | — | LovHack | Credits sponsorship only |
| **Adaptive Intelligence Challenge** | **Nov 19 – Dec 21, 2026** | **Adaption × HackCulture** | **This competition.** Single theme, judged by panel + finalist presentations, no disclosed held-out test set |

No "Hackyard Adaption challenge" or "Adaption Dataset Challenge" under that exact name was found (searched; UNKNOWN whether it exists).

**Do not import rules from the AutoScientist Challenge.** In particular: there is **no statement that Adaption will run a held-out test set** in this challenge. "Measurable improvement over baseline" must therefore be demonstrated by *us*.

### Discrepancy table

| Topic | Source A | Source B | Verified conclusion | Evidence |
|---|---|---|---|---|
| Prize currency | "$3K prize pool", $1,500/$1,000/$500 | Schedule + banner image: "combined prize pool of ₹3,00,000" | CONFLICTING. ₹3,00,000 ≈ US$3.3–3.6K (INFERRED rate). Ask organizers which currency is paid. | Event page Prizes vs Schedule/banner |
| Credits | "Get 1,000 Adaption credits when you sign up" | "claim your 1,000 + 250 credits" | CONFLICTING; user screenshot shows 1,000 + 250 banner. Actual balance must be read in-app. | Highlights vs Participation Process |
| Bonus credits | "bonus credits for social media posts and weekly challenges"; "Earn bonus Adaption Credits by sharing your project on social media*" | "No additional credits will be provided." | CONFLICTING. Asterisk terms not shown anywhere. Assume **no** extra credits until confirmed. | Highlights / Schedule vs Note |
| Team vs individual | "Individual Participation" everywhere | "top 3 winning teams" (schedule) | Individual (rules are explicit). "Teams" is template wording. | Rules §1, FAQ |
| AMA 1 timing | Dec 3, "held just after the submission window opens" | Submission window opens Dec 10 | CONFLICTING; date likely right, text stale (INFERRED). | Events section |
| Weekly metric | "Number of tokens utilised" / "Every token you use… is tracked" | "top Adaption credit usage" | CONFLICTING wording; tokens vs credits not defined. | Guidelines vs Prizes/FAQ |
| Eligibility | "Open globally" | "aimed at working professionals" | Probably open to all; "aimed at" is not exclusionary (INFERRED). Confirm if user is a student. | Eligibility |
| HF/Kaggle publishing | Challenge: "Export and release. Publish open weights to Hugging Face and Kaggle." | Docs: dataset `publish` endpoint "Currently returns 501 — not yet implemented"; model release = **manual** download + upload | Release is **manual** for models; dataset publish via API not operational (app export links exist for datasets). | docs `/api/resources/datasets/methods/publish`, `/autoscientist/download-the-model` |
| What is "submitted" | Rules: "final idea submission" | Schedule: "Submit your idea description, Kaggle and Hugging Face links, project repository" | Submission = a **built, released model**, not just an idea. | Schedule + Rules §3 |

---

## 1.3 Judging intelligence matrix

| Criterion (literal) | What judges likely measure | Observable evidence of excellence | Mediocre | Exceptional | Evidence to prepare | Likely competitor misunderstanding |
|---|---|---|---|---|---|---|
| **C1 Measurable performance improvement over baseline** | Is there a real, quantified delta vs the untuned base model (and ideally vs stronger references) on data the model never saw? | Held-out test set built independently of the training generator; base vs tuned on identical prompts/decoding; CIs; per-category breakdown; external benchmark if applicable | Quoting AutoScientist `best_win_rate` alone (it is computed on evaluations *derived from the training dataset*) | Independent held-out set + objective/verifiable metric + LLM-judge with bias controls + comparison to a much larger model + ablations showing *why* | Eval harness repo, frozen test set with hash, results table with n and 95% CI, error analysis | Treating "run succeeded" or training win rate as proof of improvement |
| **C2 Quality & originality of the adapted training dataset** | Is the dataset novel (not a re-skin of Alpaca/GSM8K), correct, diverse, purposeful, documented? | Platform quality score before/after, custom-eval rubric scores, DCScore diversity, dedup rate, label-correctness audit, datasheet | 1,000 generic Invent rows with no audit | A dataset that did not exist before, with verifiable labels or audited samples, explicit behavioral spec, coverage map (from Visualize), published on HF/Kaggle with a datasheet | Dataset card, quality metrics, audit log, Visualize screenshots | Equating size with quality; skipping the "adapted" step |
| **C3 Real-world applicability & impact** | Would someone actually deploy this? Who benefits? | Named user/problem, realistic inputs, cost/latency argument (small model), failure-mode honesty | Vague "assistant for X" | Concrete workflow, measurable operational value (e.g., 8B model matching 100B+ on task at ~1/50 cost), demo on realistic inputs | Problem statement, deployment story, cost comparison | Picking a flashy domain with no user |
| **C4 Technical implementation & use of Adaptive Data, AutoScientist, Visualize** | Did you use the platform deeply and correctly, not as a checkbox? | Purposeful use of Invent/Forge/Blueprint/Expand/Extend-Trajectories/custom-evals, AutoScientist runs with interpreted diagnostics, Visualize driving a data decision | One Invent call + one default AutoScientist run, no Visualize | Each tool justified by a measured effect (ablation), Visualize finding → targeted data fix → measured gain | Pipeline diagram, run IDs, config snapshots (`best-launch-config`), Visualize chart exports | Ignoring Visualize (it is app-only and undocumented in the API docs) |
| **C5 Open release quality** | Can a stranger reproduce and use it? | HF + Kaggle model pages, model card (intended use, limits, eval, license, base model), runnable notebook, pinned versions, seeds | Raw adapter dump, empty card | Model card with eval tables, Kaggle notebook that reproduces the eval end-to-end, dataset card, GitHub repo, license compliance with base model | Cards, notebooks, repo, release checklist | Uploading only a LoRA without base-model/loading instructions |

**Unstated but decisive factors (INFERRED):**
- **Finalist presentation (19 Dec)**: clarity of story + live demo quality decides rank among shortlisted entries.
- **Alignment with Adaption's thesis** (co-founder Sara Hooker; "slow death of scaling", efficiency, small models, multilingual reach, specification/control). Small-model-beats-big-model and under-served-language stories map directly onto company messaging.
- **Scientific honesty**: Adaption's own research posts emphasise held-out evaluation and caveats ("This is an average, not a guarantee"). Overclaiming is a risk with a research-led judging panel.
- **Shareability**: the previous Data & Visualization winner shipped live demos, Kaggle notebooks and social posts.

Exact weights are unavailable; any weighting we use in Phase 2 is an analytical estimate, not a published rule.
