# 05 — Visualize Forensic Audit

**Status: NOT hands-on tested.**

> **Update 2026-11-23:** the entry page was opened read-only (file 14 A9). It is chat-driven, requires a dataset that has finished processing ("No ready datasets yet. Build one first"), and offers "Import Dataset". It is labelled Beta.
- adaptionlabs.ai/app redirects to /app/auth, and no authenticated session exists in the browser pane.
- No credentials were entered (constraint).
- Everything below comes from the launch blog: "Visualize" by Simra Shahid & Sudip Roy, 2026-10-15, retrieved 2026-11-23.
- Plus absence-checks in docs and the API spec.

## 1. Feature inventory

| Feature | Blog description (paraphrase) | Class |
|---|---|---|
| Natural-language question → chart | Ask in plain language about a dataset; returns an interactive chart | CORROBORATED-vendor; UNTESTED |
| Suggested questions | System proposes questions about the data | CORROBORATED-vendor; UNTESTED |
| Supported data | Text and tabular datasets | CORROBORATED-vendor; UNTESTED |
| Drill-down to rows | Click any chart region to see the exact rows behind it | CORROBORATED-vendor; UNTESTED |
| Highlight | Focus on a selection; suggests follow-up questions about it | CORROBORATED-vendor; UNTESTED |
| Chart editing by description | Describe edits; compare original vs edited | CORROBORATED-vendor; UNTESTED |
| Save & share | Save charts to share with the team | CORROBORATED-vendor; UNTESTED |
| Hand-off to Adaptive Data | User "takes those findings to Adaptive Data". This is a manual workflow, not an automated link. | CORROBORATED-vendor |
| API / SDK / MCP access | 0 mentions in docs, spec or plugin | VERIFIED absent |
| Export format (PNG/CSV/link) | Not stated | UNKNOWN |
| Row-count / size limits | Not stated | UNKNOWN |
| Cost (credits) | Not stated | UNKNOWN |
| Works on model outputs / eval results? | Not stated. Only "datasets". | UNKNOWN |

**Distinct surface:** Carson's client shows a hosted "Interface" app generator (sessions → apps → publish to `<slug>.adaptionlabs.app`).
- It is undocumented and is **not** Visualize.
- Do not conflate the two.

## 2. Why it matters
- Phase 1 found that judging criterion C4 names Visualize (VERIFIED wording in Phase 1; unchanged).
- Since there is no API, using it means manual app work and screenshots or shared links in the documentation.

## 3. What must be tested hands-on (Phase 2, needs the user's login)
Read-only checks only; whether Visualize itself costs credits is UNKNOWN until checked.

1. Does opening Visualize on an existing dataset consume credits?
2. Can it ingest our evaluation results (a CSV of per-item base vs tuned scores)? This would be the strongest C4 use: visual error analysis.
3. Can drill-down reveal duplicates, label noise and coverage gaps?
4. Is there a public share link usable in a model card?
5. What export options exist?

## 4. Recommendation (non-binding)
- Plan to use Visualize for **data diagnosis before training** and **error analysis after training**.
- Document both with screenshots.
- Treat every capability above as unverified until tested.
- **Optional now:** the user can sign in to adaptionlabs.ai in the browser pane, and I can inspect the Visualize UI read-only without clicking anything that runs jobs.
