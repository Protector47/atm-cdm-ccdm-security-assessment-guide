import json

import pytest

from atm_assess import score as sc
from atm_assess.catalog import filter_controls


def run(assessment, controls):
    errors, warnings = sc.validate_assessment(assessment, controls)
    assert errors == [], errors
    return sc.compute_score(assessment, controls)


def test_all_pass_is_ready(make_assessment, controls):
    result = run(make_assessment("ATM"), controls)
    assert result["readiness_score"] == 100.0
    assert result["rating"] == "Ready"
    assert result["totals"]["fail"] == 0


def test_totals_match_applicable_count(make_assessment, controls):
    result = run(make_assessment("CCDM"), controls)
    assert result["totals"]["total"] == len(filter_controls(controls, "ccdm"))


@pytest.mark.parametrize("terminal", ["ATM", "CDM", "CCDM"])
def test_each_terminal_scores_only_its_controls(make_assessment, controls, terminal):
    result = run(make_assessment(terminal), controls)
    assert result["totals"]["total"] == len(filter_controls(controls, terminal.lower()))
    if terminal != "CCDM":
        assert result["by_domain"]["CDM"]["total"] == (
            0 if terminal == "ATM" else len(filter_controls(controls, "cdm", "CDM"))
        )


def test_failed_critical_forces_not_ready(make_assessment, controls):
    critical = next(c for c in filter_controls(controls, "atm") if c["severity"] == "Critical")
    result = run(make_assessment("ATM", overrides={critical["id"]: "fail"}), controls)
    assert result["rating"] == "Not ready"
    assert result["readiness_score"] > 80
    assert result["failed_controls"][0]["id"] == critical["id"]


def test_untested_critical_is_incomplete(make_assessment, controls):
    critical = next(c for c in filter_controls(controls, "atm") if c["severity"] == "Critical")
    result = run(make_assessment("ATM", overrides={critical["id"]: "untested"}), controls)
    assert result["rating"] == "Incomplete"
    assert critical["id"] in result["untested_critical_or_high"]


def test_all_untested_scores_zero(make_assessment, controls):
    result = run(make_assessment("ATM", default="untested"), controls)
    assert result["readiness_score"] == 0.0
    assert result["coverage_percent"] == 0.0
    assert result["rating"] == "Incomplete"


def test_all_fail_is_not_ready(make_assessment, controls):
    result = run(make_assessment("CDM", default="fail"), controls)
    assert result["rating"] == "Not ready"
    assert result["readiness_score"] == 0.0


def test_all_na_is_not_assessed(make_assessment, controls):
    result = run(make_assessment("ATM", default="na"), controls)
    assert result["rating"] == "Not assessed"
    assert result["readiness_score"] == 0.0


def test_na_is_excluded_from_denominator(make_assessment, controls):
    medium = next(c for c in filter_controls(controls, "atm") if c["severity"] == "Medium")
    result = run(make_assessment("ATM", overrides={medium["id"]: "na"}), controls)
    assert result["readiness_score"] == 100.0
    assert result["totals"]["na"] == 1


def test_weighting_high_fail_costs_more_than_low_fail(make_assessment, controls):
    applicable = filter_controls(controls, "atm")
    high = next(c for c in applicable if c["severity"] == "High")
    low = next(c for c in applicable if c["severity"] == "Low")
    s_high = run(make_assessment("ATM", overrides={high["id"]: "fail"}), controls)
    s_low = run(make_assessment("ATM", overrides={low["id"]: "fail"}), controls)
    assert s_high["readiness_score"] < s_low["readiness_score"]


def test_score_thresholds_conditionally_ready(make_assessment, controls):
    applicable = [c for c in filter_controls(controls, "atm") if c["severity"] == "High"]
    overrides = {c["id"]: "fail" for c in applicable[:10]}
    result = run(make_assessment("ATM", overrides=overrides), controls)
    assert result["rating"] in {"Conditionally ready", "Not ready"}
    assert result["readiness_score"] < 90


def test_counts_by_severity_sum_to_total(make_assessment, controls):
    result = run(make_assessment("CCDM"), controls)
    assert sum(b["total"] for b in result["by_severity"].values()) == result["totals"]["total"]
    assert sum(b["total"] for b in result["by_domain"].values()) == result["totals"]["total"]


def test_missing_results_default_to_untested(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["results"] = assessment["results"][:10]
    result = run(assessment, controls)
    assert result["totals"]["untested"] == result["totals"]["total"] - 10


def test_coverage_percent(make_assessment, controls):
    assessment = make_assessment("ATM")
    n = len(assessment["results"])
    for item in assessment["results"][: n // 2]:
        item["status"] = "untested"
    result = run(assessment, controls)
    assert 45 < result["coverage_percent"] < 55


def test_validate_flags_unknown_id(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["results"].append({"id": "ZZZ-99", "status": "pass"})
    errors, _ = sc.validate_assessment(assessment, controls)
    assert any("unknown control id" in e for e in errors)


def test_validate_flags_bad_status(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["results"][0]["status"] = "maybe"
    errors, _ = sc.validate_assessment(assessment, controls)
    assert any("status must be" in e for e in errors)


def test_validate_flags_duplicate_result(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["results"].append(dict(assessment["results"][0]))
    errors, _ = sc.validate_assessment(assessment, controls)
    assert any("duplicate" in e for e in errors)


def test_validate_requires_terminal_type(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["assessment"]["terminal_type"] = ""
    errors, _ = sc.validate_assessment(assessment, controls)
    assert any("terminal_type" in e for e in errors)


def test_validate_requires_results_list(controls):
    errors, _ = sc.validate_assessment({"assessment": {"terminal_type": "ATM"}}, controls)
    assert any("results must be a list" in e for e in errors)


def test_validate_warns_for_non_applicable_control(make_assessment, controls):
    assessment = make_assessment("ATM")
    cdm_control = next(c for c in controls if c["domain"] == "CDM")
    assessment["results"].append({"id": cdm_control["id"], "status": "pass"})
    errors, warnings = sc.validate_assessment(assessment, controls)
    assert errors == []
    assert any(cdm_control["id"] in w for w in warnings)


def test_non_applicable_result_is_ignored_in_score(make_assessment, controls):
    assessment = make_assessment("ATM")
    cdm_control = next(c for c in controls if c["domain"] == "CDM")
    assessment["results"].append({"id": cdm_control["id"], "status": "fail"})
    result = run(assessment, controls)
    assert result["totals"]["fail"] == 0


def test_validate_rejects_non_string_notes(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["results"][0]["notes"] = 5
    errors, _ = sc.validate_assessment(assessment, controls)
    assert any("notes" in e for e in errors)


def test_load_assessment_errors(tmp_path):
    with pytest.raises(sc.AssessmentError):
        sc.load_assessment(tmp_path / "missing.json")
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")
    with pytest.raises(sc.AssessmentError):
        sc.load_assessment(bad)


def test_markdown_report_sections(make_assessment, controls):
    critical = next(c for c in filter_controls(controls, "ATM") if c["severity"] == "Critical")
    result = run(make_assessment("ATM", overrides={critical["id"]: "fail"}), controls)
    text = sc.render_score_markdown(result)
    for heading in ("# Assessment Summary", "## Totals", "## By domain", "## By severity"):
        assert heading in text
    assert critical["id"] in text
    assert "Not ready" in text


def test_markdown_report_labels_sample_data(make_assessment, controls):
    text = sc.render_score_markdown(run(make_assessment("ATM"), controls))
    assert "SAMPLE DATA" in text


def test_markdown_report_escapes_pipes_and_newlines(make_assessment, controls):
    assessment = make_assessment("ATM")
    assessment["assessment"]["name"] = "a|b\nc"
    text = sc.render_score_markdown(run(assessment, controls))
    assert "a/b c" in text


def test_markdown_report_has_no_dashes(make_assessment, controls):
    text = sc.render_score_markdown(run(make_assessment("CCDM", default="fail"), controls))
    assert "\u2014" not in text and "\u2013" not in text


def test_result_is_json_serialisable(make_assessment, controls):
    json.dumps(run(make_assessment("CDM"), controls))


def test_sample_assessment_scores(root, controls):
    assessment = sc.load_assessment(root / "examples" / "sample-ccdm-assessment.json")
    result = run(assessment, controls)
    assert result["terminal_type"] == "CCDM"
    assert result["totals"]["fail"] == 7
    assert result["rating"] == "Conditionally ready"
