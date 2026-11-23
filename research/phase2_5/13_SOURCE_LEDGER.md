# 13 — Phase 2.5 Source Ledger

All sources were retrieved **23 Nov 2026**. Earlier sources: Phase 1.5 S1–S28 and Phase 2 P1–P18.

| ID | Source | Locator | Used for | Class |
|---|---|---|---|---|
| Q1 | CBIC Tax Information Portal: CGST Act s.12 | taxinformation.cbic.gov.in/content/html/tax_repository/gst/acts/2017_CGST_act/active/chapter4/section12_v1.00.html | Time of supply, goods | **PRIMARY-VERBATIM** |
| Q2 | same: CGST Act s.14 | …/chapter4/section14_v1.00.html | Rate-change time of supply; 4-working-day proviso | **PRIMARY-VERBATIM** |
| Q3 | same: CGST Act section index (s.31, s.122 names) | API `viewAllSectionByActId/1000006` | Section existence | PRIMARY-REFERENCED |
| Q4 | same: IGST Act s.7, s.8, s.10 | API `viewAllSectionByActId/1000015` + section HTML | Inter/intra-State; place of supply | **PRIMARY-VERBATIM** |
| Q5 | same: CGST Rules, Rule 46 | …/rules/cgst_rules/active/chapter6/rule46_v1.00.html | Invoice particulars; **no amount-in-words requirement** | **PRIMARY-VERBATIM** |
| Q6 | PIB: "Recommendations of the 57th Meeting of the GST Council", 8 Oct 2026 | pib.gov.in/PressReleasePage.aspx?PRID=2320934 | Council recommendations; references to 9/2025-CTR S.Nos. | **PRIMARY-VERBATIM** |
| Q7 | GST Council press release PDF (same meeting) | gstcouncil.gov.in/sites/default/files/2026-10/press_release_0.pdf | Corroboration | PRIMARY (not opened) |
| Q8 | TaxO: 30 Oct 2026, 02/2026 & 03/2026-CT(R) gist + links to notification PDFs | taxo.online/latest-news/30-10-2026-cbic-notifies-for-rate-rationalisation… | 2/2026, 3/2026 content | SECONDARY (PDF copies linked, not opened) |
| Q9 | TaxGuru: "GST changes from 1st November 2026: item-wise guide", 3 Nov 2026 | taxguru.in/goods-and-service-tax/gst-1-november-2026-item-wise-guide-notifications.html | 2/2026–10/2026-CT(R), 3–7/2026-CT; s.14 worked examples | SECONDARY |
| Q10 | A2Z Taxcorp: 2/2026 summary; 19/2025 gazette copy | a2ztaxcorp.net/…; a2ztaxcorp.net/wp-content/uploads/2025/12/CBIC-No.-19-2025-Central-Tax-Rate.pdf | 2/2026; 19/2025 | SECONDARY (+ gazette copy not opened) |
| Q11 | GST Council monthly newsletter, Dec 2025 | gstcouncil.gov.in/sites/default/files/2026-01/monthly_newsletter_december_2025_1_0.pdf | 19/2025 tobacco rates | PRIMARY-REFERENCED (via search snippet) |
| Q12 | Search listings: 01/2026-CT(R) 30 Apr 2026, corrigendum 6 May 2026 | taxrealtime.in; idtc.icai.org | 01/2026 existence/date | SECONDARY (single listing; content unverified) |
| Q13 | fintaxblog / onlinetaxupdate copies of 9/2025-CT(R) | fintaxblog.com/files/2025/cbic-central-tax-rate-notification-9-2025-dated-17-09-2025.pdf | 9/2025 date, supersession of 1/2017 | SECONDARY |
| Q14 | E-invoice IRP validation guides (ClearTax, Tally, Gimbooks, Vertex) | cleartax.in/s/gst-common-errors-e-invoicing; developer.vertexinc.com/einvoicing/docs/india-rules | What the IRP already validates | SECONDARY (vendor docs) |
| Q15 | ClearTax ITC / AI pages; Tally AI capture; ICAI AI use-case library | cleartax.in/s/ai-itc-matching; tallysolutions.com/ai-for-business/…; ai.icai.org/usecases_details.php?id=… | Competitive landscape | VENDOR-CLAIM / DOC |
| Q16 | Adaption docs: "Download the model" | docs.adaptionlabs.ai/autoscientist/interpreting-results (llms-full §2062) | Checkpoint download as a LoRA tgz | PRIMARY (docs) |
| Q17 | Adaption docs: full dump `llms-full.txt` | docs.adaptionlabs.ai/llms-full.txt (14,408 lines, 60 page headers) | Coverage check of all doc pages | PRIMARY (docs) |
| Q18 | Local machine: `df -h /`, `~/.ollama/models` manifests | local | 17 GB free; cached qwen3.5:2b (2.74 GB), gemma4:e2b (7.16 GB); gemma-4-e4b-it is an alias of the same blob | VERIFIED |

## Not reachable / not done
- The CBIC notification list API returns 401 or the app shell to scripted requests, so **no notification text was read from CBIC directly**.
- egazette.gov.in was not tried yet (Week 1, Monday).
- Discord, X and LinkedIn channels of Adaption were not read.

## UNKNOWN register (Phase 2.5)
- Notification amendments between 1 and 23 Nov 2026 (none found; absence not proven).
- The content of 01/2026-CT(R).
- Whether PAN 4th-character `Q` is unused.
- The `qwen3.5:4b` download size.
- AutoScientist price.
- Weekly-challenge metric.
- Free-plan weight-publishing licence.
- User demand (0 interviews).
