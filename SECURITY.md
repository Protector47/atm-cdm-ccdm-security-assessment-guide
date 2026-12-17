# Security policy

## Scope

This repository contains documentation and an offline checklist tool. It does not contain exploit code and it does not talk to terminals or networks.

## Reporting a problem

Please report privately through GitHub: open the Security tab of this repository and choose "Report a vulnerability". Do not open a public issue for:

- A security problem in `atm-assess` (for example unsafe file handling).
- Content in the guides that would give meaningful uplift to an attacker and that should be removed or generalised.
- Real sensitive data committed by mistake.

You can expect an acknowledgement within 7 days.

## Using this material

The guides are for authorised assessments of terminals your organisation owns, or that you have written permission to test. Follow your rules of engagement, never use live cardholder data or live cash for testing, and follow local law and your regulator's rules.

## Handling assessment data

- Keep real assessment files, evidence and reports out of version control. The default `.gitignore` excludes `assessments/` and `evidence/`.
- Redact PAN, PIN-related data and cheque images before sharing any evidence.
