# 01 — Current GST Law & Notification Matrix (as of 23 Nov 2026)

**Rule of this file:** a Council recommendation is **not law**. Only an Act provision in force, a Rule, or a notified Notification counts.

Confidence levels:
- **PRIMARY-VERBATIM**: text read on an official government site today.
- **PRIMARY-REFERENCED**: an official document names it, but its own text was not opened.
- **SECONDARY-CORROBORATED**: two or more independent professional sources agree, but the gazette was not opened.
- **UNVERIFIED**.

Not legal advice. Before any rule goes into the engine, a gazette copy must be opened and the confidence upgraded to PRIMARY-VERBATIM.

## 1. Statutory provisions used by v1

| Rule ID | Source | Provision | In force | What it says (paraphrase) | Engine use | Confidence |
|---|---|---|---|---|---|---|
| L-CGST-12 | CGST Act 2017 | s.12(2) | 1 Jul 2017 | Time of supply of goods is the **earlier of** (a) invoice date or the last date an invoice was due under s.31, and (b) the date payment is received. Payment date = **earlier of** the books entry and the bank credit. | Default time of supply when there is no rate change | PRIMARY-VERBATIM |
| L-CGST-14 | CGST Act 2017 | s.14 | 1 Jul 2017 | When the rate changes, time of supply depends on supply / invoice / payment relative to the change date. There are six cases, (a)(i)–(iii) and (b)(i)–(iii). Proviso: the payment date is the bank-credit date if the credit lands **more than 4 working days** after the change. | Choosing the rate version | PRIMARY-VERBATIM |
| L-CGST-31 | CGST Act 2017 | s.31 | 1 Jul 2017 | Obligation to issue a tax invoice | Scope anchor | PRIMARY-REFERENCED (section list) |
| L-IGST-7 | IGST Act 2017 | s.7(1), (5) | 1 Jul 2017 | Goods where the supplier location and place of supply are in different States/UTs = inter-State. Supplies to or by SEZ = inter-State. | Tax-type selection | PRIMARY-VERBATIM |
| L-IGST-8 | IGST Act 2017 | s.8(1) | 1 Jul 2017 | Same State/UT = intra-State, **except** SEZ, imports until they cross the customs frontier, and the tourist case (s.15) | Tax-type selection | PRIMARY-VERBATIM |
| L-IGST-10 | IGST Act 2017 | s.10(1)(a)–(c), (ca) | 1 Jul 2017; (ca) later | With movement: where the movement **terminates for delivery**. Bill-to/ship-to on a third party's direction: that third party's principal place of business. No movement: location at delivery. (ca) Unregistered recipient: the address on the invoice. | Place of supply | PRIMARY-VERBATIM |
| L-R46 | CGST Rules 2017 | Rule 46 (a)–(s) + provisos | as amended | Mandatory invoice particulars (see §2) | Field rules | PRIMARY-VERBATIM |

### s.14 decision table (verbatim logic, encoded)

Change date = C. S = supply date, I = invoice date, P = payment date (after the proviso is applied).

| Case | S vs C | I vs C | P vs C | Time of supply ⇒ rate |
|---|---|---|---|---|
| (a)(i) | before | after | after | earlier of I, P ⇒ **new** |
| (a)(ii) | before | before | after | I ⇒ **old** |
| (a)(iii) | before | after | before | P ⇒ **old** |
| (b)(i) | after | before | after | P ⇒ **new** |
| (b)(ii) | after | before | before | earlier of I, P ⇒ **old** |
| (b)(iii) | after | after | before | I ⇒ **new** |
| — | before | before | before | s.12 applies ⇒ **old** |
| — | after | after | after | s.12 applies ⇒ **new** |

**If S, I or P is missing and the dates around C matter, the engine returns `NEEDS_REVIEW / RATE_TRANSITION_FACTS_MISSING`.**

**Proviso:** if the bank credit lands more than 4 working days after C, P = the bank-credit date. Working days need a holiday calendar. The engine ships a configurable calendar. With no calendar it emits NEEDS_REVIEW when the credit is 4–8 calendar days after C.

**Unit test cases** (retreaded tractor tyres, HSN 4012, 18% → 5% on 1 Nov 2026; these also match the cross-check table in TaxGuru 3 Nov 2026):

```
T14-1  S=28-Oct I=28-Oct P=05-Nov  -> 18%  (a)(ii)
T14-2  S=30-Oct I=03-Nov P=04-Nov  -> 5%   (a)(i)
T14-3  S=04-Nov I=30-Oct P=31-Oct  -> 18%  (b)(ii)
T14-4  S=04-Nov I=30-Oct P=06-Nov  -> 5%   (b)(i)
T14-5  S=20-Oct I=02-Nov P=25-Oct  -> 18%  (a)(iii)
T14-6  S=02-Nov I=03-Nov P=29-Oct  -> 5%   (b)(iii)
T14-7  S=?      I=02-Nov P=?       -> NEEDS_REVIEW
```

## 2. Rule 46 field matrix (v1 subset: B2B, registered recipient, domestic goods)

| Clause | Particular | v1 check | Severity if missing |
|---|---|---|---|
| (a) | Supplier name, address, GSTIN | presence + GSTIN structure | ERROR |
| (b) | Serial no. ≤16 chars, only `A-Z a-z 0-9 - /`, unique per FY | length + charset (uniqueness is out of scope for a single invoice) | ERROR |
| (c) | Date of issue | presence + valid date | ERROR |
| (d) | Recipient name, address, GSTIN/UIN (if registered) | presence + structure | ERROR |
| (e)/(f) | Unregistered-recipient details | **out of scope (B2C)** | — |
| (g) | HSN code | presence; digit count by turnover class (proviso) → NEEDS_REVIEW if turnover unknown | ERROR / REVIEW |
| (h) | Description | presence | ERROR |
| (i) | Quantity + unit/UQC | presence (goods) | ERROR |
| (j) | Total value | presence + arithmetic | ERROR |
| (k) | Taxable value after discount | presence + arithmetic | ERROR |
| (l) | Rate(s) of tax | presence + match against the versioned table | ERROR |
| (m) | Tax amount(s) | presence + arithmetic + split | ERROR |
| (n) | Place of supply + State name (inter-State) | presence if inter-State | ERROR |
| (o) | Delivery address if different from place of supply | presence when indicated | WARN |
| (p) | Whether tax is payable on reverse charge | presence of the flag | WARN (v1 excludes RCM supplies) |
| (q) | Signature / digital signature | **not checkable from text** → ignored, documented | — |
| (r) | QR with IRN (e-invoice) | out of scope (e-invoiced documents are already IRP-validated) | — |
| (s) | Self-declaration (high-turnover, non-e-invoice) | out of scope | — |
| — | Amount in words | **not in Rule 46**; internal-consistency INFO only | INFO |

## 3. Rate notification change chain (goods, Central Tax (Rate))

| Notification | Date | Effective | Supersedes / amends | Content (v1-relevant) | Confidence |
|---|---|---|---|---|---|
| 1/2017-CT(R) | 28 Jun 2017 | 1 Jul 2017 | — | Original goods rate schedules | SECONDARY-CORROBORATED |
| **9/2025-CT(R)** | **17 Sep 2025** | **22 Sep 2025** | supersedes 1/2017-CT(R) | New schedules. Main slabs 5% (2.5+2.5) and 18% (9+9); 40% (20+20) demerit; special low slabs (1.5, 0.125, 0.75 CGST). 12% and 28% removed for most goods. | PRIMARY-REFERENCED (the PIB 57th release cites "notification No. 09/2025-CTR dated 17.09.2025" and its S.Nos.) + SECONDARY |
| 10/2025-CT(R) | 17 Sep 2025 | 22 Sep 2025 | goods exemption (Nil) list | Exempt goods | SECONDARY-CORROBORATED |
| 19/2025-CT(R) | 31 Dec 2025 | 1 Feb 2026 | amends 9/2025 | Tobacco, pan masala, cigarettes → 40%; bidi → 18%; RSP-based valuation; compensation cess withdrawn on those goods | SECONDARY-CORROBORATED (GST Council newsletter Dec 2025 + tax portals) |
| 01/2026-CT(R) | 30 Apr 2026 (corrigendum 6 May 2026) | 1 May 2026 | amends 9/2025 | Aligns the schedules with the Finance Act 2026 (tariff changes) | SECONDARY (one listing). **Entry-level content not verified.** |
| 02/2026-CT(R) | 27 Oct 2026 (portal shows 28 Oct) | 1 Nov 2026 | amends 9/2025 | New Sch. I S.No.272A: **retreaded tractor tyres (4012) 2.5% CGST = 5%**. Sch. II S.No.138 reworded: other retreaded/used tyres stay 18%. S.No.237 fertiliser entry: Explanation for seaweed-extract bio-stimulants. | SECONDARY-CORROBORATED (TaxO, TaxGuru, A2Z) |
| 03/2026-CT(R) | 27 Oct 2026 | 1 Nov 2026 | amends 10/2025 | Psyllium seeds 1211 90 13 → exempt (new S.No.87A) | SECONDARY-CORROBORATED |
| 04/2026-CT(R) | 27 Oct 2026 | 1 Nov 2026 | amends 4/2017 (RCM goods) | RCM on used cooking oil (1518), plastic waste (3915), tyre scrap (4004), e-waste (8549) from an unregistered supplier | SECONDARY-CORROBORATED |
| 05/2026–10/2026-CT(R) | 27 Oct 2026 | 1 Nov 2026 | services / RCM services / s.9(5) / s.148 | Services (out of v1 scope) | SECONDARY-CORROBORATED |
| 04/2026-CT (non-rate) | Oct 2026 | 1 Jan 2027 | 13/2020-CT | e-invoicing extended to RCM inward supplies from unregistered persons and to import of services | SECONDARY |

**Searched for amendments after 1 Nov 2026 up to 23 Nov 2026:** none found in the secondary indexes. The CBIC notification API is not publicly readable (it returns 401 or the app shell), so this is **UNVERIFIED-ABSENT**: it is not proven that none exist.

## 4. Engine policy derived from §3
1. The rate table is a **dated list**: `(hsn_prefix, description_guard, rate, valid_from, valid_to, source_notification, serial_no, schedule)`.
2. v1 ships **only HSN rows whose current text we have verified**. Every other HSN → `NEEDS_REVIEW / HSN_NOT_IN_VERIFIED_TABLE`.
3. Rows that depend on a description guard ("other than…", "pre-packaged and labelled…") → `NEEDS_REVIEW` unless the guard fact has been extracted.
4. Any invoice whose relevant date window crosses an effective date in the table applies the s.14 table.

## 5. 57th GST Council (8 Oct 2026): recommendation vs enacted

Source: PIB release PRID 2320934, 8 Oct 2026 (PRIMARY-VERBATIM).

| Recommendation | Legal vehicle needed | Enacted by 23 Nov 2026? |
|---|---|---|
| Retreaded tractor tyres to 5%; bio-stimulants clarification | Rate notification | **YES**, 02/2026-CT(R), effective 1 Nov 2026 |
| Psyllium Nil | Exemption notification | **YES**, 03/2026-CT(R) |
| RCM + 2% TDS on plastic/e-waste/tyre scrap/used cooking oil | Notification | **YES**, 04/2026-CT(R), 6/2026-CT, 7/2026-CT |
| EV passenger transport 5% option; ECO delivery 5% | Services notification | **YES**, 06/2026-CT(R) (services, out of scope) |
| Rule 14B (e-commerce small sellers), rules 19–21 | CGST Rules amendment | **YES (partly)**, 5/2026-CT. Some parts start 1 Dec 2026 / 1 Jan 2027 / 1 Apr 2027 |
| Omit s.69 (arrest); prosecution threshold ₹5 cr; s.73/74/74A ₹10k notice floor; s.125 penalty ₹25k→₹10k; s.17(5) ITC relaxations; s.54 refund automation | **Act amendment** (Finance Bill) | **NO evidence of enactment.** Treat as *not law*. |
| Return-amendment mechanism (rules 61(1A)/(1B), 86C, 86D) | Rules + portal | **Not in force**; the Council itself says from the April 2027 return |
| ARQP scheme | Concept note, in principle | **NO** |
| Sublimation paper heading 4809, toys under 9503 | Clarification/circular | Clarification only, no rate change |

## 6. Out-of-scope legal areas (documented and deliberately excluded)
- Exports, imports, SEZ (s.7(5), s.16 IGST).
- Reverse charge goods (4/2017 as amended).
- Composite/mixed supply (s.8 CGST).
- Margin scheme (8/2018-CT(R)).
- Compensation cess.
- Services.
- B2C (Rule 46(e)/(f)).
- E-invoice (Rule 48(4)).
- ITC eligibility (s.16/17).
