# 10 — Week 1 Build Milestone (24 – 28 Nov 2026)

Everything in Week 1 is **local and free** except the optional P1 (≈0.3 credits, needs approval).

| Day | Deliverable | Done when | Credits |
|---|---|---|---|
| Mon 24 | **Scope freeze + rule inventory** | 02 accepted by you. `rules/rate_table.csv` has 30–60 rows, each with notification + S.No.; the gazette PDF for 9/2025, 19/2025, 01/2026 and 02/2026 opened and the rows marked PRIMARY-VERBATIM (or the row is dropped) | 0 |
| Mon 24 | Interview outreach | Messages sent to 5–8 people from your own network (you send; I draft) | 0 |
| Tue 25 | **Engine/verifier v0.1** | All checks in 05 §3; ~150 unit tests passing; T14-1…7 pass; traceability table generated | 0 |
| Tue 25 | Golden set | 60 hand-written cases with quoted rule refs; engine 60/60 | 0 |
| Wed 26 | **Generator v0.1** | Templates (≥8 train, ≥3 reserved), noise ops, defect injection; `meta/` kept separate; agreement checker shows 100% arithmetic agreement on 1,000 items | 0 |
| Wed 26 | **Local dev set** | 600 dev + prompt-dev 100 + hidden 600 (local only, gitignored) | 0 |
| Thu 27 | **Baseline eval, Stage 0** | A0, A1, A2, A3 on `qwen3.5:2b` and `gemma4:e2b`; headroom report per 06; band decision on the 2B proxy | 0 |
| Thu 27 | Decision point | If the 2B result is NO-GO → switch to the fallback (11). Else show the exact `qwen3.5:4b` size → your approval → Stage 1. | 0 |
| Fri 28 | Stage 1 (if approved) + write-up | `qwen3.5:4b` headroom; `results/headroom.json`; README draft; LinkedIn post updated with **real** numbers | 0 (+P1 ≈0.3 if approved) |
| Fri 28 | **Adaption step, only after approval** | If the band is GO/CONDITIONAL: present P2 + P4 pre-flight (09 §3) and wait | 0 until approved |

## About the weekly giveaway (23–28 Nov)
- The challenge image says "most tokens used, together with your LinkedIn post". **Tokens are not credits.**
- Adaption's billing is in credits. The token count may be measured on Responses/Chat calls, training, or neither. **UNKNOWN.**
- With 474+ registrants and only genuine usage planned (≈0.3 credits this week), winning week 1 is **unlikely**. This is stated plainly.
- We do not inflate usage. If the organizers clarify the metric, revisit for week 2 (29 Nov – 5 Dec), when AutoScientist training (if approved) would be genuine heavy usage.

## Week 1 risks

| Risk | Mitigation |
|---|---|
| Gazette PDFs hard to fetch (CBIC API is not public) | Use egazette.gov.in, or copies of the official PDF (bilingual Gazette pages); record the URL and the G.S.R. number |
| Generator style leaks into the model (shortcut learning) | Reserved templates + human-typed set |
| 2B models are too weak to say anything about 4B | Report it as a lower bound only; Stage 1 decides |
| Disk (17 GB free) | No pull without a size check; no automatic deletes |
