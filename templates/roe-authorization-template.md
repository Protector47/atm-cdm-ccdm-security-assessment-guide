# Rules of engagement and authorisation: ATM, CDM and CCDM assessment

Fill in every field. Do not start testing until this document is signed by the authorising executive and the technical owner.

## 1. Parties

| Role | Name | Organisation | Contact (24 hour) |
|---|---|---|---|
| Authorising executive | | | |
| Technical owner of terminals | | | |
| Lead assessor | | | |
| Emergency stop contact | | | |
| SOC contact | | | |
| CIT provider contact | | | |
| Alarm provider contact | | | |
| Terminal vendor contact | | | |

## 2. Scope

| Asset ID | Terminal type (ATM, CDM, CCDM) | Model and image version | Address | Lab or production |
|---|---|---|---|---|
| | | | | |

Out of scope (list systems, sites and third parties explicitly):

-
-

## 3. Permitted activities

Tick what applies and add detail.

- [ ] Documentation and configuration review
- [ ] Read-only configuration exports on production terminals
- [ ] Physical inspection without opening the safe
- [ ] Functional verification on a lab terminal (list the lab terminal IDs)
- [ ] Alarm and sensor tests in a coordinated window
- [ ] Observation of CIT or vendor servicing
- [ ] Observation of key ceremonies
- [ ] Network configuration review and limited validation from the terminal segment in the lab

## 4. Prohibited activities

- Handling live cash or live cheques.
- Use of real customer cards, accounts or PINs.
- Any test that could dispense, retain or credit real money.
- Testing against production host, switch, HSM or key loading systems unless listed in section 3.
- Copying live cardholder data off a terminal or server.
- Denial of service or load testing.
- Testing third-party systems or locations not listed in section 2.
- Anything not listed in section 3.

## 5. Schedule and notifications

| Item | Date and time (with time zone) | Who is notified |
|---|---|---|
| Start | | |
| End | | |
| Physical test window | | Site, CIT, alarm provider, SOC |
| Terminal out-of-service window | | Operations |

## 6. Stop conditions

Stop and call the emergency contact if: a customer is present, the terminal behaves unexpectedly, live cardholder data appears, an alarm response is dispatched, or any doubt exists about scope.

## 7. Evidence handling

- Evidence storage location and encryption:
- Redaction rule: PAN limited to first six and last four digits, PINs never recorded, cheque images redacted.
- Retention period and destruction date:
- Who may access evidence:

## 8. Reporting and disclosure

- Report recipients:
- Critical findings escalated within: ____ hours to ____
- Report classification:

## 9. Signatures

| Role | Name | Signature | Date |
|---|---|---|---|
| Authorising executive | | | |
| Technical owner | | | |
| Lead assessor | | | |
