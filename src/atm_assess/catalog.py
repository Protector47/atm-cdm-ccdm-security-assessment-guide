"""Control catalog loading, validation, filtering and rendering."""

from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

DOMAINS: dict[str, str] = {
    "PHY": "Physical and Hardware",
    "LOG": "OS, Kiosk and Logical",
    "XFS": "XFS, Middleware and Peripherals",
    "CRY": "Cryptography, EPP and PIN Security",
    "NET": "Network and Host Communications",
    "CDM": "CDM and CCDM Cash and Cheque Deposit",
    "MON": "Logging, Monitoring and Incident Response",
    "GOV": "Governance, Vendor and CIT Operations",
}
SEVERITIES: list[str] = ["Critical", "High", "Medium", "Low"]
TERMINALS: list[str] = ["ATM", "CDM", "CCDM"]
EXPORT_TYPES: list[str] = ["all", "atm", "cdm", "ccdm"]

STRING_FIELDS = ("title", "objective", "pass_criteria", "remediation")
LIST_FIELDS = ("verification_steps", "evidence", "references")
REQUIRED_FIELDS = (
    "id",
    "domain",
    "applies_to",
    "title",
    "severity",
    "objective",
    "verification_steps",
    "evidence",
    "pass_criteria",
    "remediation",
    "references",
)
ID_PATTERN = re.compile(r"^([A-Z]{3})-(\d{2})$")
CSV_DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
CSV_COLUMNS = (
    "id",
    "domain",
    "domain_name",
    "applies_to",
    "severity",
    "title",
    "objective",
    "verification_steps",
    "evidence",
    "pass_criteria",
    "remediation",
    "references",
    "status",
    "notes",
)

GENERATED_HEADER = (
    "Generated from controls/controls.json by scripts/sync_checklists.py. Do not edit by hand."
)


class CatalogError(Exception):
    """Raised when the catalog cannot be loaded."""


def find_repo_root(start: Path | None = None) -> Path:
    """Find the directory that holds controls/controls.json."""
    candidates: list[Path] = []
    here = (start or Path.cwd()).resolve()
    candidates.extend([here, *here.parents])
    candidates.append(Path(__file__).resolve().parents[2])
    for candidate in candidates:
        if (candidate / "controls" / "controls.json").is_file():
            return candidate
    raise CatalogError(
        "controls/controls.json not found. Run from a clone of the repository "
        "or pass --catalog PATH."
    )


def load_catalog(path: Path | str) -> dict[str, Any]:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CatalogError(f"catalog not found: {p}") from exc
    except json.JSONDecodeError as exc:
        raise CatalogError(f"catalog is not valid JSON: {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise CatalogError("catalog root must be a JSON object")
    return data


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_catalog(data: dict[str, Any]) -> list[str]:
    """Return a list of schema problems. An empty list means the catalog is valid."""
    errors: list[str] = []
    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    controls = data.get("controls")
    if not isinstance(controls, list) or not controls:
        errors.append("controls must be a non-empty list")
        return errors

    seen: set[str] = set()
    for index, control in enumerate(controls):
        label = f"controls[{index}]"
        if not isinstance(control, dict):
            errors.append(f"{label}: must be an object")
            continue
        cid = control.get("id")
        if _nonempty_str(cid):
            label = str(cid)
        for field in REQUIRED_FIELDS:
            if field not in control:
                errors.append(f"{label}: missing field '{field}'")
        extra = set(control) - set(REQUIRED_FIELDS)
        if extra:
            errors.append(f"{label}: unknown fields {sorted(extra)}")

        if "id" in control:
            match = ID_PATTERN.match(cid) if isinstance(cid, str) else None
            if not match:
                errors.append(f"{label}: id must look like PHY-01")
            elif cid in seen:
                errors.append(f"{label}: duplicate id")
            else:
                seen.add(cid)
                if control.get("domain") != match.group(1):
                    errors.append(f"{label}: id prefix does not match domain")

        domain = control.get("domain")
        if "domain" in control and domain not in DOMAINS:
            errors.append(f"{label}: invalid domain {domain!r}")
        if "severity" in control and control.get("severity") not in SEVERITIES:
            errors.append(f"{label}: invalid severity {control.get('severity')!r}")

        applies = control.get("applies_to")
        if "applies_to" in control:
            if not isinstance(applies, list) or not applies:
                errors.append(f"{label}: applies_to must be a non-empty list")
            else:
                bad = [t for t in applies if t not in TERMINALS]
                if bad:
                    errors.append(f"{label}: invalid terminal types {bad}")
                if len(set(map(str, applies))) != len(applies):
                    errors.append(f"{label}: applies_to has duplicates")
                if domain == "CDM" and "ATM" in applies:
                    errors.append(f"{label}: CDM domain controls cannot apply to ATM")

        for field in STRING_FIELDS:
            if field in control and not _nonempty_str(control[field]):
                errors.append(f"{label}: {field} must be a non-empty string")
        for field in LIST_FIELDS:
            if field not in control:
                continue
            value = control[field]
            if not isinstance(value, list) or not all(_nonempty_str(v) for v in value):
                errors.append(f"{label}: {field} must be a list of non-empty strings")
            elif field == "verification_steps" and len(value) < 2:
                errors.append(f"{label}: verification_steps needs at least 2 steps")
            elif field in ("evidence", "references") and len(value) < 1:
                errors.append(f"{label}: {field} needs at least 1 entry")
    return errors


def get_controls(data: dict[str, Any]) -> list[dict[str, Any]]:
    return list(data["controls"])


def filter_controls(
    controls: list[dict[str, Any]],
    terminal: str = "all",
    domain: str | None = None,
) -> list[dict[str, Any]]:
    """Filter by terminal type (all, atm, cdm, ccdm) and optional domain code."""
    kind = terminal.lower()
    if kind not in EXPORT_TYPES:
        raise ValueError(f"unknown terminal type: {terminal}")
    result = list(controls)
    if kind != "all":
        result = [c for c in result if kind.upper() in c["applies_to"]]
    if domain:
        code = domain.upper()
        if code not in DOMAINS:
            raise ValueError(f"unknown domain: {domain}")
        result = [c for c in result if c["domain"] == code]
    return result


def sort_controls(controls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    order = list(DOMAINS)
    return sorted(controls, key=lambda c: (order.index(c["domain"]), c["id"]))


def csv_safe(value: str) -> str:
    """Neutralise spreadsheet formula injection by prefixing a single quote."""
    if value and value.startswith(CSV_DANGEROUS_PREFIXES):
        return "'" + value
    return value


def render_csv(controls: list[dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for c in sort_controls(controls):
        steps = "\n".join(f"{i}) {s}" for i, s in enumerate(c["verification_steps"], 1))
        row = [
            c["id"],
            c["domain"],
            DOMAINS[c["domain"]],
            "; ".join(c["applies_to"]),
            c["severity"],
            c["title"],
            c["objective"],
            steps,
            "; ".join(c["evidence"]),
            c["pass_criteria"],
            c["remediation"],
            "; ".join(c["references"]),
            "",
            "",
        ]
        writer.writerow([csv_safe(cell) for cell in row])
    return buffer.getvalue()


def render_markdown(
    controls: list[dict[str, Any]],
    title: str,
    detail: bool = False,
    intro: str | None = None,
) -> str:
    ordered = sort_controls(controls)
    lines = [f"# {title}", "", GENERATED_HEADER if intro is None else intro, ""]
    lines.append(f"Controls in this view: {len(ordered)}")
    lines.append("")
    counts = {s: sum(1 for c in ordered if c["severity"] == s) for s in SEVERITIES}
    lines.append("Severity mix: " + ", ".join(f"{s} {n}" for s, n in counts.items()))
    lines.append("")
    for code, name in DOMAINS.items():
        group = [c for c in ordered if c["domain"] == code]
        if not group:
            continue
        lines.append(f"## {code}: {name} ({len(group)})")
        lines.append("")
        for c in group:
            tags = ", ".join(c["applies_to"])
            lines.append(f"- [ ] **{c['id']}** [{c['severity']}] [{tags}] {c['title']}")
            lines.append(f"  - Objective: {c['objective']}")
            if detail:
                lines.append("  - Verify:")
                for i, step in enumerate(c["verification_steps"], 1):
                    lines.append(f"    {i}. {step}")
            lines.append(f"  - Evidence: {'; '.join(c['evidence'])}")
            lines.append(f"  - Pass: {c['pass_criteria']}")
            if detail:
                lines.append(f"  - Remediation: {c['remediation']}")
                lines.append(f"  - References: {'; '.join(c['references'])}")
                lines.append("  - Result: pass / fail / na / untested")
                lines.append("  - Notes:")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def render_json(controls: list[dict[str, Any]]) -> str:
    payload = {"schema_version": SCHEMA_VERSION, "controls": sort_controls(controls)}
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def render_assessment_skeleton(controls: list[dict[str, Any]], terminal: str = "all") -> str:
    """Blank assessment file usable directly as input for the score command."""
    kind = terminal.upper()
    payload = {
        "schema_version": SCHEMA_VERSION,
        "assessment": {
            "name": "",
            "terminal_type": kind if kind in TERMINALS else "",
            "assessor": "",
            "date": "",
            "sample_data": False,
        },
        "results": [
            {"id": c["id"], "status": "untested", "notes": ""} for c in sort_controls(controls)
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def generated_files(data: dict[str, Any]) -> dict[str, str]:
    """Relative path to expected content for every generated checklist file."""
    controls = get_controls(data)
    files: dict[str, str] = {
        "checklists/master-checklist.md": render_markdown(
            controls, "ATM, CDM and CCDM Master Assessment Checklist"
        ),
        "checklists/master-checklist.csv": render_csv(controls),
    }
    for kind in ("atm", "cdm", "ccdm"):
        subset = filter_controls(controls, kind)
        files[f"checklists/by-terminal/{kind}-checklist.md"] = render_markdown(
            subset, f"{kind.upper()} Assessment Checklist"
        )
    return files


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n")


def check_sync(root: Path, data: dict[str, Any]) -> list[str]:
    """Compare committed checklist files against freshly rendered content."""
    problems: list[str] = []
    for rel, expected in generated_files(data).items():
        path = root / rel
        if not path.is_file():
            problems.append(f"{rel}: missing")
            continue
        actual = normalize_newlines(path.read_text(encoding="utf-8"))
        if actual != expected:
            problems.append(f"{rel}: out of sync with controls/controls.json")
    return problems
