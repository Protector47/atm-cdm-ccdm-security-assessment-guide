# 08. Logging, monitoring and incident response

Maps to the MON domain (MON-01 to MON-10) and parts of GOV.

## 1. What good looks like

A compromised or tampered terminal should be noticed quickly, and the bank should be able to reconstruct what happened. That needs three things: complete and protected logs, a SOC that receives the right signals, and a plan the team has practised.

## 2. Electronic journal (MON-01, MON-02)

The EJ is the terminal's record of each transaction and device event.

Verify:

- How the EJ is written on the terminal, who can read or modify it, and how it is transferred to the EJ server.
- Integrity: sequence numbers with gap detection, hashes or signatures, and protection of the transfer.
- Masking: PAN is masked at write time, and no PIN-related or sensitive authentication data is written. Check test transactions, error transactions and reversal transactions.
- Retention and access on the EJ server, and use for disputes (see CDM-11).

In the lab, create a deliberate sequence gap in test data under the RoE and confirm the monitoring or processing flags it.

## 3. Operating system and security telemetry (MON-03, MON-10)

Collect for each terminal image:

- Windows event logs for logon, process creation (or Sysmon), service changes, scheduled tasks, device installation, and policy changes. Linux: auditd or journald equivalents.
- FIM events, allowlisting block events, and USB or device control events.
- Antimalware or EDR alerts if used.

Verify delivery to the SIEM: log source inventory, sample event with terminal ID, user and timestamp, and a silent-device report for terminals that stop sending. Verify time sync and retention.

## 4. Application and XFS events (MON-04)

- Supervisor logins, mode changes, cassette changes, counter resets, device errors, power events and door events are forwarded and parsed.
- Event mappings give analysts clear fields. Review three sample alerts to see if an analyst can act on them.

## 5. Physical tamper alerts (MON-05)

- Door open, cabinet open, seismic, heat, tilt and communication loss events reach the SOC.
- Response targets: who acts, how fast, and with what authority (call site, dispatch, remote disable).
- Test with a coordinated event as in [02](02-physical-and-hardware-controls.md) and record the timeline.

## 6. Anomaly monitoring (MON-06, MON-07, CDM-13)

Review the SOC's use case list. Typical useful cases:

| Use case | Signal |
|---|---|
| Spike in withdrawals or deposits on a terminal | Rate compared with its baseline |
| Many small transactions in a short window | Pattern on one terminal or across the fleet |
| High number of reject or retract events | Device health or attack indicator |
| Terminals going offline in groups | Network or coordinated activity |
| Maintenance outside work orders | Door and supervisor events with no matching ticket |
| Unexpected reboot or image change | Boot events, FIM and allowlisting events |
| New or unknown device attached | Device control events |

For each use case: data source, threshold, alert owner, measured false positive rate and examples of investigations.

## 7. Incident response (MON-08)

Check the playbook covers:

- Triggers: tamper alerts, suspected skimming device, suspected malware, abnormal cash movement, key compromise, vendor breach notice.
- Roles: incident commander, SOC lead, ATM operations, CIT, vendor, legal, communications, payments and card operations.
- Containment options: take the terminal out of service, disable the host profile, block the network port, rotate keys (see CRY-11), block affected cards where relevant.
- Customer and regulator communications and timelines.
- A way to test: tabletop exercise at least yearly. Ask for the last one and its action list.

## 8. Forensic evidence preservation (MON-09)

- Do not power off or reimage a suspect terminal before the decision is made. Powering off may lose volatile evidence but may also be the right safety action. The playbook should state who decides and why.
- Disk imaging tools, write blockers and chain of custody forms are available to trained staff.
- Logs from the SIEM, EJ server, firewall and alarm panel are preserved for the incident window.
- Physical evidence: seals, devices found on a terminal, and photos are bagged and logged.
- Retention periods meet legal and regulatory needs.

## 9. Evidence and metrics worth collecting

- Percentage of terminals reporting in the last 24 hours.
- Median time from tamper alert to action.
- Number of alerts per use case and percentage closed with a documented outcome.
- Number of EJ gaps detected and resolved.

## 10. Typical findings

- Sysmon or equivalent installed but not forwarded.
- Tamper alerts that go to an email inbox, not a monitored queue.
- No correlation between maintenance events and work orders.
- Playbook that lacks key rotation steps.
