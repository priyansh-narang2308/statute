# 12 — Updated LinkedIn Post (draft, NOT published)

## What changed from the Phase 2 drafts and the first banner
- **Banner row 2 was legally wrong.** It said a 12% rate on a 5 Oct 2025 invoice is a mistake because the slab was "removed Sept 2025". CGST s.14 can make the old rate correct on that date (supply and payment before 22 Sep). We replaced it with a Nov 2026 example whose note says "check dates", which is the product's actual behaviour.
- "I'm training" changed to "I'm building": no training has happened.
- The originals are kept as `linkedin/banner_v1_2025.*`.
- The post no longer implies demand, penalties or accuracy numbers.

**Banner rows, current:**
- Pune → Mumbai · IGST 18% → *should be CGST + SGST*. Both are in Maharashtra, so it is intra-State if delivery is in Mumbai (IGST s.8(1), s.10(1)(a)).
- Retread tractor tyre · 18% → *rate cut 1 Nov · check dates*. 2/2026-CT(R): 5% from 1 Nov 2026. Which rate applies depends on s.14.
- Total ₹1,18,000 → *in words: ₹1,08,000*. This is a consistency flag, not a Rule 46 breach.

## Post (≈150 words)

> A tractor-tyre dealer sends you an invoice dated 12 November.
> 18% GST on retreaded tyres.
>
> Is that wrong? The rate dropped to 5% on 1 November.
>
> Honest answer: it depends. If the tyres were delivered and paid for in October, 18% can be correct. GST looks at three dates, not one.
>
> That's the kind of thing I want a small AI model to get right, and to say "I need the payment date" instead of guessing.
>
> So I'm building one for Indian GST invoices:
> • it reads messy invoice text
> • plain code does the maths and the rate lookup, with the rule it used
> • it runs on your own laptop, so supplier invoices never leave it
>
> Week 1 is about finding out whether a fine-tuned small model actually beats a plain one here. If it doesn't, I'll post that too.
>
> Accountants and CA folks: what's the most annoying mistake you find on supplier invoices?
>
> #GST #AI #BuildInPublic

**First comment:** the GitHub repo link, once it exists. Until then, no link (a dead link hurts reach and trust).

## Rules for any future post
- Every number in a post must come from `results/*.json`.
- Name no competitor.
- No penalty amounts.
- No "compliant" or "certified".
- No credit balances.
- No test samples from the hidden set.
- Fictional invoices only.
