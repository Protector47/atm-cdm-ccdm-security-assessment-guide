# 09. Reporting, remediation and compliance

## 1. Risk rating model

Rate findings with two views: the control severity from the catalog (Critical, High, Medium, Low) and the **finding risk** after you consider the context. For terminals, three factors matter more than generic scoring tools capture.

| Factor | Question | Higher risk when |
|---|---|---|
| Cash-out impact | What is the worst realistic loss or customer impact? | Cash can leave the terminal, or credit can be posted without cash |
| Fleet replicability | How many terminals share this weakness? | Same image, key group, firmware or credential across a region or the estate |
| Physical access required | What access does the weakness need? | None or public-side access is enough, as opposed to a keyed, supervised or remote-only position |

Suggested finding risk matrix:

| Impact | Public access | Keyed or staff access | Remote or privileged access |
|---|---|---|---|
| Cash loss or major data exposure, fleet wide | Critical | Critical | High |
| Cash loss or major data exposure, single terminal | Critical | High | Medium |
| Limited loss or reconciliation gap, fleet wide | High | High | Medium |
| Limited impact, single terminal | Medium | Medium | Low |

Adjust with documented reasoning. Record the factor values in the finding so reviewers see why.

## 2. Readiness score from the CLI

`atm-assess score` computes a readiness score from a completed assessment file:

- Weights: Critical 10, High 6, Medium 3, Low 1.
- Score = weight of passed controls divided by weight of in-scope (non N/A) controls, times 100.
- Untested controls count as not passed.
- Any failed Critical control means **Not ready**.
- Any untested Critical control caps the rating at **Incomplete**.
- Otherwise 90 or more is **Ready**, 70 or more is **Conditionally ready**, below 70 is **Not ready**.

The score is a summary for management. It does not replace the findings list, and it says nothing about the controls you did not test. Report coverage next to the score.

## 3. Report structure

**Executive report** (2 to 4 pages):

1. Scope: terminal types, models, sites and dates.
2. Overall rating and score, with coverage.
3. Top five risks in business terms.
4. Remediation roadmap by time frame.
5. Decisions needed from management (funding, risk acceptance, vendor escalations).

**Technical report**:

1. Method and limitations: lab or production, sample size, tests not performed and why.
2. Per domain results (output of `atm-assess score --format md`).
3. Findings, each using `templates/finding-report-template.md`.
4. Evidence index with file names and hashes.
5. Retest results where applicable.

## 4. Writing a good finding

- Title states the condition, not the guess about attackers: "Dispenser accepts commands from unpaired host PC on model X firmware Y".
- Affected scope: models, images, key groups, counts.
- Evidence: screenshots, exports and notes with file references. Redacted.
- Impact in terms of cash, customers and compliance.
- Remediation with an owner, a first step and a measure of completion.
- Reference to the catalog control ID.

## 5. Remediation prioritisation

1. **Immediate** (days): conditions that allow cash loss or data exposure now, fleet-wide credentials, expired keys or certificates, live PAN in logs.
2. **Near term** (30 to 90 days): enabling existing features (device authentication, allowlisting enforce mode, sensor routing), firmware updates, firewall cleanup, procedure fixes.
3. **Planned** (quarters): image migrations, hardware replacement, redesign of key loading, network segmentation work.
4. **Accepted with compensating controls**: legacy models that cannot meet the control. Document the exception (GOV-07) with an expiry date and compensating controls.

For fleet-wide issues, plan rollout in waves with a canary group, and measure completion by percentage of terminals fixed.

## 6. Retest

- Retest each fixed finding with the same method used originally. Record the date, terminal IDs, and result.
- After image changes, rerun the full kiosk escape test list (LOG-08, LOG-09).
- Update the assessment JSON and rerun the score to show improvement.

## 7. Compliance alignment (high level)

This table is a guide for orientation. It is not a formal compliance mapping and does not replace assessment by a qualified assessor.

| Standard | Where this guide helps |
|---|---|
| PCI DSS | Requirements for secure configuration, patching, access control, logging, monitoring and network segmentation (LOG, NET, MON domains). Clear-text storage rules (CRY-09, MON-02). |
| PCI PTS POI | EPP approval, tamper evidence, secure mode (CRY-01, CRY-02, CRY-12, PHY-11). |
| PCI PIN Security Requirements | Key management, key loading, custodians, compromise response (CRY-03 to CRY-06, CRY-11). |
| EMV | Card reader and chip processing environment, card path protection (PHY-09, PHY-10). |
| CEN/XFS | Middleware and service provider controls (XFS domain). |
| ISO 9564 and ANSI X9.24 | PIN block formats and key management practice (CRY-07, CRY-04). |
| Central bank or regulator directives | Typical content includes physical protection, sensors, cash handling, incident reporting, fleet patching and key management. Map your regulator's list to catalog IDs in your own mapping (GOV-10). |
| ISO/IEC 27001 | Governance, supplier and operations controls (GOV domain). |

Every control in the catalog lists high-level references in its `references` field.

## 8. Metrics to track after the assessment

- Percentage of fleet at each patch and image level.
- Number of open Critical and High findings, and their age.
- Percentage of terminals with dispenser authentication enabled.
- Time to alert on physical tamper tests.
- Reconciliation differences per 1,000 deposit servicings.
