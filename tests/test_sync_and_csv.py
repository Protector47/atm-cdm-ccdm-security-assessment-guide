import csv
import io

import pytest

from atm_assess import catalog as cat


def test_generated_files_include_master_and_terminal_views(catalog_data):
    files = cat.generated_files(catalog_data)
    assert set(files) == {
        "checklists/master-checklist.md",
        "checklists/master-checklist.csv",
        "checklists/by-terminal/atm-checklist.md",
        "checklists/by-terminal/cdm-checklist.md",
        "checklists/by-terminal/ccdm-checklist.md",
    }


def test_committed_checklists_are_in_sync(root, catalog_data):
    assert cat.check_sync(root, catalog_data) == []


def test_committed_md_matches_render_exactly(root, catalog_data):
    expected = cat.generated_files(catalog_data)["checklists/master-checklist.md"]
    actual = (root / "checklists" / "master-checklist.md").read_text(encoding="utf-8")
    assert actual == expected


def test_sync_detects_modified_markdown(tmp_path, catalog_data):
    for rel, text in cat.generated_files(catalog_data).items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    assert cat.check_sync(tmp_path, catalog_data) == []
    md = tmp_path / "checklists" / "master-checklist.md"
    md.write_text(md.read_text(encoding="utf-8") + "\nextra line\n", encoding="utf-8")
    problems = cat.check_sync(tmp_path, catalog_data)
    assert any("master-checklist.md" in p for p in problems)


def test_sync_detects_missing_csv(tmp_path, catalog_data):
    problems = cat.check_sync(tmp_path, catalog_data)
    assert any("master-checklist.csv: missing" in p for p in problems)


def test_sync_ignores_crlf_line_endings(tmp_path, catalog_data):
    for rel, text in cat.generated_files(catalog_data).items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
    assert cat.check_sync(tmp_path, catalog_data) == []


def test_sync_detects_catalog_change(root, catalog_data, fresh_catalog):
    fresh_catalog["controls"][0]["title"] = "Changed title for drift test"
    problems = cat.check_sync(root, fresh_catalog)
    assert problems


def test_csv_has_header_and_one_row_per_control(controls):
    rows = list(csv.reader(io.StringIO(cat.render_csv(controls))))
    assert tuple(rows[0]) == cat.CSV_COLUMNS
    assert len(rows) == len(controls) + 1


def test_committed_csv_parses(root, controls):
    with open(root / "checklists" / "master-checklist.csv", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == len(controls)
    assert {r["id"] for r in rows} == {c["id"] for c in controls}


def test_csv_status_and_notes_columns_are_blank(controls):
    rows = list(csv.DictReader(io.StringIO(cat.render_csv(controls))))
    assert all(r["status"] == "" and r["notes"] == "" for r in rows)


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "\t", "\r"])
def test_csv_safe_prefixes_dangerous_cells(prefix):
    assert cat.csv_safe(prefix + "cmd").startswith("'" + prefix)


@pytest.mark.parametrize("value", ["", "plain", "a=b", "1+1", "name@example"])
def test_csv_safe_leaves_safe_cells(value):
    assert cat.csv_safe(value) == value


def test_csv_render_neutralises_formula_in_title(controls):
    hostile = [dict(controls[0], title='=HYPERLINK("http://x","y")')]
    row = list(csv.DictReader(io.StringIO(cat.render_csv(hostile))))[0]
    assert row["title"].startswith("'=")


def test_csv_render_neutralises_all_text_columns(controls):
    base = dict(controls[0])
    for field in ("objective", "pass_criteria", "remediation"):
        hostile = [dict(base, **{field: "+SUM(1,1)"})]
        row = list(csv.DictReader(io.StringIO(cat.render_csv(hostile))))[0]
        assert row[field].startswith("'+"), field


def test_committed_csv_has_no_unquoted_formula_cells(root):
    with open(root / "checklists" / "master-checklist.csv", newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            for cell in row:
                assert not cell.startswith(cat.CSV_DANGEROUS_PREFIXES), cell[:30]


def test_csv_uses_unix_line_endings(controls):
    assert "\r" not in cat.render_csv(controls)


@pytest.mark.parametrize("kind", ["atm", "cdm", "ccdm"])
def test_by_terminal_view_lists_only_matching_controls(root, controls, kind):
    text = (root / "checklists" / "by-terminal" / f"{kind}-checklist.md").read_text(
        encoding="utf-8"
    )
    expected = cat.filter_controls(controls, kind)
    assert text.count("- [ ] **") == len(expected)
    for c in cat.filter_controls(controls, "all"):
        marker = f"**{c['id']}**"
        assert (marker in text) == (kind.upper() in c["applies_to"])
