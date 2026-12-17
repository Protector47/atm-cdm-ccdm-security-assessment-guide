import csv
import io
import json
import subprocess
import sys

import pytest

from atm_assess.cli import main


def run_cli(args, capsys):
    code = main(args)
    out = capsys.readouterr()
    return code, out.out, out.err


def test_version_flag(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert "atm-assess" in capsys.readouterr().out


def test_no_command_is_usage_error(capsys):
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2


def test_validate_ok(capsys, root):
    code, out, _ = run_cli(
        ["--catalog", str(root / "controls" / "controls.json"), "validate"], capsys
    )
    assert code == 0
    assert "OK:" in out


def test_validate_autodetects_catalog(capsys, monkeypatch, root):
    monkeypatch.chdir(root)
    code, out, _ = run_cli(["validate"], capsys)
    assert code == 0 and "controls valid" in out


def test_validate_fails_on_schema_error(capsys, tmp_path, fresh_catalog):
    fresh_catalog["controls"][0]["severity"] = "Bogus"
    path = tmp_path / "controls" / "controls.json"
    path.parent.mkdir()
    path.write_text(json.dumps(fresh_catalog), encoding="utf-8")
    code, _, err = run_cli(["--catalog", str(path), "validate"], capsys)
    assert code == 1 and "severity" in err


def test_validate_fails_when_checklists_missing(capsys, tmp_path, catalog_data):
    path = tmp_path / "controls" / "controls.json"
    path.parent.mkdir()
    path.write_text(json.dumps(catalog_data), encoding="utf-8")
    code, _, err = run_cli(["--catalog", str(path), "validate"], capsys)
    assert code == 1 and "missing" in err and "sync_checklists" in err


def test_validate_fails_when_checklist_drifts(capsys, tmp_path, root):
    import shutil

    shutil.copytree(root / "controls", tmp_path / "controls")
    shutil.copytree(root / "checklists", tmp_path / "checklists")
    md = tmp_path / "checklists" / "master-checklist.md"
    md.write_text(md.read_text(encoding="utf-8").replace("Pass:", "Passes:", 1), encoding="utf-8")
    code, _, err = run_cli(
        ["--catalog", str(tmp_path / "controls" / "controls.json"), "validate"], capsys
    )
    assert code == 1 and "out of sync" in err


def test_missing_catalog_is_exit_2(capsys, tmp_path):
    code, _, err = run_cli(["--catalog", str(tmp_path / "none.json"), "validate"], capsys)
    assert code == 2
    assert "ERROR" in err


@pytest.mark.parametrize("kind", ["all", "atm", "cdm", "ccdm"])
@pytest.mark.parametrize("fmt", ["md", "csv", "json"])
def test_export_all_type_format_combinations(capsys, kind, fmt, controls):
    from atm_assess.catalog import filter_controls

    code, out, _ = run_cli(["export", "--type", kind, "--format", fmt], capsys)
    assert code == 0 and out
    expected = len(filter_controls(controls, kind))
    if fmt == "md":
        assert out.count("- [ ] **") == expected
    elif fmt == "csv":
        assert len(list(csv.DictReader(io.StringIO(out)))) == expected
    else:
        assert len(json.loads(out)["results"]) == expected


def test_export_domain_filter(capsys):
    code, out, _ = run_cli(
        ["export", "--type", "ccdm", "--domain", "CDM", "--format", "csv"], capsys
    )
    rows = list(csv.DictReader(io.StringIO(out)))
    assert code == 0 and rows and {r["domain"] for r in rows} == {"CDM"}


def test_export_atm_cdm_domain_is_empty_error(capsys):
    code, _, err = run_cli(["export", "--type", "atm", "--domain", "CDM"], capsys)
    assert code == 2 and "no controls" in err


def test_export_invalid_domain_rejected(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["export", "--domain", "ZZZ"])
    assert exc.value.code == 2


def test_export_invalid_type_rejected():
    with pytest.raises(SystemExit) as exc:
        main(["export", "--type", "pos"])
    assert exc.value.code == 2


def test_export_writes_file(capsys, tmp_path):
    target = tmp_path / "out.md"
    code, _, err = run_cli(["export", "--type", "atm", "-o", str(target)], capsys)
    assert code == 0 and target.read_text(encoding="utf-8").startswith("# ATM")
    assert "wrote" in err


def test_export_md_is_detailed_blank_checklist(capsys):
    _, out, _ = run_cli(["export", "--type", "cdm", "--domain", "PHY"], capsys)
    assert "Verify:" in out and "Result: pass / fail / na / untested" in out


def test_export_json_feeds_score(capsys, tmp_path):
    target = tmp_path / "blank.json"
    run_cli(["export", "--type", "atm", "--format", "json", "-o", str(target)], capsys)
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["assessment"]["terminal_type"] == "ATM"
    code, out, _ = run_cli(["score", str(target)], capsys)
    result = json.loads(out)
    assert code == 0 and result["readiness_score"] == 0.0 and result["rating"] == "Incomplete"


def test_export_json_all_needs_terminal_type_before_score(capsys, tmp_path):
    target = tmp_path / "all.json"
    run_cli(["export", "--type", "all", "--format", "json", "-o", str(target)], capsys)
    code, _, err = run_cli(["score", str(target)], capsys)
    assert code == 2 and "terminal_type" in err


def test_score_json_output(capsys, root):
    code, out, _ = run_cli(
        ["score", str(root / "examples" / "sample-ccdm-assessment.json")], capsys
    )
    data = json.loads(out)
    assert code == 0
    assert set(data) >= {"totals", "by_domain", "by_severity", "readiness_score", "rating"}


def test_score_markdown_matches_committed_report(capsys, root):
    code, out, _ = run_cli(
        ["score", str(root / "examples" / "sample-ccdm-assessment.json"), "--format", "md"], capsys
    )
    assert code == 0
    assert out == (root / "examples" / "sample-ccdm-report.md").read_text(encoding="utf-8")


def test_score_output_file(capsys, root, tmp_path):
    target = tmp_path / "summary.md"
    code, _, _ = run_cli(
        [
            "score",
            str(root / "examples" / "sample-ccdm-assessment.json"),
            "--format",
            "md",
            "-o",
            str(target),
        ],
        capsys,
    )
    assert code == 0 and "Assessment Summary" in target.read_text(encoding="utf-8")


def test_score_rejects_bad_assessment(capsys, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps(
            {"assessment": {"terminal_type": "ATM"}, "results": [{"id": "X", "status": "pass"}]}
        )
    )
    code, _, err = run_cli(["score", str(bad)], capsys)
    assert code == 2 and "unknown control id" in err


def test_score_missing_file(capsys, tmp_path):
    code, _, err = run_cli(["score", str(tmp_path / "none.json")], capsys)
    assert code == 2 and "not found" in err


def test_score_warns_about_non_applicable(capsys, make_assessment, controls, tmp_path):
    assessment = make_assessment("ATM")
    cdm_control = next(c for c in controls if c["domain"] == "CDM")
    assessment["results"].append({"id": cdm_control["id"], "status": "pass"})
    path = tmp_path / "a.json"
    path.write_text(json.dumps(assessment), encoding="utf-8")
    code, _, err = run_cli(["score", str(path)], capsys)
    assert code == 0 and "WARNING" in err


def test_module_entrypoint_runs(root):
    proc = subprocess.run(
        [sys.executable, "-m", "atm_assess", "export", "--type", "atm", "--format", "csv"],
        capture_output=True,
        text=True,
        cwd=root,
        env={"PYTHONPATH": str(root / "src"), "PATH": ""},
    )
    assert proc.returncode == 0
    assert proc.stdout.startswith("id,domain")


def test_tool_has_no_runtime_dependencies(root):
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "dependencies = []" in text
