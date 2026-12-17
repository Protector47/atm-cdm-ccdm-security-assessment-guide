# 01. Engagement scoping and rules of engagement

This guide is for authorised assessors working for or on behalf of the bank that owns the terminals. Nothing here is a way to take cash or to attack terminals you have no permission to test. Every procedure is written as verification: inspect, collect evidence, compare to a pass criterion, report, remediate.

## 1. Terminal types in scope

| Aspect | ATM | CDM | CCDM |
|---|---|---|---|
| Primary function | Cash withdrawal, balance, other services | Cash deposit | Cash and cheque deposit |
| Cash path | Dispenser, cassettes, reject and retract bins | Note acceptor, escrow, deposit cassettes | Note acceptor, escrow, cassettes, plus cheque scanner and bin |
| Card and PIN | Card reader and EPP | Card reader and EPP (card-based deposit) or account entry | Card reader and EPP or account entry |
| Specific control domain | PHY, LOG, XFS, CRY, NET, MON, GOV | Same plus CDM domain | Same plus CDM domain, cheque controls |
| Special risks | Unauthorised dispense, skimming, logical attack on the dispenser link | Credit without cash, count disputes, counterfeit | All CDM risks plus cheque fraud, duplicate presentment, image exposure |

Recycling machines that both accept and dispense cash are assessed with the ATM view and the CDM view combined. Export both with `atm-assess export` and merge the lists.

## 2. Reference architecture

A terminal is made of the following parts. Record which exist on each model in scope.

1. **PC core**: operating system, ATM application, XFS middleware, service providers, local storage, network interface.
2. **Upper cabinet** (top box): holds the PC core and most peripherals. Accessible to service staff with the upper cabinet key.
3. **Safe or vault**: holds the cash devices and cassettes. Has its own lock authority.
4. **Peripherals**: card reader, encrypting PIN pad (EPP), receipt and journal printers, cameras, sensors, optional contactless reader.
5. **Cash modules**: dispenser (ATM), bunch note acceptor or cash recycler (CDM, CCDM), cheque scanner and bin (CCDM).
6. **Host and switch**: authorisation host, ISO 8583 or NDC/DDC gateway, HSM, key loading host.
7. **Back-office**: management server, software distribution, EJ collection, SIEM, remote support.

Build a one-page diagram showing each component, the link between them (USB, serial, internal bus, network), and where authentication, encryption or physical protection sits on that link. That diagram drives the assessment plan.

## 3. Scoping questions

Use `templates/pre-assessment-questionnaire.md` and confirm:

- Terminal models, firmware, OS image versions and counts in the fleet.
- Which models are legacy or near end of support.
- Which terminals are physically available for testing and where.
- Who owns the host, the HSM, key loading, network, SOC, CIT and the vendor contract.
- Whether the bank has a lab terminal that matches the production image.
- Regulatory drivers: central bank directives, card scheme rules, PCI DSS and PCI PIN scope.
- Existing reports: prior assessments, vendor audits, incident history.

## 4. Choosing lab or production terminals

Default rule: **logical and functional verification runs on a lab terminal built from the production image.** Production terminals are used for observation and read-only inspection unless the bank approves more.

| Activity | Lab terminal | Production terminal |
|---|---|---|
| Configuration review and exports | Yes | Yes, read only |
| Kiosk escape test list (LOG-08, LOG-09) | Yes | Only in a maintenance window with the terminal out of service |
| Physical inspection (PHY domain) | Yes | Yes, with site and CIT cooperation |
| Fault and interruption tests (CDM-02, CDM-05) | Yes, with test notes | Not recommended |
| Sensor and alarm tests (PHY-04, MON-05) | N/A | Yes, with SOC and alarm provider informed |
| Searching for sensitive data in dumps and logs (CRY-08, CRY-09) | Yes, test cards only | Do not collect live card data |
| Key loading and EPP checks | Lab with test keys | Review procedures and records only |

Never use real cards, real accounts or live cash for functional testing. Use test cards and test keys provided by the bank, and test cash only in an approved test setup.

## 5. Rules of engagement

Use `templates/roe-authorization-template.md`. At minimum the RoE names:

- The authorising executive and the technical owner, with signatures.
- Exact terminals and sites in scope, by asset ID and address.
- Permitted activities and, equally important, **prohibited activities**: no live cash handling by assessors, no tests that could cause cash loss or customer impact, no tests against the production host or switch outside the agreed lab, no testing of third-party systems.
- Test windows, emergency stop contact and the rollback plan.
- The CIT, site, alarm provider and SOC notifications required before physical tests.
- Evidence handling, retention and secure destruction.
- Disclosure: who receives findings, and how critical findings are escalated immediately.

Stop conditions: stop and call the emergency contact if a terminal behaves unexpectedly, if a customer is present, if live cardholder data appears, or if the scope is unclear.

## 6. Handling PII, PAN and PIN data in evidence

- Assessors should not need real cardholder data. Prefer test cards.
- Redact PAN to at most first six and last four digits in any screenshot, log excerpt or report. Remove PIN-related data entirely.
- If live PAN appears in a log or dump, record that the exposure exists (this is a finding for MON-02 or CRY-09), redact the sample, and notify the data owner under the RoE incident clause. Do not copy the data off the terminal.
- Store evidence in an encrypted location with access limited to the assessment team, and delete on the schedule agreed in the RoE.
- Cheque images contain account numbers and signatures. Treat them like PAN: redact before including in reports.
- Photos of keypads, keys, safe lock mechanisms and alarm panels in reports must not show enough detail to defeat the control. Use close-ups only where necessary and mark the report appropriately.

## 7. Assessment workflow

1. Scoping and questionnaire.
2. RoE signed and notifications sent.
3. Document review: architecture, standards, key management, CIT procedures, vendor contracts.
4. Export the checklist for the terminal type with `atm-assess export --type ccdm --format json` (or the type in scope).
5. Inspection and verification by domain, recording status and notes against each control.
6. Score the results with `atm-assess score` and review the output.
7. Write findings with `templates/finding-report-template.md`, rate by [09](09-reporting-remediation-and-compliance.md).
8. Debrief, remediation plan, retest.

## 8. Competence and independence

Assessors need hardware and OS security skills, familiarity with XFS and payment security concepts, and the discipline to work around cash. Pair at least two people for physical work. Independence matters: staff who built or operate the fleet should not rate their own controls without review.
