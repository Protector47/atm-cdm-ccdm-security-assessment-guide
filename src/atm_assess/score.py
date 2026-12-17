"""Scoring of a completed assessment file."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from atm_assess.catalog import (
    DOMAINS,
    SEVERITIES,
    TERMINALS,
    filter_controls,
    sort_controls,
)

STATUSES = ["pass", "fail", "na", "untested"]
WEIGHTS = {"Critical": 10, "High": 6, "Medium": 3, "Low": 1}
READY_THRESHOLD = 90.0
CONDITIONAL_THRESHOLD = 70.0


class AssessmentError(Exception):
    """Raised when an assessment file is unusable."""


def load_assessment(path: Path | str) -> dict[str, Any]:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise AssessmentError(f"assessment file not found: {p}") from exc
    except json.JSONDecodeError as exc:
        raise AssessmentError(f"assessment is not valid JSON: {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise AssessmentError("assessment root must be a JSON object")
    return data


def validate_assessment(
    assessment: dict[str, Any], controls: list[dict[str, Any]]
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    meta = assessment.get("assessment")
    if not isinstance(meta, dict):
        errors.append("assessment block is missing")
        meta = {}
    terminal = meta.get("terminal_type")
    if terminal not in TERMINALS:
        errors.append(f"assessment.terminal_type must be one of {TERMINALS}")
    results = assessment.get("results")
    if not isinstance(results, list):
        errors.append("results must be a list")
        return errors, warnings

    known = {c["id"]: c for c in controls}
    seen: set[str] = set()
    for index, item in enumerate(results):
        if not isinstance(item, dict):
            errors.append(f"results[{index}]: must be an object")
            continue
        cid = item.get("id")
        if cid not in known:
            errors.append(f"results[{index}]: unknown control id {cid!r}")
            continue
        if cid in seen:
            errors.append(f"{cid}: duplicate result")
        seen.add(cid)
        if item.get("status") not in STATUSES:
            errors.append(f"{cid}: status must be one of {STATUSES}")
        notes = item.get("notes", "")
        if not isinstance(notes, str):
            errors.append(f"{cid}: notes must be a string")
        if terminal in TERMINALS and terminal not in known[cid]["applies_to"]:
            warnings.append(f"{cid}: does not apply to {terminal}, result ignored")
    return errors, warnings


def _blank_counts() -> dict[str, int]:
    return {"total": 0, "pass": 0, "fail": 0, "na": 0, "untested": 0}


def compute_score(assessment: dict[str, Any], controls: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute counts, readiness score and rating. Call validate_assessment first."""
    meta = assessment["assessment"]
    terminal = meta["terminal_type"]
    applicable = sort_controls(filter_controls(controls, terminal.lower()))
    status_by_id: dict[str, str] = {}
    notes_by_id: dict[str, str] = {}
    for item in assessment["results"]:
        status_by_id[item["id"]] = item["status"]
        notes_by_id[item["id"]] = item.get("notes", "")

    totals = _blank_counts()
    by_domain = {code: _blank_counts() for code in DOMAINS}
    by_severity = {sev: _blank_counts() for sev in SEVERITIES}
    failed: list[dict[str, str]] = []
    untested_priority: list[str] = []
    earned = 0
    possible = 0

    for c in applicable:
        status = status_by_id.get(c["id"], "untested")
        for bucket in (totals, by_domain[c["domain"]], by_severity[c["severity"]]):
            bucket["total"] += 1
            bucket[status] += 1
        weight = WEIGHTS[c["severity"]]
        if status != "na":
            possible += weight
        if status == "pass":
            earned += weight
        if status == "fail":
            failed.append(
                {
                    "id": c["id"],
                    "title": c["title"],
                    "severity": c["severity"],
                    "notes": notes_by_id.get(c["id"], ""),
                }
            )
        if status == "untested" and c["severity"] in ("Critical", "High"):
            untested_priority.append(c["id"])

    score = round(100.0 * earned / possible, 1) if possible else 0.0
    assessed = totals["pass"] + totals["fail"]
    in_scope = totals["total"] - totals["na"]
    coverage = round(100.0 * assessed / in_scope, 1) if in_scope else 0.0

    critical_failed = by_severity["Critical"]["fail"]
    critical_untested = by_severity["Critical"]["untested"]
    if not possible:
        rating = "Not assessed"
    elif critical_failed:
        rating = "Not ready"
    elif critical_untested:
        rating = "Incomplete"
    elif score >= READY_THRESHOLD:
        rating = "Ready"
    elif score >= CONDITIONAL_THRESHOLD:
        rating = "Conditionally ready"
    else:
        rating = "Not ready"

    return {
        "assessment": meta,
        "terminal_type": terminal,
        "totals": totals,
        "by_domain": by_domain,
        "by_severity": by_severity,
        "readiness_score": score,
        "coverage_percent": coverage,
        "rating": rating,
        "failed_controls": failed,
        "untested_critical_or_high": untested_priority,
    }


def _cell(text: str) -> str:
    return str(text).replace("|", "/").replace("\n", " ").strip()


def render_score_markdown(result: dict[str, Any]) -> str:
    meta = result["assessment"]
    totals = result["totals"]
    lines = ["# Assessment Summary", ""]
    if meta.get("sample_data"):
        lines += ["> SAMPLE DATA. Fictional example, not a real assessment.", ""]
    lines += [
        f"- Assessment: {_cell(meta.get('name', '')) or '(unnamed)'}",
        f"- Terminal type: {result['terminal_type']}",
        f"- Assessor: {_cell(meta.get('assessor', '')) or '(not set)'}",
        f"- Date: {_cell(meta.get('date', '')) or '(not set)'}",
        f"- Readiness score: {result['readiness_score']} / 100",
        f"- Coverage: {result['coverage_percent']}% of in-scope controls tested",
        f"- Rating: {result['rating']}",
        "",
        "## Totals",
        "",
        "| Applicable | Pass | Fail | N/A | Untested |",
        "|---|---|---|---|---|",
        f"| {totals['total']} | {totals['pass']} | {totals['fail']} "
        f"| {totals['na']} | {totals['untested']} |",
        "",
        "## By domain",
        "",
        "| Domain | Total | Pass | Fail | N/A | Untested |",
        "|---|---|---|---|---|---|",
    ]
    for code, name in DOMAINS.items():
        b = result["by_domain"][code]
        if b["total"]:
            lines.append(
                f"| {code} {name} | {b['total']} | {b['pass']} | {b['fail']} "
                f"| {b['na']} | {b['untested']} |"
            )
    lines += [
        "",
        "## By severity",
        "",
        "| Severity | Total | Pass | Fail | N/A | Untested |",
        "|---|---|---|---|---|---|",
    ]
    for sev in SEVERITIES:
        b = result["by_severity"][sev]
        lines.append(
            f"| {sev} | {b['total']} | {b['pass']} | {b['fail']} | {b['na']} | {b['untested']} |"
        )
    lines += ["", "## Failed controls", ""]
    if result["failed_controls"]:
        order = {s: i for i, s in enumerate(SEVERITIES)}
        for f in sorted(result["failed_controls"], key=lambda x: (order[x["severity"]], x["id"])):
            note = f" Notes: {_cell(f['notes'])}" if f["notes"] else ""
            lines.append(f"- {f['id']} [{f['severity']}] {f['title']}.{note}")
    else:
        lines.append("None.")
    lines += ["", "## Untested Critical and High controls", ""]
    if result["untested_critical_or_high"]:
        lines.append(", ".join(result["untested_critical_or_high"]))
    else:
        lines.append("None.")
    lines += [
        "",
        "## How the score is computed",
        "",
        "Weights: Critical 10, High 6, Medium 3, Low 1. Score is the weight of passed "
        "controls divided by the weight of all in-scope (non N/A) controls. Untested "
        "controls count as not passed. Any failed Critical control forces Not ready. "
        "Any untested Critical control caps the rating at Incomplete. Otherwise 90 or "
        "above is Ready, 70 or above is Conditionally ready, below 70 is Not ready.",
        "",
    ]
    return "\n".join(lines)
