# 14 — Adaption App Read-Only Inspection (E0, partial)

- **Date:** 2026-11-23.
- **Session:** the user signed in to adaptionlabs.ai in the browser pane.
- **Method:** read-only. I navigated between pages and read text and screenshots.
- **Did not:** type in any input, click any launch/submit/import button, create an API key, or change settings.
- **Side effect to disclose:** opening `/app/invent` caused the app to create an **Invent draft session** on its own (redirect to `/app/invent/47919245-4072-4c00-968c-fca6397df72c/prompt`). Nothing was submitted, no credits were spent, and the balance still reads 2,300. Inspection stopped there so no further drafts were created.

## Findings

| # | Finding | Evidence (page, excerpt) | Class | Impact |
|---|---|---|---|---|
| A1 | **Balance 2,300 credits; 1 credit = $1; credits never expire** | /app/plans: "Current balance … 2,300 Credits … Credits never expire" | **VERIFIED** (was user-reported) | Budget basis confirmed |
| A2 | Account is on the **Free** plan ("Current plan") | /app/plans | VERIFIED | — |
| A3 | Free plan **includes AutoScientist training**: "AutoScientist Training instruction and preference tuning, custom rubric evaluations" | /app/plans, Free column | VERIFIED (marketing page) | The 403 "not on your plan" risk looks **low** (not proven until a run is launched) |
| A4 | Free plan includes "public export" and "Deploy self-improving inference" | /app/plans | VERIFIED | Public export suits an open-weights release |
| A5 | **"Commercial licence for model checkpoints and data" is listed only under Enterprise** | /app/plans, Enterprise column | VERIFIED (listing); legal meaning UNKNOWN | **New risk:** licence terms for Free-plan checkpoints and data are unclear, and the Adaption ToS page is blank. Ask the organizers whether competition outputs may be released openly (likely intended, since the rules require open weights, but unconfirmed). |
| A6 | "Data not used for training" is a **Builder** feature, implying Free-plan data **may** be used by Adaption | /app/plans | INFERRED | Do not upload private or sensitive data. Do not upload our external test set to the platform (it could also affect contamination claims). |
| A7 | Builder: "Up to 50K data points per job"; Enterprise 500K. Free per-job cap **not stated**. Builder has "Higher budget limits AutoScientist Training" and "Priority queue". | /app/plans | VERIFIED / UNKNOWN (Free cap) | Free-plan job size and budget limits may bind. Determine in Phase 2. |
| A8 | The app's three pillars: **Adaptive Data** (Invent, Improve Data Quality, Expand), **Adaptive Intelligence** (Train with AutoScientist, Deploy a Self-Improving Model), **Adaptive Interfaces** (Visualize Data). All except Improve Data Quality are marked **Beta**. | /app?tab=build | VERIFIED | Confirms the "three pillars" the rubric refers to |
| A9 | **Visualize requires a platform dataset that has finished processing**: "No ready datasets yet. Build one first to start visualizing." It offers "Import Dataset". It is chat-driven ("Transform your data into interactive charts via chat"). | /app/chat/visualize | VERIFIED | To visualize our eval results, they must be imported as a dataset. Not tested. Cost UNKNOWN. |
| A10 | The AutoScientist page is gated: "You haven't adapted any data yet. Start by adapting your data." | /app/autoscientist | VERIFIED | **The training cost display cannot be reached without first creating and adapting a dataset** (a mutation, possibly paid). Zero-spend price discovery through the UI is not possible. |
| A11 | Dashboard is empty ("Your Table is Empty"). Profile shows a "1st dataset — Travel — November 19, 2026" badge. | /app/dashboard, /app/settings | VERIFIED | A dataset may have been created and removed before. No active datasets. |
| A12 | A setting exists: "Display my AutoScientist submissions on the public leaderboard" | /app/settings | VERIFIED | Choose deliberately in Phase 2 (visibility to rivals vs credibility) |
| A13 | Mobile layout says "Use web desktop version to add your first dataset" | /app/dashboard (narrow viewport) | VERIFIED | Use the desktop browser for Phase 2 |

## Effect on Phase 1.5 conclusions
- **Q13 blocking item 1 is now mostly resolved:** the plan permits training (A3) and the balance is verified (A1).
- **What remains:**
  - **The AutoScientist unit price can only be learned by a paid step** (probe run, E3). Alternatively, ask the organizers or at the AMA.
  - **Visualize hands-on needs at least one imported dataset.** Import is probably free (UNKNOWN), but it changes the account, so it needs your approval.
  - **The licence question (A5) is a new organizer question.**
- **Coverage:** item 38 (app inspection) moves from ❌ to ◐. Recalculated in file 12.

## Addendum — 2026-11-23 (later, during Phase 2)
- **Balance is now 2,550 credits** (/app/settings?tab=payment_details). It was 2,300 earlier the same day, so +250 credits were added. The source is not shown; it is plausibly the "+250" mentioned on the event page (INFERRED).
- Credit usage for the current billing period (Nov 1–30): **$0.00**. "See breakdown" is disabled.
- **"There is no payment method for this account"**, so no card charge is possible without first adding one. Never add one.
- **Correction to Phase 1.5:** the Adaption ToS and Privacy Policy are **not empty**. They load inside Termly iframes:
  - ToS: policyUUID b4763fc3-69dc-4cb6-8279-688187c1ed31
  - Privacy: ad597f60-01de-465b-85d4-3c5312a0182d
  - Both are dated 24 Feb 2026.
- Key ToS terms (§8–9):
  - the user retains ownership of Contributions
  - the user grants Adaption a perpetual, irrevocable, sublicensable, worldwide licence to Contributions
  - purchases are non-refundable
- The ToS is silent on licensing of model checkpoints and outputs.
