# 05. Cryptography, EPP and PIN security

Maps to the CRY domain (CRY-01 to CRY-12) and related MON-02 and XFS-10.

## 1. Scope and ground rules

- This is a verification guide for the bank's own key management and terminals. Assessors do not extract, recover or handle live keys.
- Key ceremonies are observed, or evidence is reviewed. Test keys are used in the lab.
- Where PCI PIN Security Requirements apply, the bank's PIN compliance team owns the formal assessment. Use this guide to prepare and to cover gaps.

## 2. The encrypting PIN pad (CRY-01, CRY-02, CRY-12)

Verify:

1. The EPP is listed in the PCI SSC approved PTS devices list with the exact model, hardware and firmware versions in use.
2. The approval has not expired before the planned retirement date. Record the expiry for each model and estimate the number of units affected.
3. The EPP runs in the approved mode of operation and its configuration disables functions the bank does not need.
4. Firmware and configuration updates are authenticated.
5. The vendor's documented tamper response is understood: what the EPP does after tamper (key erasure) and what the bank does next. A tamper event is treated as key compromise and the EPP is replaced.

Evidence: a table of EPP model, firmware, approval number and expiry, with unit counts.

## 3. Key hierarchy (CRY-03)

A typical hierarchy:

| Key | Purpose | Notes |
|---|---|---|
| TMK (terminal master key) | Protects other keys during distribution to the terminal | Unique per terminal |
| TPK (terminal PIN key) | Encrypts the PIN block in the EPP | Unique per terminal, rotated |
| TAK (terminal authentication key) | MAC for messages | Unique per terminal |
| Data keys | Other data protection | As designed |

Check: documented generation, distribution, storage, usage, rotation, destruction. Check that production and test keys are separate and that no key is shared across terminals.

## 4. Key loading: RKL or manual (CRY-04)

Two accepted approaches:

- **Remote Key Loading (RKL)**: the key loading host and the terminal authenticate each other with asymmetric techniques, and the terminal key is delivered encrypted. Verify the trust anchors, certificate lifecycle, who controls the loading host, and logging.
- **Manual loading with dual control and split knowledge**: key components are held by separate custodians, each unaware of the others, loaded in a secure room. Verify custodian lists, logs, observation, storage of components in tamper-evident envelopes and safes, and destruction.

Findings to look for: a single person able to load keys, components emailed or stored electronically in the clear, shared custodian credentials, and no log of loadings.

## 5. Key blocks and key check values (CRY-05, CRY-06)

- **Key blocks** such as TR-31 bind a key with its usage (PIN encryption, MAC, data), mode and exportability, so the key cannot be misused for another purpose. Review where key blocks are used between the HSM, key loading host and EPP. Any use of legacy variants should have a documented exception and a migration plan.
- **KCV**: used to verify a key was loaded correctly without disclosing it. Check the method and length, and that KCV records are not stored with key components.

## 6. PIN block format (CRY-07)

- Identify the PIN block format at each hop. ISO 9564 formats 0, 1 and 3 are widely used, and format 4 is the newer AES-based format. Confirm the bank policy states the accepted formats.
- The host should reject blocks in unexpected formats. Review host configuration, not only the terminal.

## 7. Clear-text PIN and PAN exposure (CRY-08, CRY-09, MON-02)

The EPP should be the only place a PIN exists in the clear. Verify in the lab with test cards:

1. Review the architecture to confirm the PIN entry path is inside the EPP and the application never receives key presses for PIN digits.
2. Run representative transactions including error cases, then examine: application and XFS logs, trace files, crash dumps, page file, temp folders, EJ, and a packet capture from the terminal.
3. Use search patterns for the test PAN and test PIN to prove absence. Record the search method and results, and the location list.
4. Check that PAN appears masked in logs and EJ. Check that track data and card verification data are not stored after authorisation.

If live data is found in production, do not copy it. Redact, record the location, notify the data owner and open a finding.

## 8. TLS and PKI (CRY-10, NET-05)

- Certificate inventory for terminals and servers: issuer, algorithm, key size, expiry, where the private key lives.
- Terminal-side validation: chain, name and revocation behaviour, or pinning to an approved key. The terminal must fail closed.
- Client certificates on terminals: unique per terminal, stored with appropriate protection (TPM-backed where supported).
- Lifecycle: automated renewal, emergency replacement, and revocation process.

## 9. Compromise and custodians (CRY-11)

- Custodian list with vetting and training records, and clear separation of duties.
- A written procedure for suspected compromise: who decides, which keys to rotate, which terminals to quarantine, how EPPs are replaced, and how the host is protected during rotation.
- Tabletop exercise at least yearly, with notes.

## 10. Evidence and pass or fail summary

| Control | Core evidence | Typical fail |
|---|---|---|
| CRY-01 | Approval listing and expiry table | Expired or unlisted model |
| CRY-04 | Ceremony logs, RKL configuration | Single person key loading |
| CRY-05 | Format documentation | Variants without a plan |
| CRY-08 | Lab search record | PIN-related data in traces |
| CRY-09 | Lab search record | Track data in temp files |
| CRY-10 | Certificate inventory | No server validation, expired certificates |
