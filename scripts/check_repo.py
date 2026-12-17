#!/usr/bin/env python3
"""Repository consistency checks used locally and in CI.

Checks: banned dash characters, internal markdown links and anchors, controls.json
schema, generated checklist sync, sample assessment and report, required files,
README footer.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from atm_assess import score as score_mod  # noqa: E402
from atm_assess.catalog import (  # noqa: E402
    check_sync,
    get_controls,
    load_catalog,
    validate_catalog,
)

EM_DASH = chr(0x2014)
EN_DASH = chr(0x2013)
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache"}
FOOTER = "Maintained by [Protector47](https://github.com/Protector47) \u00b7 https://www.protector47.com/"
REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "SECURITY.md",
    ".gitignore",
    "pyproject.toml",
    "assets/banner.svg",
    ".github/workflows/ci.yml",
    "controls/controls.json",
    "checklists/master-checklist.md",
    "checklists/master-checklist.csv",
    "templates/roe-authorization-template.md",
    "templates/pre-assessment-questionnaire.md",
    "templates/finding-report-template.md",
    "examples/sample-ccdm-assessment.json",
    "examples/sample-ccdm-report.md",
    *[
        f"docs/{name}.md"
        for name in (
            "01-engagement-scoping-and-roe",
            "02-physical-and-hardware-controls",
            "03-os-kiosk-and-logical-controls",
            "04-xfs-middleware-and-peripheral-security",
            "05-cryptography-epp-and-pin-security",
            "06-network-and-host-communications",
            "07-cdm-and-ccdm-specific-assessments",
            "08-logging-monitoring-and-incident-response",
            "09-reporting-remediation-and-compliance",
        )
    ],
]
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^(\x60{3}|~{3}).*?^\1", re.S | re.M)
INLINE_CODE_RE = re.compile(r"\x60[^\x60\n]*\x60")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$", re.M)


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(
            part in SKIP_DIRS or part.endswith(".egg-info") for part in path.relative_to(root).parts
        ):
            continue
        yield path


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def check_dashes(root: Path) -> list[str]:
    problems = []
    for path in iter_files(root):
        text = read_text(path)
        if text is None:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            if EM_DASH in line or EN_DASH in line:
                problems.append(f"{path.relative_to(root)}:{lineno}: em or en dash found")
    return problems


def github_slug(heading: str) -> str:
    text = INLINE_CODE_RE.sub(lambda m: m.group(0).strip("\x60"), heading).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors_of(text: str) -> set[str]:
    text = FENCE_RE.sub("", text)
    seen: dict[str, int] = {}
    anchors = set()
    for match in HEADING_RE.finditer(text):
        slug = github_slug(match.group(1))
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def check_links(root: Path) -> list[str]:
    problems = []
    for path in iter_files(root):
        if path.suffix.lower() != ".md":
            continue
        text = read_text(path)
        if text is None:
            continue
        stripped = INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))
        for match in LINK_RE.finditer(stripped):
            target = match.group(1)
            if re.match(r"^[a-z][a-z0-9+.\-]*:", target, re.I):
                continue
            file_part, _, anchor = target.partition("#")
            dest = path if not file_part else (path.parent / file_part).resolve()
            rel = path.relative_to(root)
            if not dest.exists():
                problems.append(f"{rel}: broken link {target}")
                continue
            if anchor and dest.suffix.lower() == ".md":
                dest_text = read_text(dest) or ""
                if anchor.lower() not in anchors_of(dest_text):
                    problems.append(f"{rel}: missing anchor {target}")
    return problems


def check_required(root: Path) -> list[str]:
    return [f"missing required file: {rel}" for rel in REQUIRED_FILES if not (root / rel).is_file()]


def check_catalog(root: Path) -> list[str]:
    try:
        data = load_catalog(root / "controls" / "controls.json")
    except Exception as exc:
        return [f"controls.json: {exc}"]
    problems = validate_catalog(data)
    if problems:
        return [f"controls.json: {p}" for p in problems]
    return check_sync(root, data)


def check_example(root: Path) -> list[str]:
    problems = []
    try:
        data = load_catalog(root / "controls" / "controls.json")
        controls = get_controls(data)
        assessment = score_mod.load_assessment(root / "examples" / "sample-ccdm-assessment.json")
    except Exception as exc:
        return [f"example: {exc}"]
    errors, _ = score_mod.validate_assessment(assessment, controls)
    problems.extend(f"example assessment: {e}" for e in errors)
    if errors:
        return problems
    if not assessment["assessment"].get("sample_data"):
        problems.append("example assessment must set sample_data to true")
    expected = score_mod.render_score_markdown(score_mod.compute_score(assessment, controls))
    report = (root / "examples" / "sample-ccdm-report.md").read_text(encoding="utf-8")
    if report.replace("\r\n", "\n") != expected:
        problems.append(
            "examples/sample-ccdm-report.md is out of date, regenerate with atm-assess score"
        )
    return problems


def check_readme(root: Path) -> list[str]:
    path = root / "README.md"
    if not path.is_file():
        return ["README.md missing"]
    text = path.read_text(encoding="utf-8")
    problems = []
    if FOOTER not in text:
        problems.append("README.md footer is missing or altered")
    if "assets/banner.svg" not in text:
        problems.append("README.md does not reference assets/banner.svg")
    return problems


CHECKS = [
    ("required files", check_required),
    ("dash characters", check_dashes),
    ("internal links", check_links),
    ("controls schema and checklist sync", check_catalog),
    ("sample assessment and report", check_example),
    ("README footer and banner", check_readme),
]


def run_all(root: Path = ROOT) -> dict[str, list[str]]:
    return {name: fn(root) for name, fn in CHECKS}


def main() -> int:
    results = run_all()
    failed = False
    for name, problems in results.items():
        if problems:
            failed = True
            print(f"FAIL {name}")
            for p in problems:
                print(f"  {p}")
        else:
            print(f"ok   {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
