# 13 — Source Ledger & Change Log (Phase 1.5)

All sources below were retrieved 2026-11-23, unless marked (P1), meaning they were retrieved in Phase 1 on 2026-11-20 and re-used.

## A. Source ledger

| ID | Source | URL / location | Published / updated | Section(s) used | Type | Access |
|---|---|---|---|---|---|---|
| S1 | Event page (rendered + JSON-LD + meta) | https://hackculture.io/hackathons/adaptive-intelligence-challenge | pub 2026-11-15T14:07Z; mod 2026-11-20T18:52Z | Schedule, Prizes, FAQ, Rules, sidebar, JSON-LD Event | Primary | Read in a real browser |
| S2 | Event images (6, incl. 3 weekly) | hackculture image CDN, upload_1795158550930_owucas / …f1fu5z / …xb5fmr | ≈2026-11-20 | Weekly windows, metric wording | Primary | Downloaded to scratchpad, read |
| S3 | HackCulture Terms & Conditions | https://hackculture.io/legal/terms-and-conditions | n/d | Eligibility, IP, prizes | Primary | Read |
| S4 | Adaption Terms of Service | https://adaptionlabs.ai/terms-of-service | n/d | — | Primary | **Empty page** (no content request) |
| S5 | Adaption app | https://adaptionlabs.ai/app (/plans, /settings, ?tab=build, /chat/visualize, /autoscientist, /invent) | — | Plans, balance, pillars, gating | Primary | Logged in by user; read-only (file 14). Invent page auto-created a draft. |
| S6 | OpenAPI spec | github.com/adaptionlabs/adaption-api-docs/spec/openapi.json (v0.1.28) | repo updated 2026-11-22 | All paths, DTOs, responses | Primary | Cloned, parsed |
| S7 | Docs full text | docs.adaptionlabs.ai/llms-full.txt | re-fetched 2026-11-23 | Pricing table, Expand, preprocessing quote, Responses tools | Primary | Read |
| S8 | Invent paper | https://arxiv.org/abs/2610.01674 (v2) | 2026-10-18 | Full text, §2–§3, A.1–A.6, Figs 1, 6, 10 | Primary (preprint) | Read in full (PDF → text) |
| S9 | Runbooks | github.com/adaptionlabs/adaption-runbooks | n/d | invent, autoscientist, alignment, evaluate notebooks (code cells) | Primary | Cloned, read |
| S10 | Claude plugin | github.com/adaptionlabs/adaption-claude-plugin v0.2.0 | 2026-10-20 | .mcp.json, plugin.json, 3 skills | Primary | Cloned, read; **not installed** |
| S11 | PyPI `adaption` | pypi.org/project/adaption | 0.19.0 | Version | Primary | Read |
| S12 | AutoScientist leaderboard | https://adaptionlabs.ai/auto-scientist-leaderboard | live | Header stats, top-50 table | Primary | DOM scrape → data/leaderboard_top50_2026-11-23.psv |
| S13 | Carson Rodrigues client README | github.com/rodriguescarson/adaption-autoscientist-api | 2026-08-18 (MIT) | Platform behaviours 1–8, study, retraction | **Third-party, unofficial** | Cloned, read |
| S14 | PolyChart model cards | huggingface.co/rodriguescarson/polychart-lora-v5, polychart-shown-is-not-supported-lora | 2026-08 | Method, eval, retraction | Third-party | Read |
| S15 | Competitor cards | HF: lonewolf07/adaption_embedded_systems_qa; jadhavmanasi70/adaption_chart_misleading_patterns; vinod-anbalagan/adaption_translation_* | 2026 | Config, eval claims | Third-party | Read |
| S16 | Blog: Agentic checklists (Ko & Hooker) | adaptionlabs.ai/blog | 2026-10-08 | Method, Exp 1–2 | Vendor | Read |
| S17 | Blog: Harness (Naik & Roy) | adaptionlabs.ai/blog | 2026-09-09 | Results | Vendor | Read |
| S18 | Blog: MLCR | adaptionlabs.ai/blog | 2026-10-29 | "except the model weights" | Vendor | Read |
| S19 | Blog: AutoScientist launch | adaptionlabs.ai/blog/autoscientist | 2026-05-13 | 48→64% | Vendor | Read (P1 + re-read) |
| S20 | Blog: Tiny AutoScientist | adaptionlabs.ai/blog | 2026-06-10 | <10B | Vendor | Read |
| S21 | Blog: Why fine-tuning fails | adaptionlabs.ai/blog | 2026-09-21 | Failure list | Vendor | Read |
| S22 | Blog: Visualize (Shahid & Roy) | adaptionlabs.ai/blog | 2026-10-15 | Feature list | Vendor | Read (P1 + re-read) |
| S23 | arXiv:2605.20520 Open-World Evaluations | arxiv.org | 2026-05 | Abstract | Primary | Abstract only |
| S24 | arXiv:2509.20837 Verification Limits | arxiv.org | 2025-09 | Abstract | Primary | Abstract only |
| S25 | arXiv:2510.19806 The Art of Asking | arxiv.org | 2025-10 | Abstract | Primary | Abstract only |
| S26 | arXiv:2603.11510 Tiny Aya | arxiv.org | 2026-03 | Listing | Primary | Listing only |
| S27 | User dashboard statement | chat, 2026-11-23 | — | 2,300 credits | User-provided | Not independently viewed |
| S28 | Zenodo preprints 10.5281/zenodo.21939799, 21939874 | doi.org | 2026 | — | Third-party | **Not opened** (cited via S13) |

## B. Change log (Phase 1 → Phase 1.5)

| Date | Item | Old | New | Source | Finding # |
|---|---|---|---|---|---|
| 2026-11-23 | Final judging format | Finalist live presentations 19 Dec | Top 10 announced with scores; top 3 chosen "based on its evaluation metrics"; no presentation stated | S1 | 1 |
| 2026-11-23 | Prize currency | CONFLICTING $ / ₹ | INR ₹1.5L / 1L / 0.5L | S1 | 2 |
| 2026-11-23 | Deadline evidence | 21 Dec timestamp cited | 2026-12-17T18:29Z, derived from +05:30 | S1 | 3 |
| 2026-11-23 | Registrations | 7 | 474 | S1 | 4 |
| 2026-11-23 | Budget | 1,000–1,250 | 2,300 | S27 | 5 |
| 2026-11-23 | Invent paper | Unread, alphaXiv mirror | Read: arXiv:2610.01674 | S8 | 6–10 |
| 2026-11-23 | OpenAPI | 404 | Available on GitHub | S6 | 11 |
| 2026-11-23 | HP ranges | Conflict | Spec-resolved | S6 | 12–13 |
| 2026-11-23 | Forge path | /preprocessing | /launch-preprocessing | S6 | 14 |
| 2026-11-23 | New constraints | — | 403 plan gate; augmentation caps; 5-concurrent; 1,000-row minimum | S6, S13 | 15–17 |
| 2026-11-23 | Leaderboard | /leaderboard, ~479 runs | /auto-scientist-leaderboard, 12,789 runs, 516 ranked | S12 | 18 |
| 2026-11-23 | Metric semantics | UNKNOWN | Displayed = on-dataset; held-out domain_eval separate | S13, S16 | 19–20 |
| 2026-11-23 | MLCR | Training evidence | Not weights | S18 | 21 |
| 2026-11-23 | Responses tools | Upcoming | Live | S7 | 25 |
| 2026-11-23 | Augment as separate quoted op | Not noted | `POST /datasets/{id}/augment` with estimate and recommended-fill quote | S6, S7 | new |
| 2026-11-23 | Inference prices | One model | Full 9-model table | S7 | new |
| 2026-11-23 | Leaderboard links | "7 links" (draft note) | 4 rows of 50 have HF/Kaggle links | S12 | 06 §2 |
| 2026-11-23 | Sensitivity ordering (11) | Hand-written draft orderings | Replaced with script-computed totals | — | 11 §3 |

## C. Self-corrections made during Phase 1.5 writing
1. The leaderboard link count was 4 rows, not 7.
2. The sensitivity rankings in file 11 were recomputed by script after the hand-written version proved inaccurate.
3. File 11 was first drafted on self-chosen dimensions. It was rewritten on the 10 dimensions Mission 12 requires, with invalidating assumptions added per opportunity.

| 2026-11-23 | Balance | User-reported 2,300 | VERIFIED 2,300 on /app/plans; Free plan | S5 | 14 A1–A2 |
| 2026-11-23 | 403 plan gate | Open risk | Free plan lists AutoScientist training (low risk) | S5 | 14 A3 |
| 2026-11-23 | Licence | — | Commercial licence listed only under Enterprise (new risk) | S5 | 14 A5 |
| 2026-11-23 | Adaption ToS | Empty page | Exists in a Termly iframe; read (§8–9 contribution licence) | Termly b4763fc3… | 23 (re-corrected) |
| 2026-11-23 | Balance | 2,300 | 2,550 (+250), no payment method, $0 spend | S5 | 14 addendum |
