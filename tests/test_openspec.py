"""Checks of the OpenSpec capabilities, without Node and without network.

The pinned OpenSpec CLI validates the format (`just spec-validate`). These
tests check the rules of this repository on top of it: IDs, scenarios, Tests
lines, the baseline change, the skills and the pinned tool.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "openspec" / "specs"
CHANGES = ROOT / "openspec" / "changes"
ARCHIVE = CHANGES / "archive"

CAPABILITIES = {
    "fetch-snapshot": 1,
    "channel-model": 2,
    "own-lists": 3,
    "radio-profiles": 4,
    "render-qdmr": 5,
    "render-chirp": 6,
    "render-ft5d": 7,
    "render-jayt": 8,
    "render-hytera": 9,
    "verify-gate": 10,
    "change-report": 11,
    "publish-applied": 12,
    "data-root": 13,
    "dmr-contacts": 14,
}

REQ_HEADER = re.compile(r"^### Requirement: (?P<title>.*)$")
ID_IN_TITLE = re.compile(r"^R(?P<n>[0-9]+)\.(?P<m>[0-9]+)\s+\S")
SCENARIO = re.compile(r"^#### Scenario: \S")
TESTS_LINE = re.compile(r"^Tests: (?P<files>.+)$")


def parse(spec: Path) -> list[dict[str, object]]:
    """The requirements of one spec.md: title, body lines, scenarios."""
    requirements: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    scenario: list[str] | None = None
    for line in spec.read_text(encoding="utf-8").splitlines():
        header = REQ_HEADER.match(line)
        if header:
            current = {"title": header["title"], "body": [], "scenarios": []}
            requirements.append(current)
            scenario = None
        elif current is None:
            continue
        elif SCENARIO.match(line):
            scenario = []
            scenarios = current["scenarios"]
            assert isinstance(scenarios, list)
            scenarios.append(scenario)
        elif line.startswith("## "):
            current = None
            scenario = None
        elif scenario is not None:
            scenario.append(line)
        else:
            body = current["body"]
            assert isinstance(body, list)
            body.append(line)
    return requirements


def all_requirements() -> list[tuple[str, dict[str, object]]]:
    found = []
    for name in CAPABILITIES:
        for requirement in parse(SPECS / name / "spec.md"):
            found.append((name, requirement))
    return found


def test_there_is_one_spec_per_capability_and_nothing_else() -> None:
    names = sorted(p.name for p in SPECS.iterdir() if p.is_dir())
    assert names == sorted(CAPABILITIES)
    for name in CAPABILITIES:
        assert (SPECS / name / "spec.md").is_file()


@pytest.mark.parametrize("name", sorted(CAPABILITIES))
def test_the_purpose_describes_the_capability(name: str) -> None:
    text = (SPECS / name / "spec.md").read_text(encoding="utf-8")
    match = re.search(r"^## Purpose\n(?P<purpose>.*?)^## ", text, re.S | re.M)
    assert match, f"{name}: no Purpose section"
    purpose = match["purpose"].strip()
    assert len(purpose) > 40, f"{name}: Purpose is too short"
    assert not re.search(r"TBD|TODO|placeholder|archive", purpose, re.I), name


def test_every_title_has_an_id_of_its_capability() -> None:
    for name, requirement in all_requirements():
        title = str(requirement["title"])
        match = ID_IN_TITLE.match(title)
        assert match, f"{name}: no ID in the title: {title!r}"
        assert int(match["n"]) == CAPABILITIES[name], f"{name}: wrong ID in {title!r}"


def test_the_ids_are_unique_and_every_old_requirement_has_one() -> None:
    ids: list[str] = []
    for _, requirement in all_requirements():
        match = ID_IN_TITLE.match(str(requirement["title"]))
        assert match
        ids.append(f"R{match['n']}.{match['m']}")
    assert len(ids) == len(set(ids)), "an ID is used twice"
    for number in CAPABILITIES.values():
        assert any(i.startswith(f"R{number}.") for i in ids), f"R{number} has no requirement"


def test_every_requirement_states_one_rule_with_shall() -> None:
    for name, requirement in all_requirements():
        body = [str(line) for line in requirement["body"]]  # type: ignore[attr-defined]
        text = " ".join(line for line in body if not line.startswith("Tests:"))
        assert re.search(r"\bSHALL( NOT)?\b", text), f"{name}: {requirement['title']}: no SHALL"


def test_every_requirement_has_a_scenario_with_when_and_then() -> None:
    for name, requirement in all_requirements():
        scenarios = requirement["scenarios"]
        assert isinstance(scenarios, list)
        assert scenarios, f"{name}: {requirement['title']}: no scenario"
        for scenario in scenarios:
            text = "\n".join(scenario)
            assert "**WHEN**" in text, f"{name}: {requirement['title']}: no WHEN"
            assert "**THEN**" in text, f"{name}: {requirement['title']}: no THEN"


def test_every_requirement_has_one_tests_line_naming_existing_files() -> None:
    for name, requirement in all_requirements():
        body = [str(line) for line in requirement["body"]]  # type: ignore[attr-defined]
        lines = [m for line in body if (m := TESTS_LINE.match(line))]
        assert len(lines) == 1, f"{name}: {requirement['title']}: needs exactly one Tests line"
        files = [f.strip() for f in lines[0]["files"].split(",")]
        if files == ["no test"]:
            continue
        for file in files:
            assert file.startswith("tests/") and file.endswith(".py"), (name, file)
            assert (ROOT / file).is_file(), f"{name}: {requirement['title']}: {file} is missing"


def test_the_checker_finds_a_requirement_without_an_id_scenario_or_tests_line(
    tmp_path: Path,
) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text(
        "## Requirements\n\n### Requirement: A rule without an ID\nThe program SHALL work.\n",
        encoding="utf-8",
    )
    (requirement,) = parse(spec)
    assert not ID_IN_TITLE.match(str(requirement["title"]))
    assert requirement["scenarios"] == []
    assert not [line for line in requirement["body"] if TESTS_LINE.match(str(line))]  # type: ignore[attr-defined]


def test_the_designs_exist_where_a_decision_has_a_reason() -> None:
    assert "memory-channels-processor 0.2.5" in (SPECS / "fetch-snapshot" / "design.md").read_text(encoding="utf-8")
    for name in CAPABILITIES:
        design = SPECS / name / "design.md"
        if design.exists():
            assert len(design.read_text(encoding="utf-8").strip().splitlines()) > 3, name


def test_the_archive_has_exactly_the_baseline_change() -> None:
    entries = sorted(p for p in ARCHIVE.iterdir() if p.name != ".gitkeep")
    assert len(entries) == 1
    baseline = entries[0]
    assert re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}-42-baseline", baseline.name)
    assert (baseline / "proposal.md").is_file()
    assert (baseline / "tasks.md").is_file()
    deltas = sorted(p.parent.name for p in baseline.glob("specs/*/spec.md"))
    assert deltas == sorted(CAPABILITIES)
    others = [p.name for p in CHANGES.iterdir() if p.name not in ("archive", ".gitkeep")]
    assert others == [], "an active change is left"


def test_the_deltas_add_requirements_only_and_match_the_specs() -> None:
    (baseline,) = [p for p in ARCHIVE.iterdir() if p.name.endswith("42-baseline")]
    for name in CAPABILITIES:
        delta = (baseline / "specs" / name / "spec.md").read_text(encoding="utf-8")
        headers = re.findall(r"^## (.*)$", delta, re.M)
        assert headers == ["ADDED Requirements"], (name, headers)
        spec = (SPECS / name / "spec.md").read_text(encoding="utf-8")
        assert [r["title"] for r in parse(baseline / "specs" / name / "spec.md")] == [
            r["title"] for r in parse(SPECS / name / "spec.md")
        ]
        assert spec.count("#### Scenario:") == delta.count("#### Scenario:")


def test_the_baseline_proposal_has_the_mapping_the_conflicts_and_the_owner_steps() -> None:
    (baseline,) = [p for p in ARCHIVE.iterdir() if p.name.endswith("42-baseline")]
    text = (baseline / "proposal.md").read_text(encoding="utf-8")
    for heading in ("## Mapping of the old requirements", "## Conflicts", "## Owner steps"):
        assert heading in text, heading
    assert "not applied" in text.lower()
    for edit in ("AGENTS.md", "ci.yml", "dependabot", "factory.json"):
        assert edit in text, edit
    mapping = text.split("## Mapping of the old requirements")[1].split("\n## ")[0]
    for number in CAPABILITIES.values():
        assert f"R{number}" in mapping, f"R{number} is not in the mapping"
    for name in CAPABILITIES:
        assert name in mapping, f"{name} is not in the mapping"


def test_the_config_has_the_context_and_the_rules_for_specs() -> None:
    text = (ROOT / "openspec" / "config.yaml").read_text(encoding="utf-8")
    for needle in ("G1", "G2", "data root", "adapter", "SHALL", "Tests", "scenario", "ID"):
        assert needle in text, needle


def test_the_pinned_tool_is_a_private_dev_dependency_with_an_exact_version() -> None:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert package["private"] is True
    assert package["devDependencies"] == {"@fission-ai/openspec": "2.4.1"}
    assert "dependencies" not in package
    lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    pinned = lock["packages"]["node_modules/@fission-ai/openspec"]
    assert pinned["version"] == "2.4.1"
    assert pinned["integrity"].startswith("sha")
    for path, entry in lock["packages"].items():
        if path:
            assert entry.get("integrity"), f"{path} has no integrity"
    assert "node_modules/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_the_just_recipes_use_the_pinned_tool_with_telemetry_off() -> None:
    justfile = (ROOT / "Justfile").read_text(encoding="utf-8")
    assert "npm ci" in justfile
    assert "OPENSPEC_TELEMETRY=0" in justfile
    assert "./node_modules/.bin/openspec" in justfile
    assert "spec-validate:" in justfile
    assert "validate --all --strict --no-interactive" in justfile
    ci = justfile.split("ci:")[1].split("\n\n")[0]
    assert "just spec-validate" in ci
    assert "npx" not in justfile


SKILLS = ROOT / ".agents" / "skills"
SKILL_LINKS = ROOT / ".claude" / "skills"


def test_the_skills_are_openspec_skills_that_call_the_pinned_cli() -> None:
    skills = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    assert skills, "no skills"
    for skill in skills:
        assert skill.name.startswith("openspec-"), skill.name
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        assert text.startswith("---\n"), skill.name
        for line in text.splitlines():
            stripped = line.strip().strip("`")
            assert not stripped.startswith("openspec "), f"{skill.name}: {line!r}"
        assert "just spec " in text or skill.name == "openspec-sync-specs", skill.name


def test_each_skill_has_a_relative_link_that_stays_in_the_repository() -> None:
    for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        link = SKILL_LINKS / skill.name
        assert link.is_symlink(), f"{link.relative_to(ROOT)} is not a symbolic link"
        target = link.readlink()
        assert not target.is_absolute()
        assert link.resolve() == skill.resolve()
        assert link.resolve().is_relative_to(ROOT)


def test_spec_md_links_the_capabilities_and_keeps_g1_and_g2() -> None:
    text = (ROOT / "SPEC.md").read_text(encoding="utf-8")
    for name, number in CAPABILITIES.items():
        assert f"openspec/specs/{name}/spec.md" in text, name
        assert re.search(rf"\bR{number}\b", text), number
    assert "Accept" not in text
    assert "**G1 No radio access.**" in text
    assert "**G2 Data policy.**" in text
    assert "No repository ever commits" in text
    assert "## Radios" in text
    for line in text.splitlines():
        assert not re.match(r"^- \*\*R[0-9]+ ", line), line


def test_the_documents_link_the_specifications_and_every_relative_link_resolves() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    docs = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    assert "openspec/specs/" in readme
    assert "openspec/specs/" in docs
    assert "Node" in readme and "npm" in readme
    for path in (ROOT / "README.md", ROOT / "docs" / "README.md", ROOT / "SPEC.md"):
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            assert (path.parent / target).exists(), f"{path.name}: {target} does not resolve"


def _texts() -> list[tuple[Path, str]]:
    files = [ROOT / "openspec" / "config.yaml", ROOT / "SPEC.md"]
    files += list((ROOT / "openspec").rglob("*.md"))
    files += list(SKILLS.rglob("*.md"))
    return [(p, p.read_text(encoding="utf-8")) for p in files]


def test_the_texts_hold_no_local_path() -> None:
    roots = ["Users", "home", "private", "tmp"]
    pattern = "|".join(f"/{r}/" for r in roots) + "|" + re.escape("~" + "/") + r"|\b[A-Z]:\\"
    for path, text in _texts():
        assert not re.search(pattern, text), path


def test_the_specifications_name_no_private_tool() -> None:
    for path in SPECS.rglob("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        assert ".rcdx" not in text or "no " in text, path
