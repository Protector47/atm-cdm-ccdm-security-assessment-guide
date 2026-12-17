<p align="center">
  <img src="assets/banner.svg" alt="ATM, CDM and CCDM Security Assessment Guide" width="100%">
</p>

# ATM, CDM and CCDM Security Assessment Guide

A practical guide and checklist for authorised penetration testing and security assessment (VAPT) of ATMs, Cash Deposit Machines (CDM) and Cash and Cheque Deposit Machines (CCDM). It is written for bank security teams and for assessors working under a signed rules of engagement.

It covers the physical enclosure, operating system and kiosk, XFS middleware and peripherals, EPP and key management, network and host protocol, deposit-specific controls, monitoring and response, and governance. Each topic is a verification procedure: what to inspect, what evidence to collect, what passes, and how to fix a failure.

This repository does not contain exploit code, jackpotting tools, skimmer designs, or steps to take cash from a terminal, and it will not accept them. See [CONTRIBUTING.md](CONTRIBUTING.md).

## What is in the repository

- 99 atomic controls in [controls/controls.json](controls/controls.json), each with objective, verification steps, evidence, pass criteria, remediation and high-level references.
- 9 assessment guides in [docs/](docs/).
- Generated checklists in [checklists/](checklists/): master Markdown, master CSV, and per-terminal views for ATM, CDM and CCDM.
- Templates for the rules of engagement, pre-assessment questionnaire and findings in [templates/](templates/).
- A sample CCDM assessment and report (sample data) in [examples/](examples/).
- `atm-assess`, an offline Python command line tool, standard library only, to validate the catalog, export blank checklists and score completed assessments.

## Repository map

```text
assets/banner.svg                 Banner image
controls/controls.json            Canonical control catalog (source of truth)
checklists/master-checklist.md    Generated, grouped by domain, with checkboxes
checklists/master-checklist.csv   Generated, spreadsheet safe
checklists/by-terminal/           Generated ATM, CDM and CCDM views
docs/01 to 09                     Assessment guides
templates/                        RoE, questionnaire, finding report
examples/                         Sample assessment JSON and score report
src/atm_assess/                   CLI package
tests/                            pytest suite
scripts/sync_checklists.py        Regenerates checklists from the catalog
scripts/check_repo.py             Dashes, links, schema, sync, example checks
```

## Terminal type matrix

| Aspect | ATM | CDM | CCDM |
|---|---|---|---|
| Function | Withdrawal and banking services | Cash deposit | Cash and cheque deposit |
| Cash path | Dispenser, cassettes, reject and retract | Acceptor, escrow, deposit cassettes | Acceptor, escrow, cassettes, cheque scanner and bin |
| Card and PIN | Card reader, EPP | Card reader and EPP, or account entry | Card reader and EPP, or account entry |
| Main business risk | Unauthorised cash out | Credit without cash, counterfeit, disputes | CDM risks plus duplicate cheques and image exposure |
| Controls in catalog | 85 | 89 | 95 |
| Domains | PHY LOG XFS CRY NET MON GOV | Same plus CDM | Same plus CDM |

## Control domains

| Code | Domain | Controls | ATM | CDM | CCDM | Guide |
|---|---|---|---|---|---|---|
| PHY | Physical and Hardware | 14 | 14 | 14 | 14 | [guide](docs/02-physical-and-hardware-controls.md) |
| LOG | OS, Kiosk and Logical | 17 | 17 | 17 | 17 | [guide](docs/03-os-kiosk-and-logical-controls.md) |
| XFS | XFS, Middleware and Peripherals | 11 | 11 | 7 | 7 | [guide](docs/04-xfs-middleware-and-peripheral-security.md) |
| CRY | Cryptography, EPP and PIN Security | 12 | 12 | 12 | 12 | [guide](docs/05-cryptography-epp-and-pin-security.md) |
| NET | Network and Host Communications | 11 | 11 | 11 | 11 | [guide](docs/06-network-and-host-communications.md) |
| CDM | CDM and CCDM Cash and Cheque Deposit | 14 | 0 | 8 | 14 | [guide](docs/07-cdm-and-ccdm-specific-assessments.md) |
| MON | Logging, Monitoring and Incident Response | 10 | 10 | 10 | 10 | [guide](docs/08-logging-monitoring-and-incident-response.md) |
| GOV | Governance, Vendor and CIT Operations | 10 | 10 | 10 | 10 | [guide](docs/09-reporting-remediation-and-compliance.md) |
| | **Total** | **99** | **85** | **89** | **95** | |

Guides [01](docs/01-engagement-scoping-and-roe.md) (scoping and rules of engagement) and [09](docs/09-reporting-remediation-and-compliance.md) (reporting, risk rating and compliance alignment) apply to every assessment.

## Quickstart: checklist CLI

Python 3.10 or newer. No runtime dependencies.

```bash
git clone https://github.com/Protector47/atm-cdm-ccdm-security-assessment-guide.git
cd atm-cdm-ccdm-security-assessment-guide
pip install -e .

# check the catalog and that checklists match it
atm-assess validate

# blank checklists
atm-assess export --type atm --format md -o atm-checklist.md
atm-assess export --type cdm --format csv -o cdm-checklist.csv
atm-assess export --type ccdm --domain CDM --format md

# blank assessment file to fill in (status: pass, fail, na, untested)
atm-assess export --type ccdm --format json -o assessments/site-001.json   # create the assessments/ folder first (it is git-ignored)

# score a completed assessment
atm-assess score assessments/site-001.json --format md -o assessments/site-001-summary.md
atm-assess score examples/sample-ccdm-assessment.json --format json
```

Run the tool from a clone of the repository, or pass `--catalog path/to/controls.json`.

### Scoring

Weights are Critical 10, High 6, Medium 3, Low 1. The readiness score is the weight of passed controls divided by the weight of in-scope (non N/A) controls. Untested controls count as not passed. A failed Critical control makes the rating Not ready, an untested Critical control caps it at Incomplete, otherwise 90 or more is Ready, 70 or more is Conditionally ready. The score is a management summary and does not replace the findings list.

### CSV safety

Cells that start with `=`, `+`, `-`, `@`, tab or carriage return are prefixed with a single quote in CSV exports so spreadsheets do not evaluate them as formulas.

### Editing the catalog

`controls/controls.json` is the source of truth. After editing it, run `python scripts/sync_checklists.py` and commit the regenerated files. CI fails if the checklists drift.

## Suggested assessment flow

1. Scope and get authorisation: [01](docs/01-engagement-scoping-and-roe.md) and [templates/](templates/).
2. Export the checklist for the terminal type.
3. Work through the domains using guides 02 to 08. Prefer a lab terminal built from the production image for functional tests.
4. Record pass, fail, na or untested per control, with notes pointing to evidence.
5. Score, write findings, rate risk, agree remediation: [09](docs/09-reporting-remediation-and-compliance.md).
6. Retest.

## Scope and limits

- Intended only for terminals your organisation owns or has written permission to assess.
- Verification guidance is vendor neutral. Device specific procedures come from the vendor and the bank's lab.
- References to PCI DSS, PCI PTS, PCI PIN, EMV, CEN/XFS, ISO and central bank requirements are for orientation, not a formal compliance mapping.
- The catalog is a baseline. Add controls for your estate and regulator.

## Development

```bash
pip install -e ".[dev]"
ruff check .
pytest -v
python scripts/check_repo.py
```

CI runs ruff, pytest on Python 3.10 to 3.13, the repository checks (schema, checklist sync, internal links, dash check) and a CLI smoke test.

## License

MIT, see [LICENSE](LICENSE).

---

Maintained by [Protector47](https://github.com/Protector47) · https://www.protector47.com/
