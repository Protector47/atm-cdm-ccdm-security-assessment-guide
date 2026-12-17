# Contributing

Thanks for helping improve this guide. Contributions must keep the repository defensive: material that helps an authorised assessor verify and improve a bank's terminal security.

## What to contribute

- New or sharper controls in `controls/controls.json` with concrete verification steps, evidence and pass criteria.
- Corrections to the guides in `docs/`.
- Fixes and tests for the `atm-assess` tool.

## What will not be accepted

- Exploit code, jackpotting malware or scripts, attack payloads.
- Skimming or shimming device build details.
- Lock bypass or break-in methods, or steps to take cash from a terminal.
- Vendor confidential material, real keys, real card data, real customer or bank data.

If a control needs vendor-specific test steps, describe the verification goal and point to the vendor documentation instead.

## Adding or changing a control

1. Edit `controls/controls.json`. Keep the IDs stable. New IDs take the next number in the domain.
2. Required fields: `id`, `domain`, `applies_to`, `title`, `severity`, `objective`, `verification_steps` (at least 2), `evidence`, `pass_criteria`, `remediation`, `references` (high-level standards only).
3. Regenerate the checklists: `python scripts/sync_checklists.py`.
4. Run the checks below.

## Local checks

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check .
pytest -v
python scripts/check_repo.py
atm-assess validate
```

## Style

- Write like an engineer writing for another engineer. Be specific, short and direct.
- Do not use em dashes or en dashes anywhere (code, docs, comments, commit messages). Use hyphens, colons, commas or parentheses. `scripts/check_repo.py` fails the build if one appears.
- No slogans, hype or filler.
- Keep the tool standard library only.
- Mark any example data as sample data.

## Pull requests

Describe what changed and why, list the checks you ran, and link to any public standard you used as a reference.
