# Reason codes (engine 0.2.0)

Every finding has `code`, `severity`, `line_index` (or null), `field`, `expected`, `found` and `rule_ref`.

**Verdict precedence:**
1. `OUT_OF_SCOPE`: any scope reason. Findings are suppressed.
2. `ISSUES_FOUND`: any ERROR.
3. `NEEDS_REVIEW`: any review reason.
4. `PASS_CHECKED_SUBSET`: otherwise.

WARN and INFO findings never change the verdict.

## Findings
| Code | Severity | Rule ref | Meaning |
|---|---|---|---|
| R46_MISSING_SUPPLIER_DETAILS | ERROR | r.46(a) | Supplier name, address or GSTIN absent |
| R46_MISSING_RECIPIENT_DETAILS | ERROR | r.46(d) | Recipient name, address or GSTIN absent |
| R46_MISSING_INVOICE_NUMBER | ERROR | r.46(b) | No invoice number |
| R46_INVOICE_NO_INVALID | ERROR | r.46(b) | Not 1–16 chars of `A-Z a-z 0-9 / -` |
| R46_MISSING_DATE | ERROR | r.46(c) | No invoice date |
| R46_MISSING_RCM_FLAG | ERROR | r.46(p) | No statement of whether tax is payable on reverse charge |
| R46_MISSING_LINES / _HSN / _DESCRIPTION / _QTY_UNIT / _TAXABLE_VALUE / _RATE / _TAX_AMOUNT | ERROR | r.46(g)–(m) | Line-level particular absent (with line_index) |
| R46_MISSING_TOTAL_VALUE | ERROR | r.46(j) | No grand total |
| R46_MISSING_POS_INTERSTATE | ERROR | r.46(n) | Inter-State invoice without place of supply |
| GSTIN_STRUCTURE_INVALID | ERROR | GSTN format | Wrong shape or unknown state code |
| GSTIN_CHECKSUM_INVALID | ERROR | GSTN check digit | Check character wrong |
| GSTIN_STATE_MISMATCH | WARN | consistency | Printed state code differs from the GSTIN prefix |
| LINE_ARITHMETIC_ERROR | ERROR | r.46(i)–(k), s.15(3)(a) | qty × price − discount ≠ taxable value (tolerance INR 1) |
| TAX_AMOUNT_ERROR | ERROR | r.46(m) | taxable × rate ≠ tax amount |
| TOTAL_ARITHMETIC_ERROR | ERROR | r.46(j) | Column totals or grand total do not add up |
| ROUND_OFF_EXCESSIVE | WARN | consistency | Round-off > INR 1 |
| AMOUNT_IN_WORDS_INCONSISTENT | INFO | consistency only | Words ≠ figures (not a Rule 46 particular) |
| WRONG_TAX_TYPE | ERROR | IGST s.7/8, s.10(1) | IGST charged on an intra-State supply, or CGST+SGST on an inter-State one |
| CGST_SGST_UNEQUAL | ERROR | parallel schedules | CGST rate ≠ SGST rate on a line |
| POS_DECLARED_MISMATCH | ERROR | IGST s.10(1) | Declared place of supply ≠ computed |
| RATE_MISMATCH_FOR_HSN_AND_DATE | ERROR | notification + S.No. [row_id]; CGST s.12/14 | Charged rate ≠ the verified row valid at the time of supply |

## Needs-review reasons (abstention)
- `HSN_NOT_IN_VERIFIED_TABLE`
- `HSN_GUARD_FACT_MISSING`
- `RATE_VERSION_UNVERIFIED`
- `RATE_TRANSITION_FACTS_MISSING`
- `BANK_CREDIT_PROVISO_UNRESOLVED`
- `TAXABLE_VALUE_COMPONENTS_UNSUPPORTED`
- `DISPATCH_STATE_DIFFERS_FROM_REGISTRATION`
- `UTGST_RATES_NOT_VERIFIED`
- `PLACE_OF_SUPPLY_UNDETERMINED`
- `SUPPLIER_LOCATION_UNDETERMINED`
- `NON_FICTIONAL_GSTIN_IN_FICTIONAL_MODE`
- `EXTRACTION_INVALID` (evaluation harness only: model output that cannot be repaired into a valid schema)

## Out-of-scope reasons
- `REVERSE_CHARGE_YES`
- `SEZ`
- `EXPORT`
- `IMPORT`
- `E_INVOICE_IRN`
- `SERVICES_PRESENT`
- `DOC_TYPE_BILL_OF_SUPPLY`
- `DOC_TYPE_CREDIT_NOTE`
- `DOC_TYPE_OTHER`

## Reported assumptions
- `DELIVERY_ASSUMED_AT_RECIPIENT_ADDRESS`
- `UNSTATED_DATES_ASSUMED_WITHIN_60_DAYS_OF_INVOICE`
