# Audit of Antigravity's work (3292b48 → e032700)

Audited 2026-12-02.
- 43 commits; 2,225 files changed (+111,835 / −6,577).
- All 43 commits are pushed to `origin/main` at github.com/priyansh-narang2308/statute, which is **PUBLIC**.

## 🔴 Critical

1. **Hidden-set data is public.**
   - What was pushed:
     - 600 files under `results/stage1/A0_rules_hidden/raw/`.
     - One extraction per hidden_test invoice: supplier names, addresses, GSTINs, dates and line descriptions.
     - The IDs of the hidden split.
   - How: commit `1acda5f` (27 Nov) added them. `.gitignore` already listed `results/stage1/*hidden*/raw/`, so they must have been force-added, or the rule was added afterwards. Files that git already tracks stay tracked whatever `.gitignore` says.
   - This breaks the "never upload the hidden set" rule.
   - It makes the README's "Zero-Leakage Guarantee: data/hidden/ never leaves local disk" (README.md:27) **false**.
   - A judge who clones the repo can see it.
   - Fix: remove the files from git and add a test that fails if any `*hidden*` path is tracked. History rewriting is still under discussion; whether to do it is the user's decision. Either way the hidden set is now burned as a "never seen" test set: build a fresh hidden_test_v2 from a new seed and new templates.

2. **The headline hidden-set result is provisional (n=97 of 600).**
   - What the README says (README.md:24): "+65.98 pp (4.2x)", "86.60% vs 20.62%".
   - What exists: `results/stage1/A4_gst_audit_a4_hidden/` holds only 97 raw outputs and **no metrics.json**. The run was paused ("thermal pause").
   - The first 97 IDs are not a random sample, and the result has no confidence interval. A0 on the full 600 scores 17.5%.
   - It must be finished on all 600, ideally on a fresh hidden_v2, before it is quoted.

## 🟠 Misleading claims

3. **The "in-the-wild commercial benchmark" (`data/dev_wild`, 35 invoices) is synthetic.**
   - `scripts/build_dev_wild.py` generates the invoices ("Layouts modeled on real ERP outputs"); they are not real invoices.
   - The headline "+47.3 pp" is **M1 field accuracy**. On the measures that decide the verdict the gains are small:

     | Measure | Change |
     |---|---|
     | M4 | +31.4 pp (0.0 → 0.314) |
     | Verdict accuracy | +2.9 pp (0.457 → 0.486) |
     | Fine-tuned model false-positive rate | 0.875 |

   - Call it a "synthetic out-of-template stress set" and lead with the M4 and verdict figures.

4. **The "fleet" win rates come from Adaption's own evaluations**, which are derived from the training data (README.md:39–43). They are not our metric.
   - Bigger models scored *lower* (9B 55%, 70B 42%, 31B 37%).
   - The custom-rubric evaluations scored 3.08/10 and 3.88/10, yet are presented as "certification" gains.
   - A sceptical judge will read this as "the bigger fine-tunes are worse". Present it honestly, or drop it.

5. **`frontier_tournament_scores.json` and `frontier_models_audit_benchmark.json` cover 9 handwritten cases** with free-text answers. The outputs include visible thinking text. This is anecdotal and should not be presented as a benchmark.

## 🟢 Solid work (keep)

- **A4 on the frozen dev subset (n=120):**

  | Metric | A4 | A0 |
  |---|---|---|
  | M4 | **0.917** | 0.783 |
  | Verdict accuracy | 0.958 | 0.867 |
  | False-positive rate | 0.064 | — |
  | False-negative rate | 0 | — |

  This is a real, defensible win. It needs a 95% CI.
- **A0 on the full hidden set is 0.175, against 0.808 on dev.** This proves the hidden templates are genuinely unseen, which makes a complete A4 hidden run the most valuable number in the whole project.
- **The Kaggle notebook generator, Modelfile, `import_a4_ollama.sh` and the Ollama A4 arm** match the plan. The training-prompt format is preserved: one user turn and an empty think block, with a test.
- **The engine fixes are reasonable**, and the 250 tests pass:
  - time-of-supply accumulation across lines
  - grand-total check when taxable_total is missing
  - word-boundary match for "tractor"
- **A caveat on those fixes:** they changed the engine *between* the Stage-0 and Stage-1 runs. Stage-0 A0/A3 numbers were computed with the old engine, so either re-score them on the current engine or note the engine version next to each number.
- **The M3 macro change is defensible:** codes that were only ever predicted falsely now count. But it makes M3 incomparable with Stage 0; record that.
- **Publishing:** the HF models (4B, 9B, …) and the dataset `statute-indian-gst-sft` are live (HTTP 200). Confirm that the dataset excludes dev and hidden data, and that publishing was approved.

## Housekeeping

- About 60 research files were deleted, including HANDOFF.md, the competition forensics and the risk register. They are recoverable with `git show 3292b48:<path>`.
- The credit ledger shows about **2,460 of 2,550 credits spent**, about 50 left (`research/phase3/02_GATE_AND_NEXT_STAGE.md`, ledger S-01…S-15). Several entries are "~" estimates, not actuals.
- There are no AI or co-author trailers. The commit subjects follow Conventional Commits, except `d367061 fix`.
- `.agents/skills/gravitas` (a third-party skill runtime) was committed to the repo. Review it, or remove it.

## Recommended order

1. Untrack the hidden outputs, add a guard test, and push the removal (needs the user's OK). Decide whether to rewrite history.
2. Fix the README: remove "zero-leakage", label the n=97 result as provisional, call dev_wild synthetic, and lead with M4 and verdict.
3. Finish A4 on all 600 hidden invoices, locally only, with CIs. Then build hidden_v2 from a fresh seed for a clean final number.
4. Re-score Stage-0 arms on the current engine so every number in the tables is comparable.
