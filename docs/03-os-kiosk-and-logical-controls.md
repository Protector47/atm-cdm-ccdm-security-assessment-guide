# 03. Operating system, kiosk and logical controls

Maps to the LOG domain (LOG-01 to LOG-17). Run configuration reviews on production terminals only as read-only exports. Run functional escape verification on a lab terminal built from the production image.

## 1. Baseline review approach

For each distinct image, collect once and compare across the fleet using a sample:

- OS edition, build number, support end date (LOG-05).
- Installed updates and last patch date (LOG-06).
- Local users, groups and the account that each service and task runs as (LOG-12).
- Listening ports, services, host firewall rules (LOG-16).
- Firmware settings (LOG-01 to LOG-03).
- Encryption status (LOG-04).
- Policy exports for kiosk shell, allowlisting and device control (LOG-07, LOG-10, LOG-15).

Ask the bank's engineering team to run the export scripts and review the output with you, rather than running unknown tools on production hosts yourself.

## 2. Firmware: password, Secure Boot, boot order (LOG-01 to LOG-03)

- Firmware administrator password: set, unique per group and held in a vault. Interview the engineers who have it.
- Secure Boot enabled with expected keys. On Windows, the system information tool reports Secure Boot state. On Linux, tooling such as `mokutil --sb-state` reports it.
- Boot order: only the internal system drive. Removable and network boot disabled. The boot menu is behind the firmware password.

Pass criteria are in the catalog. A common finding is a firmware password that is identical across the fleet or known by every field engineer.

## 3. Disk encryption (LOG-04)

- Windows: `manage-bde -status` shows the protector types. Expect TPM protection. If a PIN or network unlock is used, confirm the design for unattended reboot.
- Linux: `cryptsetup status` and key slot review.
- Review recovery key storage: it must be off the terminal and access-controlled.
- Note that disk encryption does not protect a running terminal. It protects against offline disk access.

## 4. Operating system and patching (LOG-05, LOG-06)

- Windows IoT Enterprise or LTSC are the supported options for terminals. Consumer editions are not.
- For any end-of-support image, ask for the exception record (GOV-07), the migration plan and the compensating controls: strict allowlisting, network isolation, FIM and monitoring.
- Patch review: pick ten terminals and compare their patch level against the baseline. Ask for the last three monthly rollouts and how many terminals missed the window.
- A rollout process should include a canary group and a rollback.

## 5. Kiosk shell lockdown (LOG-07)

Expected design:

- The ATM application is the shell, or runs under a locked-down shell policy.
- Task manager, run dialog, start menu, taskbar, notification area and system hotkeys are disabled for the kiosk account.
- Auto-restart of the application with a watchdog that never leaves a desktop visible.
- The kiosk account has no administrator rights and no network share access.

Verify by reviewing applied Group Policy or equivalent, the shell replacement value, and the account's rights.

## 6. Kiosk escape path verification (LOG-08, LOG-09)

The aim is to prove that the kiosk does not offer a path from the application to the operating system. This guide describes the test **categories**, not a catalogue of tricks.

Create a written escape test list with the bank, grouped by category:

| Category | What to confirm |
|---|---|
| Keyboard | Special keys, function keys and hotkeys do nothing outside the application. Physical keyboards are not connected in service. |
| Touchscreen | Long-press, multi-touch and edge gestures do not open system features. |
| Dialogs | The application never opens file, print, help or browser dialogs. If it must, they are restricted. |
| Links and embedded content | The application does not render untrusted web content. Any embedded browser is locked to approved destinations. |
| Accessibility | On-screen keyboard, narrator, magnifier, sticky key prompts and similar are disabled or confirmed to be sandboxed. |
| Error and crash paths | Crash dialogs, update prompts and notifications do not expose the desktop. |
| Boot and recovery | Recovery and safe modes require the firmware password or are unreachable. |

For each item record: image version, the test performed, the result, and a screen recording or photo. A failed item becomes a finding with the exact category and an owner. Remediate with policy, rebuild the image, and retest **the whole list** because fixes in one place often regress another.

## 7. Application allowlisting and FIM (LOG-10, LOG-11)

- AppLocker, WDAC or an equivalent product in **enforce** mode. Audit-only mode is a finding.
- Rules by publisher or hash. Rules that allow user-writable folders are a finding.
- Process for adding new software at release: signed packages, change control, rule update.
- FIM scope covers application folders, XFS service providers, configuration, scripts and relevant registry keys. Alerts go to the SIEM (MON-03).

## 8. Accounts and credentials (LOG-12 to LOG-14)

- List accounts and group membership. Look for standing interactive admin accounts, shared vendor accounts and old accounts.
- Local administrator password management: LAPS or a vault with unique per-terminal values and rotation.
- Auto-logon: if configured, the credential should belong to a low-privilege account that exists only for the kiosk. Review where it is stored and who can read it.
- Service accounts: least privilege, no interactive logon, no reuse across applications.

## 9. USB and DMA protection (LOG-15)

- Device control policy blocks storage and unexpected device classes. Allowed devices are by ID.
- Where hardware supports it, kernel DMA protection is on.
- Blocked device attempts produce events that reach the SIEM.
- Pair with PHY-12: physical port blocking and software device control are two layers.

## 10. Services, firewall and endpoint protection (LOG-16, LOG-17)

- Compare listening ports and services with the baseline. Remote desktop, file sharing, unused vendor tools and test services are the usual extras.
- Host firewall: inbound allowed only from management and application sources, outbound only to required destinations.
- Endpoint protection: allowlisting-led designs are preferred. If an agent is used, verify compatibility testing, update channel and health monitoring.

## 11. Linux-based terminals

Apply the same intent: signed bootloader and kernel, disk encryption, no root login, minimal packages, mandatory access control profile for the application, read-only system partitions where possible, and a locked-down session (no virtual console access, no display manager features beyond the application).

## 12. Evidence and reporting

For each LOG control record the terminal ID, image version, command output or screenshot name, date and assessor. Use the checklist notes field with a pointer to the evidence file. Findings affecting an image apply to every terminal on that image. State the fleet impact count in the report.
