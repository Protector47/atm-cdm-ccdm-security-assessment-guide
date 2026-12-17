# 07. CDM and CCDM specific assessments

Maps to the CDM domain (CDM-01 to CDM-14). These controls apply to Cash Deposit Machines (CDM) and Cash and Cheque Deposit Machines (CCDM). CDM-06 to CDM-10 and CDM-14 apply to CCDM only because they cover cheques. The other domains (PHY, LOG, XFS, CRY, NET, MON, GOV) also apply to these terminals.

## 1. Risk model for deposit machines

Deposit machines flip the main ATM risk. An ATM risks losing cash. A CDM or CCDM risks **crediting without cash** or **cash without a matching credit**, and risks disputes, counterfeit acceptance and, for cheques, duplicate presentment and exposure of cheque images.

The assessment follows the money: cash or cheque in, count, credit, reconcile, dispute.

## 2. Cash acceptance and counterfeit rejection (CDM-01)

- Identify the note acceptor model and firmware, and compare to the vendor's currently supported version.
- Verify the currency tables and denomination definitions are current. Ask when the last update was applied and how it was distributed.
- Validation settings should follow vendor and central bank guidance. Collect the configuration export.
- Check how suspect and rejected notes are logged and who reviews the reports.
- In the lab, with test notes provided under the RoE, confirm that rejection events are logged. Do not create counterfeit notes.

## 3. Escrow, retract and purge (CDM-02, CDM-12)

Review design and test records for the outcome of each path:

| Path | Question |
|---|---|
| Customer cancels after cash is in escrow | Is cash returned or retracted, and is the outcome recorded and reconciled? |
| Timeout while cash is in escrow | Same question |
| Power loss during count | What is the recovery state on restart? |
| Jam in the deposit path | Who can clear it, how is it logged, how is cash accounted? |
| Purge of the escrow | Who is allowed, and is it logged with a count? |

Evidence: design documents, vendor test results, bank lab test notes, and reconciliation records from past incidents.

## 4. Cassette and bin reconciliation (CDM-03)

Sample servicing events over the last quarter and compare, per event:

1. Machine count of accepted notes.
2. Physical count at emptying, done under dual custody.
3. Credits posted on the host during the period.

Differences should be zero or within an agreed tolerance, with investigation records for every difference. Check that the threshold for escalation exists and is used.

## 5. Envelope and envelope-less deposits (CDM-04, CDM-05)

- Envelope deposits: the declared amount is credited provisionally and verified later by two people. Review the opening procedure, the camera coverage of the opening room, and the dispute process.
- Envelope-less deposits: the machine count is the basis for credit. Review count accuracy, counterfeit handling, and what happens on communication loss.
- Credit conditions: the host credits only on a complete, validated count. Verify with transaction flow design and lab fault tests that interruptions produce a defined reconciled result. Reversal and exception queues must have owners.

## 6. Cheque processing for CCDM (CDM-06, CDM-07, CDM-09, CDM-10, CDM-14)

- **MICR and OCR**: confirm recognition thresholds, handling of low-confidence reads and mismatch between amount fields where the process checks them.
- **Image-based feature checks**: ultraviolet and infrared checks where supported by the scanner. Failed checks go to a decision queue.
- **Duplicate detection**: keys such as MICR data, amount and image hash, across terminals, branches and other channels, and across several days.
- **Clearing and cutoff**: end of day reconciliation between terminal captures and clearing batches, cutoff rules for weekends and holidays, unmatched item handling.
- **Physical cheque custody**: the cheque bin is opened under dual custody, items counted against the electronic records, and handover to processing is documented.

## 7. Cheque image protection (CDM-08)

- Where images are stored on the terminal, even temporarily: location, encryption, and deletion after transfer.
- Transfer: TLS to the capture platform with mutual authentication, see [06](06-network-and-host-communications.md).
- Downstream: encryption at rest, access control and retention.
- Cheque images contain account numbers and signatures. Treat evidence the same way as PAN: redact before including in reports.

## 8. Dispute and fraud audit trail (CDM-11, CDM-13)

- For a sample of deposits, rebuild the story: terminal ID, time, count, images, host record, credit, reconciliation. Gaps become findings.
- Records should be tamper-evident and retained for the legal and dispute periods.
- Limits: per transaction, daily and per account. Monitoring for repeated deposits near limits and unusual terminal use. Alert owners and response times.

## 9. Recycling CDMs

If the machine can also dispense, include the ATM view of the dispenser controls (XFS-03, XFS-05, XFS-06, XFS-07). Run `atm-assess export --type atm --domain XFS` and add the output to the CDM plan.

## 10. Evidence list

- Acceptor model, firmware and configuration export.
- Currency table version and update records.
- Reconciliation samples and investigation notes.
- Lab fault test notes.
- Cheque scanner configuration, reject statistics and decision queue report.
- Duplicate detection rule documentation and alert samples.
- Custody records.

## 11. Typical findings

- Currency tables updated on a long cycle with no process owner.
- Reconciliation differences closed without investigation.
- Cheque images left in a temporary folder on the terminal after transfer.
- Duplicate detection only inside one branch, not across channels.
- Deposit credits posted before the machine confirmed a complete count.
