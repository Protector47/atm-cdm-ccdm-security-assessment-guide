# 04. XFS middleware and peripheral security

Maps to the XFS domain (XFS-01 to XFS-11) and related CRY and MON controls.

## 1. Background

CEN/XFS (the Extensions for Financial Services standard, CWA 16926) gives the ATM application a standard interface to devices. The application calls the XFS manager, which loads a service provider (SP) per device. The SP talks to the physical device over USB, serial or an internal bus.

Security consequences:

- Whoever can put code between the application and the SP, or replace the SP, can influence what the devices do.
- If the device accepts commands from any host without authentication, the safety of the cash depends on the physical enclosure alone.
- Logs and traces at the XFS layer can contain sensitive data.

## 2. Inventory first

Build a table for each model:

| Device | Vendor, model, firmware | Link type | Authenticated or encrypted | SP version and signature |
|---|---|---|---|---|
| Dispenser or note acceptor | | | | |
| Card reader | | | | |
| EPP | | | | |
| Cheque scanner (CCDM) | | | | |
| Receipt printer | | | | |
| Sensors and alarm interface | | | | |

This is the main evidence for XFS-03, XFS-04 and XFS-09.

## 3. Service provider and middleware integrity (XFS-01, XFS-02)

- Get the vendor's release notes and signing information for the installed SP versions.
- Compare hashes and signatures with the expected values. The bank's software distribution team can provide the approved package hashes.
- Review NTFS or file permissions on SP and XFS manager folders, and registry or file permissions on XFS configuration.
- Confirm the logical service mappings in configuration match the baseline.
- Confirm FIM and allowlisting protect these paths (LOG-10, LOG-11).

## 4. Authenticated dispenser link (XFS-03)

Modern dispensers can authenticate the host PC and protect the command channel so that replacing the PC or attaching another controller does not produce cash. Older models do not.

Verify:

1. **Capability**: vendor documentation for the dispenser model and firmware. What feature exists, what it is called, what it protects.
2. **Enablement**: is it turned on in production? Collect the configuration export or vendor tool screen.
3. **Pairing and key handling**: how are pairing secrets or certificates created, stored, rotated and removed when a PC or dispenser is replaced.
4. **Fleet coverage**: how many terminals have it enabled? Report as a percentage by model.
5. **Lab acceptance**: in the bank's lab, with the vendor's acceptance procedure, confirm an unpaired host is refused by the device.

If the model cannot support it, the finding is a documented residual risk. The compensating controls are physical (PHY-05, PHY-12), monitoring (MON-05, MON-07) and the replacement plan.

## 5. Other peripheral links (XFS-04)

Classify each link:

- Authenticated or encrypted by the device.
- Unauthenticated but internal to a locked, tamper-monitored enclosure.
- Unauthenticated and reachable from a less protected area.

The last class is the high priority finding. Discuss design options with the vendor.

## 6. Dispenser logical controls (XFS-05, XFS-06)

- The transaction flow must require a host approval message before the dispense command. Review the design and the application release notes.
- Limits per transaction, per card and per day are enforced at the host. Terminal-only limits are a weak control.
- Service and test dispense functions: available only in supervisor or maintenance mode with strong authentication, with logs, and not reachable by customers or the kiosk user.
- Cassette and denomination configuration: restricted roles, change events with before and after values, reconciliation with replenishment.

## 7. Counterfeit detection, reject and retract accounting (XFS-07)

- Note validation settings: at the level recommended by the vendor and central bank.
- Reject and retract bins: counted at each service, reconciled against journal events, and unexpected totals are investigated.
- Dashboards: high reject or retract counts on a terminal trigger an alert.

## 8. Receipt and journal data (XFS-08)

- Collect sample receipts from test transactions. PAN is masked, no PIN-related data or track data is printed, error receipts included.
- Printed journals (if used): stored and destroyed securely.

## 9. Firmware signing and updates (XFS-09)

- Inventory firmware for each peripheral and compare to the approved list.
- Review the update channel: vendor tools, signed packages, who is allowed to run updates, whether the downgrade of firmware is blocked.
- Confirm update events are logged and that vendor update tools are not left on terminals.

## 10. Traces and diagnostics (XFS-10, XFS-11)

- Production trace level should be minimal. Debug traces can include track data, PAN or key material in some implementations.
- In the lab, run test card transactions with trace enabled and search for sensitive values using the redaction procedure from [01](01-engagement-scoping-and-roe.md). Findings go to CRY-08, CRY-09 or XFS-10.
- Remove service providers and tools for devices that are not fitted.

## 11. Evidence

- Peripheral inventory table, firmware versions, hash and signature results.
- Permission listings.
- Vendor documents and configuration exports.
- Lab acceptance results and notes.
- Redacted receipts.

## 12. Limits of this guide

Device-level protocols are vendor specific and not documented here. This guide intentionally does not describe how to send commands to devices without authorisation. If your assessment needs vendor-specific tests, obtain them from the vendor under the RoE and run them in the lab.
