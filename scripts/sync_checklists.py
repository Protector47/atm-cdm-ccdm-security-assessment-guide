#!/usr/bin/env python3
"""Regenerate checklists/ from controls/controls.json."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from atm_assess.catalog import generated_files, load_catalog, validate_catalog  # noqa: E402


def main() -> int:
    data = load_catalog(ROOT / "controls" / "controls.json")
    errors = validate_catalog(data)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    for rel, content in generated_files(data).items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
