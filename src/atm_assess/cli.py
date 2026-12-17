"""Command line interface for atm-assess."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from atm_assess import __version__
from atm_assess.catalog import (
    DOMAINS,
    EXPORT_TYPES,
    CatalogError,
    check_sync,
    filter_controls,
    find_repo_root,
    get_controls,
    load_catalog,
    render_assessment_skeleton,
    render_csv,
    render_markdown,
    validate_catalog,
)
from atm_assess.score import (
    AssessmentError,
    compute_score,
    load_assessment,
    render_score_markdown,
    validate_assessment,
)


def _emit(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {output}", file=sys.stderr)
    else:
        sys.stdout.write(text)


def _catalog_path(args: argparse.Namespace) -> Path:
    if args.catalog:
        return Path(args.catalog)
    return find_repo_root() / "controls" / "controls.json"


def _load_valid(args: argparse.Namespace) -> dict[str, Any]:
    data = load_catalog(_catalog_path(args))
    errors = validate_catalog(data)
    if errors:
        raise CatalogError("catalog is invalid: " + "; ".join(errors[:5]))
    return data


def cmd_validate(args: argparse.Namespace) -> int:
    path = _catalog_path(args)
    data = load_catalog(path)
    errors = validate_catalog(data)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    root = Path(args.root) if args.root else path.resolve().parents[1]
    problems = check_sync(root, data)
    if problems:
        for p in problems:
            print(f"ERROR: {p}", file=sys.stderr)
        print("Run: python scripts/sync_checklists.py", file=sys.stderr)
        return 1
    count = len(get_controls(data))
    print(f"OK: {count} controls valid, generated checklists in sync")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    data = _load_valid(args)
    try:
        controls = filter_controls(get_controls(data), args.type, args.domain)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if not controls:
        print("ERROR: no controls match the filter", file=sys.stderr)
        return 2
    label = args.type.upper() if args.type != "all" else "ATM, CDM and CCDM"
    if args.format == "md":
        text = render_markdown(
            controls, f"{label} Assessment Checklist", detail=True, intro="Blank checklist."
        )
    elif args.format == "csv":
        text = render_csv(controls)
    else:
        text = render_assessment_skeleton(controls, args.type)
    _emit(text, args.output)
    return 0


def cmd_score(args: argparse.Namespace) -> int:
    data = _load_valid(args)
    controls = get_controls(data)
    assessment = load_assessment(args.assessment)
    errors, warnings = validate_assessment(assessment, controls)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 2
    result = compute_score(assessment, controls)
    if args.format == "json":
        text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    else:
        text = render_score_markdown(result)
    _emit(text, args.output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atm-assess",
        description="Offline checklist tooling for ATM, CDM and CCDM security assessments.",
    )
    parser.add_argument("--version", action="version", version=f"atm-assess {__version__}")
    parser.add_argument("--catalog", help="path to controls.json (default: auto-detect)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="validate the catalog and generated checklists")
    p_val.add_argument("--root", help="repository root holding checklists/")
    p_val.set_defaults(func=cmd_validate)

    p_exp = sub.add_parser("export", help="export a blank assessment checklist")
    p_exp.add_argument("--type", choices=EXPORT_TYPES, default="all")
    p_exp.add_argument("--domain", choices=sorted(DOMAINS), help="limit to one domain code")
    p_exp.add_argument("--format", choices=["md", "csv", "json"], default="md")
    p_exp.add_argument("--output", "-o", help="write to a file instead of stdout")
    p_exp.set_defaults(func=cmd_export)

    p_score = sub.add_parser("score", help="score a completed assessment JSON file")
    p_score.add_argument("assessment", help="completed assessment JSON file")
    p_score.add_argument("--format", choices=["json", "md"], default="json")
    p_score.add_argument("--output", "-o", help="write to a file instead of stdout")
    p_score.set_defaults(func=cmd_score)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (CatalogError, AssessmentError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
