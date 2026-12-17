import re

import pytest


def test_all_repo_checks_pass(check_repo, root):
    results = check_repo.run_all(root)
    failures = {name: p for name, p in results.items() if p}
    assert failures == {}


def test_no_em_or_en_dashes_anywhere(check_repo, root):
    assert check_repo.check_dashes(root) == []


def test_dash_check_catches_em_dash(check_repo, tmp_path):
    (tmp_path / "a.md").write_text("bad " + chr(0x2014) + " dash\n", encoding="utf-8")
    assert check_repo.check_dashes(tmp_path)


def test_dash_check_catches_en_dash(check_repo, tmp_path):
    (tmp_path / "a.py").write_text("# 1" + chr(0x2013) + "2\n", encoding="utf-8")
    assert check_repo.check_dashes(tmp_path)


def test_dash_check_allows_hyphen_and_middle_dot(check_repo, tmp_path):
    (tmp_path / "a.md").write_text("ok - fine \u00b7 fine\n", encoding="utf-8")
    assert check_repo.check_dashes(tmp_path) == []


def test_link_check_finds_broken_link(check_repo, tmp_path):
    (tmp_path / "a.md").write_text("[x](missing.md)\n", encoding="utf-8")
    assert any("broken link" in p for p in check_repo.check_links(tmp_path))


def test_link_check_finds_missing_anchor(check_repo, tmp_path):
    (tmp_path / "b.md").write_text("# Real heading\n", encoding="utf-8")
    (tmp_path / "a.md").write_text("[x](b.md#nope)\n", encoding="utf-8")
    assert any("missing anchor" in p for p in check_repo.check_links(tmp_path))


def test_link_check_accepts_valid_anchor_and_external(check_repo, tmp_path):
    (tmp_path / "b.md").write_text("# Real heading\n", encoding="utf-8")
    (tmp_path / "a.md").write_text(
        "[x](b.md#real-heading) [y](https://example.com/x) [z](#top)\n# Top\n", encoding="utf-8"
    )
    assert check_repo.check_links(tmp_path) == []


def test_link_check_ignores_code_blocks(check_repo, tmp_path):
    (tmp_path / "a.md").write_text(
        "```\n[x](nothing.md)\n```\nand `[y](none.md)`\n".replace("`", chr(96)), encoding="utf-8"
    )
    assert check_repo.check_links(tmp_path) == []


def test_github_slug(check_repo):
    assert (
        check_repo.github_slug("1. Fascia and enclosure (PHY-01)")
        == "1-fascia-and-enclosure-phy-01"
    )


def test_readme_footer_exact(root):
    text = (root / "README.md").read_text(encoding="utf-8")
    footer = "Maintained by [Protector47](https://github.com/Protector47) \u00b7 https://www.protector47.com/"
    assert text.rstrip().endswith(footer)


def test_readme_references_banner_at_top(root):
    text = (root / "README.md").read_text(encoding="utf-8")
    assert text.index("assets/banner.svg") < 200


def test_banner_is_valid_svg(root):
    import xml.etree.ElementTree as ET

    tree = ET.parse(root / "assets" / "banner.svg")
    assert tree.getroot().tag.endswith("svg")


def test_license_is_mit_with_owner(root):
    text = (root / "LICENSE").read_text(encoding="utf-8")
    assert text.startswith("MIT License")
    assert "Copyright (c) 2026 Protector47" in text


@pytest.mark.parametrize(
    "name",
    ["CONTRIBUTING.md", "SECURITY.md", ".gitignore", ".github/workflows/ci.yml", "pyproject.toml"],
)
def test_required_support_files_exist(root, name):
    assert (root / name).is_file()


def test_nine_guides_exist(root):
    guides = sorted((root / "docs").glob("0*.md"))
    assert [g.name[:2] for g in guides] == [f"0{i}" for i in range(1, 10)]


@pytest.mark.parametrize("number", range(1, 10))
def test_each_guide_is_substantial(root, number):
    guide = next((root / "docs").glob(f"0{number}-*.md"))
    text = guide.read_text(encoding="utf-8")
    assert len(text.split()) > 500
    assert text.startswith("# ")


def test_guides_only_reference_real_control_ids(root, controls):
    known = {c["id"] for c in controls}
    pattern = re.compile(r"\b(?:PHY|LOG|XFS|CRY|NET|CDM|MON|GOV)-\d{2}\b")
    for path in list((root / "docs").glob("*.md")) + [root / "README.md"]:
        for match in pattern.findall(path.read_text(encoding="utf-8")):
            assert match in known, (path.name, match)


def test_every_domain_guide_mentions_its_controls(root, controls):
    mapping = {
        "PHY": "02",
        "LOG": "03",
        "XFS": "04",
        "CRY": "05",
        "NET": "06",
        "CDM": "07",
        "MON": "08",
    }
    for domain, number in mapping.items():
        text = next((root / "docs").glob(f"{number}-*.md")).read_text(encoding="utf-8")
        ids = [c["id"] for c in controls if c["domain"] == domain]
        mentioned = [i for i in ids if i in text]
        assert len(mentioned) >= len(ids) * 0.6, (domain, len(mentioned), len(ids))


def test_templates_exist_and_are_non_trivial(root):
    for name in (
        "roe-authorization-template",
        "pre-assessment-questionnaire",
        "finding-report-template",
    ):
        assert len((root / "templates" / f"{name}.md").read_text(encoding="utf-8")) > 800


def test_sample_data_is_labelled(root):
    report = (root / "examples" / "sample-ccdm-report.md").read_text(encoding="utf-8")
    assert "SAMPLE DATA" in report
    assert "SAMPLE" in (root / "examples" / "sample-ccdm-assessment.json").read_text(
        encoding="utf-8"
    )


def test_ci_workflow_runs_the_real_checks(root):
    text = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    for needle in ("pytest", "ruff check", "scripts/check_repo.py", "atm-assess validate"):
        assert needle in text


def test_ci_actions_are_pinned_to_commit_shas(root):
    text = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    for line in text.splitlines():
        if "uses:" in line:
            assert re.search(r"@[0-9a-f]{40}\b", line), line


def test_gitignore_excludes_assessment_data(root):
    text = (root / ".gitignore").read_text(encoding="utf-8")
    assert "assessments/" in text and "evidence/" in text


def test_docs_do_not_contain_attack_recipes(root):
    banned = [
        "jackpotting malware",
        "shellcode",
        "skimmer build",
        "lockpicking guide",
        "cash-out script",
    ]
    for path in (root / "docs").glob("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        for phrase in banned:
            assert phrase not in text, (path.name, phrase)


def test_no_ai_marketing_phrases(root):
    banned = [
        "cutting-edge",
        "game-changing",
        "revolutionary",
        "seamless",
        "unleash",
        "supercharge",
    ]
    for path in list((root / "docs").glob("*.md")) + [root / "README.md"]:
        text = path.read_text(encoding="utf-8").lower()
        for phrase in banned:
            assert phrase not in text, (path.name, phrase)
