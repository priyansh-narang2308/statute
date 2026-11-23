# 00 — Phase 2 Executive Summary

Date: 2026-11-23. **No credits spent. No money spent. Nothing published or sent. No implementation started.**

## Decision (conditional)
**Primary project: "GST-Audit".** This is an open ~4B model, trained on Adaption, that audits Indian GST invoices for compliance errors. It is date-aware for the 22 Sep 2025 rate change. Ground truth comes from an independent programmatic verifier.

- **Fallback:** a numeric claim-vs-table checker.
- **Alternative:** a scheme-eligibility reasoner.
- **Selection condition:** a zero-credit headroom test (E1) must show small base models cannot already do the task with a good prompt.

## Answers to the final decision standard
In brief; full answers are in [12](12_PRIMARY_PROJECT_RECOMMENDATION.md).

- **What:** invoice text in, a rule-cited JSON audit out (expected tax, supply type, findings, verdict).
- **Who:** MSME accountants, CA firms, AP teams.
- **Why it matters:** defective invoices lead to ITC denial and penalties; the rates changed in Sept 2025.
- **Why a specialised model:**
  - stale base knowledge
  - multi-step rule arithmetic
  - messy input
  - strict output
  - confidentiality (on-device)
- **What the dataset teaches:** extraction → date-aware rules → calibrated findings, including "compliant".
- **Where the data comes from:** our own generator, official rule texts, and Invent for verified vocabulary.
- **How correctness is proven:** an independent verifier, plus a hidden local test with reserved templates, HSN codes and state pairs, plus hand-built invoices.
- **Why it should beat the baseline:** a hypothesis only, tested against **untuned, prompt-only, hybrid (LLM + rules) and large hosted** baselines.
- **Adaption usage:**
  - Invent (with a measured spec-adherence rate)
  - raw upload
  - AutoScientist SFT (+DPO on failure-weighted pairs)
  - custom rubric evaluation
  - Visualize (dataset and dev-set error analysis)
- **Free stack:** Python, Ollama/MLX, HF/Kaggle/GitHub free tiers.
- **Credits:** Week 1 ≤150; total plan ≤1,400; **≥1,150 kept in reserve** (balance 2,550).
- **Week 1 build:** spec, generator, verifier, dev set, first real baselines, optional Invent probe.
- **What judges should remember:** the base model applied the wrong tax type and the old rate; GST-Audit caught both, with citations, offline.
- **Release:** HF and Kaggle (Apache-2.0 base, CC-BY-4.0 synthetic data), pending the organizers' answer on licensing.

## Account facts verified today
- **2,550 credits** (+250 since this morning).
- $0 spent.
- **No payment method on file,** so no cash charge is possible.
- The Free plan includes AutoScientist.
- The ToS exists, and Phase 1.5 is corrected. Uploads grant Adaption a perpetual licence, so the hidden test set stays local.

## Weekly giveaway, honestly
- Winning needs the **most tracked usage** plus a LinkedIn post.
- "Tokens" vs "credits" is **undefined**. An organizer question is drafted.
- We plan **genuine** usage only (cap 150 credits): hosted baselines (token-heavy, about 3 credits) and an Invent probe.
- We should not burn credits to compete with 474+ registrants for a keypad.

## Reports in this folder
- [01 Constraints](01_WINNING_CONSTRAINTS.md)
- [02 Token & credit audit](02_ADAPTION_TOKEN_AND_CREDIT_AUDIT.md)
- [03 Zero-cash stack](03_ZERO_CASH_TECH_STACK.md)
- [04 Problem discovery](04_PROBLEM_DISCOVERY.md)
- [05 Concepts](05_TWELVE_PROJECT_CONCEPTS.md)
- [06 Validation](06_COMPETITIVE_AND_DATASET_VALIDATION.md)
- [07 Models](07_MODEL_AND_TRAINING_FEASIBILITY.md)
- [08 Dataset architecture](08_CUSTOM_DATASET_ARCHITECTURE.md)
- [09 Experiments](09_EXPERIMENT_AND_EVALUATION_PLAN.md)
- [10 Scoring](10_CONCEPT_SCORING.md)
- [11 Red team](11_RED_TEAM_ANALYSIS.md)
- [12 Recommendation](12_PRIMARY_PROJECT_RECOMMENDATION.md)
- [13 Week 1](13_WEEK1_BUILD_PLAN.md)
- [14 LinkedIn](14_LINKEDIN_POST_DRAFTS.md)
- [15 Readiness](15_PHASE3_READINESS.md)
- [16 Sources](16_SOURCE_LEDGER.md)
