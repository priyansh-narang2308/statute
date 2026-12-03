# Real-invoice benchmark

Every other test set in this project is synthetic. This one answers the obvious judge question: "does it work on real invoices?"

Real invoices stay on this machine. `data/real/` is gitignored and must never be uploaded or committed.

## 1. Collect

Aim for 30–50 **B2B tax invoices**: ones that show GSTINs, HSN codes and tax rates. Good sources:
- your own business purchase invoices (Amazon Business, Flipkart, telecom, cloud, co-working, CA fees)
- invoices a friendly business lets you use, with permission

Mix ERPs (Tally, Zoho, SAP, Busy, Marg, hand-made) and include a few with real mistakes if you have them.

Copy each invoice's text into `raw_invoices/<id>.txt`. For PDFs, use copy-paste or `pdftotext -layout`. Keep `raw_invoices/` outside the repo.

## 2. Anonymise

```bash
python scripts/anonymise_invoice.py raw_invoices/inv01.txt data/real/texts/inv01.txt
```

What the script changes:
- **GSTINs** become fictional ones with the same state code and the same checksum status, so the audit still behaves the same.
- **PAN, phone numbers, e-mail addresses, IFSC codes and bank account numbers** are masked.

What it doesn't change:
- **Names and addresses.** Replace any that identify someone by hand.
- **Amounts, rates, HSN codes, dates and states.** These must stay, because the audit depends on them.

## 3. Label

```bash
PYTHONPATH=src python -m evaluation.run_real draft
```

This writes **draft** labels in `data/real/labels/`, produced by the model and the engine. A draft is only a starting point and is never scored.

For each draft label:
1. Check the verdict and finding codes against the invoice and `docs/RULES.md`.
2. Fix anything wrong.
3. Set `"draft": false` and `"reviewed_by": "<your name>"`.

A labeller who doesn't trust the draft should label from scratch. The score is only as good as the labels.

## 4. Evaluate

```bash
PYTHONPATH=src python -m evaluation.run_real eval
```

This scores regex rules (A0) against the fine-tuned constrained model (A4s) on reviewed labels only. It reports exact-match and verdict accuracy, with paired 95% CIs, and writes only aggregate numbers to `results/real/metrics.json`.

Report the result as it comes out, including if it is worse than the synthetic numbers.
