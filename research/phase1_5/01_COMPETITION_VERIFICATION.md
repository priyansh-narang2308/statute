# 01 — Competition Verification (authoritative)

Retrieved 2026-11-23 from the rendered event page in a real browser: https://hackculture.io/hackathons/adaptive-intelligence-challenge
- `article:published_time` 2026-11-15T14:07:27Z
- `article:modified_time` **2026-11-20T18:52:39Z**, i.e. the page changed after the Phase 1 capture.

**Timezone proof:**
- JSON-LD `startDate` = `2026-11-19T12:30:00Z`.
- The rendered page shows "19 Nov 2026, 06:00 PM" for the same moment.
- Therefore the displayed times are UTC+05:30 (IST). VERIFIED.

**All UTC values below are derived from this offset.** The only raw machine timestamps on the page are the two JSON-LD fields (start and end).

## 1. Timeline

| # | Activity | Source text (rendered) | Raw timestamp | UTC | IST | Status |
|---|---|---|---|---|---|---|
| 1 | Registration opens | "Registration 19 Nov 2026, 06:00 PM" | JSON-LD `startDate 2026-11-19T12:30:00Z` | 2026-11-19 12:30 | 19 Nov 18:00 | VERIFIED |
| 2 | Registration closes | "– 17 Dec 2026, 11:59 PM" | none (derived) | 2026-12-17 18:29 | 17 Dec 23:59 | VERIFIED (text) |
| 3 | Weekly challenge 1 | Image: "23–28 Nov", prize Logitech MX Keypad, winners 28 Nov | none (image) | 2026-11-23 → 11-28 (exact hours UNKNOWN) | — | VERIFIED (image text); hours UNKNOWN |
| 4 | Weekly challenge 2 | Image: "29 Nov – 5 Dec", MX Master 4 | none | — | — | VERIFIED (image) |
| 5 | Weekly challenge 3 | Image: "6–12 Dec", Marshall speaker | none | — | — | VERIFIED (image) |
| 6 | AMA 1 | "Dec 3, 6:00 PM" — text says "just after the submission window opens" | none | 2026-12-03 12:30 | 3 Dec 18:00 | Date VERIFIED; description CONFLICTING (window opens 10 Dec) |
| 7 | Build & Final Submission ("Elimination round") opens | "10 Dec 2026, 06:00 PM" | none | 2026-12-10 12:30 | 10 Dec 18:00 | VERIFIED |
| 8 | AMA 2 | "Dec 16, 6:00 PM" | none | 2026-12-16 12:30 | 16 Dec 18:00 | VERIFIED |
| 9 | **Submission deadline** | "– 17 Dec 2026, 11:59 PM" | none | **2026-12-17 18:29** | **17 Dec 23:59** | VERIFIED |
| 10 | Evaluations & Judging | "18 Dec 10:00 AM – 19 Dec 10:00 PM": "All submissions will be verified and evaluated… top-performing submissions shortlisted by Adaption's judging panel" | none | 2026-12-18 04:30 → 12-19 16:30 | — | VERIFIED |
| 11 | Top-10 announcement | "19 Dec 11:00 AM – 6:00 PM": "Announcement of Top 10 Performers… with their evaluation scores made available for review. From these, Adaption will select the top 3 winners based on its evaluation metrics." | none | 2026-12-19 05:30 → 12:30 | — | VERIFIED. **No live presentation is mentioned.** |
| 12 | Winner announcement | "21 Dec 10:00 AM – 10:00 PM" | none | 2026-12-21 04:30 → 16:30 | — | VERIFIED |
| 13 | **Event end** (not the deadline) | — | JSON-LD `endDate 2026-12-21T18:29:00Z` | 2026-12-21 18:29 | 21 Dec 23:59 | VERIFIED |

- The event end (#13) and the submission deadline (#9) are **distinct**. Phase 1 conflated their evidence, though its conclusion was correct.
- **Internal working deadline (recommendation, not a rule):** the submission is immutable, so target final submission by **17 Dec 18:00 IST**, leaving a 6-hour buffer.

## 2. Judging recheck
- The five criteria (C1–C5) are unchanged in wording versus Phase 1. They are VERIFIED, with no weights published (UNKNOWN).
- **The change:** the final step is "Top 10 with evaluation scores", after which "Adaption will select the top 3 winners **based on its evaluation metrics**". The process is therefore score-driven. Whether those scores are the rubric (C1–C5), platform metrics (leaderboard / held-out domain win rate), or both is **UNKNOWN**.
- **Implication (INFERRED):**
  - Optimize for both the rubric and measurable model quality, as reproducible numbers.
  - The prior emphasis on a live pitch is no longer supported by the page.
  - Documentation must stand on its own, because there may be no chance to explain it live.

## 3. Prizes, credits and weekly challenges (current)
- **Prizes:** ₹1,50,000 / ₹1,00,000 / ₹50,000 cash, "₹3L prize pool". The USD wording is removed. VERIFIED.
- **Credits:** text says both "1,000 free credits" and "1,000 + 250 credits" — CONFLICTING. This is moot for planning: the user reports a confirmed dashboard balance of **2,300**.
- **Social bonus:** "bonus credits for social media posts" vs FAQ "No additional credits will be provided" — CONFLICTING.
- **Weekly metric:** images say "Most tokens used, together with your LinkedIn post"; Prizes text says "top Adaption credit usage" — CONFLICTING. Weekly prizes are hardware only.
- **Strategic reading:**
  - A weekly win requires *spending* credits; it is not a rebate.
  - Prize value is a peripheral (roughly ₹10–40k equivalent).
  - The main budget should **not** be spent chasing it unless the spend is also useful work (e.g., Phase 2 experiments that would happen anyway, in the window that matches them).
- **Registration count:** 474 registrations and 2,613 impressions (sidebar, 2026-11-23), up from 7 / 165 on 20 Nov.

## 4. Eligibility

| Source | Text | Class |
|---|---|---|
| Event page | "Open globally… aimed at working professionals" | VERIFIED. Audience framing, not an explicit exclusion. |
| Event FAQ | "subject to the eligibility criteria mentioned on the event page" | VERIFIED |
| JSON-LD `audience` | "Developers, Students, Professionals, Innovators" | VERIFIED. Probably a platform template, low weight. |
| HackCulture T&C (hackculture.io/legal/terms-and-conditions) | User must be "at least 18 years old, or between 13 and 18 years old and have consent from a parent, guardian, or educational institution". Users retain IP and grant HackCulture a licence. HackCulture is not responsible for prize disputes. | VERIFIED |
| Adaption ToS (adaptionlabs.ai/terms-of-service) | Page renders empty | UNKNOWN |

**Verdict:** No explicit student exclusion was found anywhere. "Aimed at working professionals" leaves the question **UNKNOWN**, not "prohibited". If the participant is a student, confirm in writing with the organizers before Phase 2 spend (question Q1 below).

## 5. Deliverables (re-verified, unchanged)
- Required:
  - idea / description
  - **Kaggle link** and **Hugging Face link**
  - open weights
  - model card
  - documentation
  - reproducibility details
- GitHub is optional.
- Submission is immutable.
- Individual participation.

All VERIFIED as in Phase 1.

## 6. Organizer questions (drafted, NOT sent)
Send only with the user's approval, via the WhatsApp group or the AMA on 3 Dec.

1. Are students (18+) eligible, given the page says "aimed at working professionals"?
2. What are the "evaluation metrics" used to pick the top 3? The C1–C5 rubric, platform win rates, or a hidden test set? Are there weights?
3. Will the top 10 present live or be contacted, or is selection purely document- and score-based?
4. Is a LoRA adapter (plus a base-model reference) acceptable as "open weights", or is a merged full model required?
5. Must the dataset itself be published, and on which platform (HF, Kaggle, both)?
6. Is the base model restricted to the AutoScientist catalog, and do licences (e.g. the Llama community licence) matter for judging?
7. Do models trained before 10 Dec count if they are submitted in the window?
8. Weekly challenges: is the metric tokens or credits, and are hours in IST?
9. Is the extra 250 credits / social-media bonus real?
10. Is fine-tuning available on all participant plans? The API spec has a 403 "not available on your current plan". (The plans page lists AutoScientist training under Free; see file 14.)
11. Licensing: the plans page lists "Commercial licence for model checkpoints and data" only under Enterprise. May Free-plan checkpoints and datasets be released openly (HF/Kaggle) under a licence we choose, as the rules require?
