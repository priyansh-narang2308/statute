# 02 — Adaption Token & Credit Audit

Read-only inspection, 2026-11-23 (app, docs, OpenAPI spec, ToS).

## 1. What the account shows

| Item | Observed | Source | Class |
|---|---|---|---|
| Balance | **2,550 credits**. It read 2,300 on /app/plans earlier the same day; the user's screenshot also shows 2,300. | /app/settings?tab=payment_details | VERIFIED |
| Unit | "1 credit = $1" | same | VERIFIED |
| Expiry | "Credits never expire". FAQ: "Each month, new credits are added on top of what is already there." | app; docs FAQ | VERIFIED |
| Plan | Free ("1000 credits on us") | /app/plans | VERIFIED |
| Spend, Nov 1–30 | **$0.00**; breakdown disabled | payment_details | VERIFIED |
| Payment method | **"There is no payment method for this account"** | payment_details | VERIFIED |
| Transaction / grant history | **Not exposed** anywhere in the app | — | UNKNOWN |

## 2. Funding source of the balance

| Question | Answer | Class |
|---|---|---|
| Promotional, grant or purchased? | **Not purchased.** Purchases require a payment method, and none exists. Likely composition: 1,000 Free-plan + 1,000 challenge signup + 250 bonus (+50 unexplained), or a monthly top-up. The exact breakdown is not shown. | Not purchased: INFERRED (high). Breakdown: UNKNOWN |
| Can using credits trigger a payment? | **No, while no payment method exists.** ToS §5–6 recurring charges apply only to subscriptions and purchases. A 402 "insufficient credits" stops jobs and reserves nothing (docs). | INFERRED (high) |
| How is usage calculated? | Per operation: <br>• **tokens** for Responses API (per-model price per 1M tokens) <br>• **rows** for Adapt/Expand/Invent (Expand 1 credit / 100 rows; image rows 10 / 100; Invent billed on post-expansion rows, "provisional") <br>• **pages** for Forge <br>• training credits for AutoScientist (not published) | VERIFIED (mechanisms); prices partly UNKNOWN |

## 3. Credits vs model tokens vs competition-tracked "tokens"

| Concept | Definition | Evidence |
|---|---|---|
| **Credits** | Account currency, $1 each | App |
| **Model tokens** | LLM input/output tokens. Billed in credits only for Responses API inference (e.g. deepseek-v4-flash 0.045 / 0.14 credits per 1M). Data operations are billed per row, not per token. | Docs pricing table |
| **Competition "tokens"** | Weekly image: "The number of tokens you use in the challenge window is tracked… Most tokens used, together with your LinkedIn post, decides the winner". Prizes text: "top Adaption credit usage". | S1 (two conflicting wordings) |

**Implication:**
- If "tokens" means **LLM tokens**, inference is extremely token-dense per credit. About 10M tokens costs under 2 credits on cheap models.
- If it means **credits**, data and training operations dominate.
- **These two readings imply opposite strategies.** We cannot settle this from public material. UNKNOWN.

## 4. Week-1 metric questions

| Question | Answer |
|---|---|
| Are tracked tokens identical to credits? | UNKNOWN (conflicting wording) |
| Does Invent count? | UNKNOWN. It consumes credits; whether it is "tokens" is unknown. |
| Does Adapt count? | UNKNOWN |
| Does Expand count? | UNKNOWN |
| Does AutoScientist count? | UNKNOWN |
| Do inference calls count? | UNKNOWN. These are the only operations natively measured in tokens. |
| Does Visualize count? | UNKNOWN. Visualize pricing is not published. |
| Are operations weighted differently? | UNKNOWN |
| Is usage measured per account? | INFERRED yes (individual participation; tracked "you use") |
| Does only completed activity count? | UNKNOWN. Note: Forge escrows credits at launch. |
| Which timezone defines the window? | UNKNOWN. All other event times are IST (VERIFIED), so assume IST until told otherwise. |
| Must the LinkedIn post be inside the window? | UNKNOWN. The image implies the post is part of "the week". Post inside 23–28 Nov IST to be safe. |
| When on 28 Nov is the winner picked? | UNKNOWN. Treat 27 Nov 23:59 IST as the practical cut-off. |

### Organizer message (draft — NOT sent; needs your approval; for the WhatsApp group or support)
> Hi team, a quick clarification on the weekly challenge. Is the "tokens used" metric the same as Adaption credits consumed, or LLM tokens? Which operations count (Invent, Adapt/Expand, AutoScientist, Responses API inference, Visualize)? Is the window 23–28 Nov in IST, inclusive? Does only completed activity count? Must the LinkedIn post be published inside the same window? Thanks!

## 5. Credit-spend proposal template (required before every paid operation)

| Field | Content |
|---|---|
| Exact operation | e.g. `datasets.invent(dataset_prompt=…, rows=N)` |
| Objective | |
| Quote | from `estimate=true`, or "no quote available" |
| Expected output | |
| Why necessary | |
| Balance after | |
| Counts toward weekly? | UNKNOWN until the organizers answer |
| Free alternative? | |

## 6. Your question: "Do we need to use the most tokens this week?"

**To win Week 1, yes:** most tracked usage among registered participants, plus a LinkedIn post.

**Recommendation: do not chase it with spend for its own sake.**
- **Value at stake:** the Week-1 prize is a Logitech MX keypad. Credits spent idly cannot later fund the final training runs that compete for ₹1,50,000.
- **Competition:** 474+ registrants, some of whom may burn hundreds of credits. We cannot know the winning threshold.
- **Our plan:** do the **meaningful, high-usage work our project needs anyway** this week:
  - a baseline evaluation of hosted models on our *development* set (token-heavy, a few credits)
  - one quoted Invent/Adapt data experiment
- Cap Week-1 spend at **≤ 150 credits (≈6% of the balance)** unless you approve more.
- If the organizers confirm "tokens = LLM tokens", the baseline run alone will be among the most token-intensive legitimate activities, at almost no credit cost.
