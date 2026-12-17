# 02. Physical and hardware controls

Maps to the PHY domain (PHY-01 to PHY-14) and part of GOV. All procedures are inspection and verification of the bank's own terminals during an approved visit.

## 1. How to run a physical inspection

- Notify the site, CIT provider, alarm provider and SOC per the RoE.
- Work in pairs. One person inspects, the other records and watches the surroundings.
- Take overview photos before touching anything. Compare against the vendor build reference for the model.
- Do not open the safe or handle cash. Observe, photograph and ask custodians to demonstrate procedures.
- Leave the terminal in its original state and record the time you left.

## 2. Fascia and enclosure (PHY-01)

What to look at:

- Fit and finish of each panel. Look for gaps, uneven colour, new or non-standard fasteners, unusual adhesive residue or replaced parts.
- Card reader bezel, keypad surround, cash slot, receipt slot, cheque or envelope slot, and any other opening.
- Locks: model, condition, and whether the keys that open it are unique to the estate or region.

Pass: the terminal matches the vendor reference and there is no sign of tampering. Fail examples: foreign parts on the fascia, default or widely shared keys, damaged locks.

## 3. Safe or vault (PHY-02, PHY-03, PHY-05)

- Compare the safe plate with the procurement specification. Record the certified rating (for example under EN 1143-1 or the local standard the bank selected).
- Inspect for prior damage, welds or repairs. Previously attacked safes with partial repairs are a high priority finding.
- Anchoring: confirm anchor points exist and match the installation standard, and that the fixings cannot be reached from the public side.
- Boundary: ask the vendor or build team which cash-path components can be driven from the upper cabinet. The control objective is that someone with upper cabinet access alone cannot obtain cash. Cross-check against XFS-03 and XFS-05.

## 4. Sensors and alarms (PHY-04, MON-05)

- Inventory the sensors the model supports and what the bank enabled: seismic, heat, tilt, door and cabinet open, and any gas or explosive attack detection.
- Review configuration: enabled, sensitivity, tamper loop state.
- Alarm path test: with the alarm provider and SOC informed, trigger the safe-to-trigger events (for example open the upper cabinet door during the agreed window) and time the alert end to end. Do not simulate attacks on the safe.
- Record the time to alert and the response action. Compare with the SLA.

## 5. Keys, locks and combinations (PHY-06, PHY-07)

- Review the key register, key groups and re-keying history. Check that a lost key led to re-keying.
- Ask how many people hold upper cabinet keys and safe codes, and whether any hold both. The aim is split custody.
- For electronic locks, review code change records, who knows what, and that vendor default codes were removed.
- Never write down or photograph any live code during the assessment.

## 6. CCTV and privacy (PHY-08)

- Check field of view with a recorded frame or live view: the user area should be covered, the keypad entry should not be recorded legibly.
- Check retention and who can export footage.
- Check the keypad shield or recess design limits viewing angles.

## 7. Card reader protections (PHY-09, PHY-10)

- Compare the reader bezel with the vendor reference photo for the model. Add-on devices typically change the profile, colour, texture, or alignment.
- Confirm anti-skimming or fraud device detection features are fitted and enabled. Ask the field team how they inspect and what they do when they find something.
- Confirm shutter and jitter features are enabled where the reader model supports them. Record the model and setting.

Note: this guide intentionally does not describe how skimming or shimming devices are made or installed. The assessor's job is to verify the bank's protections and detection and the staff response.

## 8. EPP seals and inspection (PHY-11)

- Inspect the EPP for seals and labels. Compare serial number and model to the asset inventory and the approved PTS list (see CRY-01).
- Review the inspection routine: frequency, who performs it, what is done when a seal is damaged.
- A damaged seal, a different serial number or any unexpected EPP replacement should be handled as potential key compromise (CRY-11, CRY-12).

## 9. Ports and interfaces (PHY-12)

- With the upper cabinet open in an approved session, list the USB, Ethernet, serial and other ports and which are used.
- Confirm unused ports are blocked physically or disabled (LOG-15 for software side).
- Confirm there is no network jack or cable reachable from outside the locked enclosure.
- Record any port that is exposed by the model design and discuss compensating controls with the vendor.

## 10. Cabling and site (PHY-13, PHY-14)

- Follow cable routes from the terminal to the switch or router. Look for exposed runs, unprotected through-wall openings and unlocked comms cabinets.
- Compare site protections against the site risk assessment: lighting, mounting, bollards, staining or other cash protection, gas detection where used.
- High-risk sites (isolated, previous attacks) should have stronger protections. Record the gap between risk rating and installed protections.

## 11. CIT and vendor maintenance access

Observe or review a servicing visit:

- How the engineer or CIT crew proves identity and matches a work order.
- How the upper cabinet and safe are opened (who holds what, dual custody).
- What logs are written and where.
- What checks are done on exit: seals, sensors re-armed, ports closed.

Findings feed GOV-03 and GOV-04.

## 12. Evidence summary

| Control | Evidence |
|---|---|
| PHY-01 to PHY-03 | Photos, plates, install records |
| PHY-04 | Alarm test log with timestamps |
| PHY-06, PHY-07 | Key register, code change log, interviews |
| PHY-09, PHY-10 | Reader photos, settings screenshot, field inspection checklist |
| PHY-11 | Seal photos, serial comparison |
| PHY-12, PHY-13 | Port inventory, cable photos |

## 13. Common weak points seen in estates

- Shared or default upper cabinet keys across a region.
- Sensors fitted but disabled or not routed to the SOC.
- Network jacks in the upper cabinet that lead to the production VLAN.
- No documented response when an inspector finds an unusual device at the card reader.
- Safe codes unchanged since install.
