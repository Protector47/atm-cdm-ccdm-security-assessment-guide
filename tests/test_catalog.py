import json
import re

import pytest

from atm_assess import catalog as cat

DOMAIN_MINIMUMS = {
    "PHY": 10,
    "LOG": 12,
    "XFS": 8,
    "CRY": 9,
    "NET": 8,
    "CDM": 10,
    "MON": 8,
    "GOV": 8,
}


def test_catalog_has_at_least_75_controls(controls):
    assert len(controls) >= 75


def test_catalog_validates_clean(catalog_data):
    assert cat.validate_catalog(catalog_data) == []


def test_schema_version(catalog_data):
    assert catalog_data["schema_version"] == cat.SCHEMA_VERSION


def test_ids_unique(controls):
    ids = [c["id"] for c in controls]
    assert len(ids) == len(set(ids))


def test_all_eight_domains_present(controls):
    assert {c["domain"] for c in controls} == set(cat.DOMAINS)


@pytest.mark.parametrize("domain,minimum", DOMAIN_MINIMUMS.items())
def test_domain_minimum_size(controls, domain, minimum):
    assert sum(1 for c in controls if c["domain"] == domain) >= minimum


def test_ids_are_sequential_within_domain(controls):
    for domain in cat.DOMAINS:
        numbers = sorted(int(c["id"][4:]) for c in controls if c["domain"] == domain)
        assert numbers == list(range(1, len(numbers) + 1)), domain


def test_all_severities_used(controls):
    assert {c["severity"] for c in controls} == set(cat.SEVERITIES)


def test_every_terminal_type_has_controls(controls):
    for terminal in cat.TERMINALS:
        assert any(terminal in c["applies_to"] for c in controls)


def test_cdm_domain_never_applies_to_atm(controls):
    for c in controls:
        if c["domain"] == "CDM":
            assert "ATM" not in c["applies_to"], c["id"]


def test_cheque_controls_are_ccdm_only(controls):
    cheque = [c for c in controls if c["domain"] == "CDM" and "cheque" in c["title"].lower()]
    assert cheque
    for c in cheque:
        assert c["applies_to"] == ["CCDM"], c["id"]


@pytest.fixture(params=range(99))
def control(request, controls):
    if request.param >= len(controls):
        pytest.skip("catalog smaller than parametrisation")
    return controls[request.param]


def test_control_id_format_matches_domain(control):
    assert re.fullmatch(r"[A-Z]{3}-\d{2}", control["id"])
    assert control["id"][:3] == control["domain"]


def test_control_has_exactly_the_required_fields(control):
    assert set(control) == set(cat.REQUIRED_FIELDS)


def test_control_text_fields_are_meaningful(control):
    for field in cat.STRING_FIELDS:
        assert len(control[field].strip()) >= 10, (control["id"], field)


def test_control_has_practical_verification_steps(control):
    steps = control["verification_steps"]
    assert len(steps) >= 2
    assert all(len(s) >= 25 for s in steps)


def test_control_lists_evidence_and_references(control):
    assert control["evidence"]
    assert control["references"]


def test_control_applies_to_is_valid_subset(control):
    assert control["applies_to"]
    assert set(control["applies_to"]) <= set(cat.TERMINALS)
    assert len(control["applies_to"]) == len(set(control["applies_to"]))


def test_control_text_has_no_dashes(control):
    blob = json.dumps(control, ensure_ascii=False)
    assert "\u2014" not in blob and "\u2013" not in blob


def test_control_avoids_offensive_content(control):
    blob = json.dumps(control).lower()
    for word in ("payload", "shellcode", "exploit code", "bypass the safe", "lockpick"):
        assert word not in blob, (control["id"], word)


def test_validate_rejects_duplicate_id(fresh_catalog):
    fresh_catalog["controls"][1]["id"] = fresh_catalog["controls"][0]["id"]
    assert any("duplicate" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_bad_domain(fresh_catalog):
    fresh_catalog["controls"][0]["domain"] = "ZZZ"
    assert any("invalid domain" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_prefix_mismatch(fresh_catalog):
    fresh_catalog["controls"][0]["domain"] = "LOG"
    assert any("prefix" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_bad_severity(fresh_catalog):
    fresh_catalog["controls"][0]["severity"] = "Severe"
    assert any("severity" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_bad_terminal(fresh_catalog):
    fresh_catalog["controls"][0]["applies_to"] = ["ATM", "KIOSK"]
    assert any("invalid terminal" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_empty_applies_to(fresh_catalog):
    fresh_catalog["controls"][0]["applies_to"] = []
    assert any("applies_to" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_missing_field(fresh_catalog):
    del fresh_catalog["controls"][0]["remediation"]
    assert any("missing field 'remediation'" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_unknown_field(fresh_catalog):
    fresh_catalog["controls"][0]["extra"] = "x"
    assert any("unknown fields" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_single_verification_step(fresh_catalog):
    fresh_catalog["controls"][0]["verification_steps"] = ["only one"]
    assert any("at least 2" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_cdm_domain_on_atm(fresh_catalog):
    target = next(c for c in fresh_catalog["controls"] if c["domain"] == "CDM")
    target["applies_to"] = ["ATM", "CDM"]
    assert any("cannot apply to ATM" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_empty_controls(fresh_catalog):
    fresh_catalog["controls"] = []
    assert cat.validate_catalog(fresh_catalog)


def test_validate_rejects_wrong_schema_version(fresh_catalog):
    fresh_catalog["schema_version"] = 99
    assert any("schema_version" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_non_object_control(fresh_catalog):
    fresh_catalog["controls"][0] = "nope"
    assert any("must be an object" in e for e in cat.validate_catalog(fresh_catalog))


def test_validate_rejects_blank_string(fresh_catalog):
    fresh_catalog["controls"][0]["title"] = "   "
    assert any("title" in e for e in cat.validate_catalog(fresh_catalog))


def test_filter_all_returns_everything(controls):
    assert len(cat.filter_controls(controls, "all")) == len(controls)


@pytest.mark.parametrize("kind", ["atm", "cdm", "ccdm"])
def test_filter_by_terminal(controls, kind):
    subset = cat.filter_controls(controls, kind)
    assert subset
    assert all(kind.upper() in c["applies_to"] for c in subset)


def test_filter_atm_has_no_cdm_domain(controls):
    assert not [c for c in cat.filter_controls(controls, "atm") if c["domain"] == "CDM"]


def test_filter_ccdm_is_superset_of_cdm(controls):
    cdm = {c["id"] for c in cat.filter_controls(controls, "cdm")}
    ccdm = {c["id"] for c in cat.filter_controls(controls, "ccdm")}
    assert cdm <= ccdm
    assert ccdm - cdm


def test_filter_by_domain(controls):
    subset = cat.filter_controls(controls, "all", "phy")
    assert subset and all(c["domain"] == "PHY" for c in subset)


def test_filter_combined(controls):
    subset = cat.filter_controls(controls, "cdm", "CDM")
    assert subset and all("CDM" in c["applies_to"] and c["domain"] == "CDM" for c in subset)


def test_filter_unknown_terminal_raises(controls):
    with pytest.raises(ValueError):
        cat.filter_controls(controls, "pos")


def test_filter_unknown_domain_raises(controls):
    with pytest.raises(ValueError):
        cat.filter_controls(controls, "all", "ZZZ")


def test_sort_controls_orders_by_domain_then_id(controls):
    ordered = cat.sort_controls(list(reversed(controls)))
    keys = [(list(cat.DOMAINS).index(c["domain"]), c["id"]) for c in ordered]
    assert keys == sorted(keys)


def test_load_catalog_missing_file(tmp_path):
    with pytest.raises(cat.CatalogError):
        cat.load_catalog(tmp_path / "nope.json")


def test_load_catalog_invalid_json(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    with pytest.raises(cat.CatalogError):
        cat.load_catalog(bad)


def test_load_catalog_non_object(tmp_path):
    bad = tmp_path / "list.json"
    bad.write_text("[]", encoding="utf-8")
    with pytest.raises(cat.CatalogError):
        cat.load_catalog(bad)


def test_find_repo_root_from_subdirectory(root):
    assert cat.find_repo_root(root / "docs") == root


def test_render_markdown_has_checkbox_per_control(controls):
    text = cat.render_markdown(controls, "T")
    assert text.count("- [ ] **") == len(controls)


def test_render_markdown_contains_terminal_tags(controls):
    text = cat.render_markdown(controls, "T")
    assert "[ATM, CDM, CCDM]" in text and "[CCDM]" in text


def test_render_markdown_detail_adds_steps_and_remediation(controls):
    short = cat.render_markdown(controls[:3], "T")
    full = cat.render_markdown(controls[:3], "T", detail=True)
    assert "Verify:" not in short and "Verify:" in full
    assert "Remediation:" in full


def test_render_json_roundtrip(controls):
    data = json.loads(cat.render_json(controls))
    assert len(data["controls"]) == len(controls)


def test_skeleton_defaults_to_untested(controls):
    data = json.loads(cat.render_assessment_skeleton(controls, "ccdm"))
    assert data["assessment"]["terminal_type"] == "CCDM"
    assert {r["status"] for r in data["results"]} == {"untested"}


def test_skeleton_for_all_leaves_terminal_blank(controls):
    data = json.loads(cat.render_assessment_skeleton(controls, "all"))
    assert data["assessment"]["terminal_type"] == ""
