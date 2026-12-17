# Assessment Summary

> SAMPLE DATA. Fictional example, not a real assessment.

- Assessment: SAMPLE DATA: fictional CCDM assessment for Example Bank
- Terminal type: CCDM
- Assessor: Sample Assessor
- Date: 2026-01-15
- Readiness score: 88.8 / 100
- Coverage: 94.6% of in-scope controls tested
- Rating: Conditionally ready

## Totals

| Applicable | Pass | Fail | N/A | Untested |
|---|---|---|---|---|
| 95 | 81 | 7 | 2 | 5 |

## By domain

| Domain | Total | Pass | Fail | N/A | Untested |
|---|---|---|---|---|---|
| PHY Physical and Hardware | 14 | 12 | 1 | 1 | 0 |
| LOG OS, Kiosk and Logical | 17 | 16 | 1 | 0 | 0 |
| XFS XFS, Middleware and Peripherals | 7 | 6 | 1 | 0 | 0 |
| CRY Cryptography, EPP and PIN Security | 12 | 10 | 1 | 0 | 1 |
| NET Network and Host Communications | 11 | 9 | 1 | 1 | 0 |
| CDM CDM and CCDM Cash and Cheque Deposit | 14 | 11 | 1 | 0 | 2 |
| MON Logging, Monitoring and Incident Response | 10 | 8 | 1 | 0 | 1 |
| GOV Governance, Vendor and CIT Operations | 10 | 9 | 0 | 0 | 1 |

## By severity

| Severity | Total | Pass | Fail | N/A | Untested |
|---|---|---|---|---|---|
| Critical | 11 | 11 | 0 | 0 | 0 |
| High | 57 | 49 | 7 | 0 | 1 |
| Medium | 23 | 18 | 0 | 2 | 3 |
| Low | 4 | 3 | 0 | 0 | 1 |

## Failed controls

- CDM-09 [High] Duplicate cheque deposit detection. Notes: SAMPLE: Duplicate detection covers one branch only (fictional).
- CRY-05 [High] Key block usage. Notes: SAMPLE: Legacy key variants in use with no migration plan (fictional).
- LOG-08 [High] Kiosk escape path verification: keyboard and touchscreen. Notes: SAMPLE: Two items on the escape test list were not blocked on image 2.4 (fictional).
- MON-06 [High] Anomaly monitoring of dispense and deposit patterns. Notes: SAMPLE: No rule for terminals going offline in groups (fictional).
- NET-08 [High] Remote support controls. Notes: SAMPLE: Vendor remote sessions are not recorded (fictional).
- PHY-07 [High] Safe combination and electronic lock code governance. Notes: SAMPLE: Safe code unchanged since install per the fictional change log.
- XFS-04 [High] Authenticated links for other peripherals. Notes: SAMPLE: Cheque scanner link is unauthenticated USB reachable from the upper cabinet (fictional).

## Untested Critical and High controls

CRY-11

## How the score is computed

Weights: Critical 10, High 6, Medium 3, Low 1. Score is the weight of passed controls divided by the weight of all in-scope (non N/A) controls. Untested controls count as not passed. Any failed Critical control forces Not ready. Any untested Critical control caps the rating at Incomplete. Otherwise 90 or above is Ready, 70 or above is Conditionally ready, below 70 is Not ready.
