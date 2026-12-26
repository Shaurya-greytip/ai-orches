"""The set agrees with itself: names, links, sizes, versions, and no word from version 1."""
import json
import re

import pytest
from conftest import ROOT, SKILLS, run

NAMES = ["devflow-help", "impact", "prove", "review-pr", "setup-repo", "story"]
AGENTS = ["devflow-builder", "devflow-checker", "devflow-planner", "devflow-reviewer"]
DOCS = sorted([*SKILLS.rglob("*.md"), *SKILLS.rglob("*.mdc"), *(ROOT / "agents").glob("*.md"), *(ROOT / "evals").glob("*.md"), ROOT / "README.md", ROOT / "WORKFLOWS.md", ROOT / "INSTALL.md"])
name = lambda p: str(p.relative_to(ROOT))


def front(p):
    m = re.match(r"---\n(.*?)\n---\n", p.read_text(), re.S)
    return dict(re.findall(r"^([\w-]+): *(.*)$", m.group(1), re.M))


def test_the_skills_and_four_helpers():
    assert sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md")) == NAMES
    assert sorted(p.stem for p in (ROOT / "agents").glob("*.md")) == AGENTS


@pytest.mark.parametrize("n", NAMES)
def test_skill_front(n):
    p = SKILLS / n / "SKILL.md"
    f = front(p)
    assert f["name"] == n and 120 <= len(f["description"]) <= 1024 and "Use when" in f["description"]
    assert ": " not in f["description"], "a colon and a space break the YAML"
    assert "disable-model-invocation" not in f
    assert len(p.read_text().split()) < 1000


@pytest.mark.parametrize("n", AGENTS)
def test_helper_front(n):
    p = ROOT / "agents" / (n + ".md")
    f = front(p)
    assert f["name"] == n and f["model"] == "inherit" and ": " not in f["description"]
    assert f["readonly"] == ("true" if n in ("devflow-planner", "devflow-reviewer") else "false")
    assert "everything is in the brief" in p.read_text() and len(p.read_text().split()) < 400


@pytest.mark.parametrize("p", DOCS, ids=name)
def test_links_exist(p):
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", p.read_text()):
        if not re.match(r"\w+:", link):
            assert (p.parent / link).exists(), link


@pytest.mark.parametrize("p", DOCS, ids=name)
def test_nothing_from_version_1(p):
    t = p.read_text()
    if p.name in ("README.md", "INSTALL.md") or "setup-repo" in str(p):
        t = t.replace("ai-orchestrator", "").replace("AI orchestrator", "")
    bad = re.findall(r"orch-\w+|ai-orchestrator|state\.md|workDir|flowData|/(?:feature|bug-fix|refactor|spike|incident|what-to-do)\b(?!\.md)|\b[pvrs][0-9]{2}-\w+", t)
    assert not bad, bad


@pytest.mark.parametrize("p", DOCS, ids=name)
def test_scripts_and_options_named_in_the_docs_exist(p):
    t = p.read_text()
    for s in re.findall(r"([\w]+\.py)\b", t):
        assert list(SKILLS.rglob(s)) or (ROOT / "evals" / s).exists(), s
    for line in t.splitlines():
        m = re.search(r"(service_map|quality_check|coverage_check|break_check|story_check|slices|doctor)\.py", line)
        if m:
            src = next(SKILLS.rglob(m.group(0))).read_text()
            for o in re.findall(r"(?<=\s)--([a-z]+)\b", line[m.end():].split("|")[0]):
                assert f"--{o}" in src or f'"{o}"' in src, f"{m.group(0)} has no --{o}"


def test_grid_is_the_same_everywhere():
    import story_check
    ref = re.findall(r"^\| \*\*(.+?)\*\* \|", (SKILLS / "story/references/edge-cases-api.md").read_text(), re.M)
    tpl = re.findall(r"^\| ([A-Z][\w ]+?) \| \|$", (SKILLS / "story/templates/story.md").read_text(), re.M)
    assert ref == tpl == story_check.GRID


def test_rule_is_short():
    assert len((SKILLS / "setup-repo/templates/rules/devflow.mdc").read_text().split()) <= 160


def test_versions_match():
    v = (ROOT / "VERSION").read_text().strip()
    assert json.loads((ROOT / ".cursor-plugin/plugin.json").read_text())["version"] == v
    assert f"## {v} " in (ROOT / "CHANGELOG.md").read_text()


def fake_v1(home):
    for d in ("skills/ai-orchestrator/_shared", "plugins/local/ai-orchestrator/skills/_shared", "agents", "skills/mine"):
        (home / d).mkdir(parents=True)
    (home / "agents/orch-analyst.md").write_text("for an ai-orchestrator flow")
    (home / "agents/orch-curator.md").write_text("my own helper with the same name")
    (home / "agents/mine.md").write_text("x")
    (home / "devflow-models.md").write_text("plan: same")


def test_install_replaces_version_1_and_leaves_the_rest(tmp_path):
    home = tmp_path / ".cursor"
    fake_v1(home)
    code, out = run([ROOT / "install.sh"], CURSOR_HOME=str(home), HOME=str(tmp_path))
    assert code == 0, out
    assert sorted(p.name for p in (home / "skills").iterdir()) == ["devflow", "mine"]
    assert sorted(p.stem for p in (home / "agents").iterdir()) == AGENTS + ["mine", "orch-curator"]
    assert not (home / "plugins/local/ai-orchestrator").exists()
    assert (home / "devflow-models.md").read_text() == "plan: same"
    code, out = run(["python3", home / "skills/devflow/story/scripts/story_check.py", "status", tmp_path])
    assert code == 0 and "No stories" in out
    code, out = run([ROOT / "install.sh", "--plugin"], CURSOR_HOME=str(home), HOME=str(tmp_path))
    assert code == 0 and not (home / "skills/devflow").exists() and (home / "plugins/local/devflow/skills/story/SKILL.md").exists()
    code, out = run([ROOT / "install.sh", "--uninstall", "--yes"], CURSOR_HOME=str(home), HOME=str(tmp_path))
    assert code == 0 and not (home / "plugins/local/devflow").exists() and (home / "agents/mine.md").exists()


def test_dry_run_changes_nothing(tmp_path):
    home = tmp_path / ".cursor"
    fake_v1(home)
    before = sorted(home.rglob("*"))
    code, _ = run([ROOT / "install.sh", "--dry-run"], CURSOR_HOME=str(home), HOME=str(tmp_path))
    assert code == 0 and sorted(home.rglob("*")) == before
