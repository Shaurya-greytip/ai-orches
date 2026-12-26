"""Cross-file consistency: the set must agree with itself.

Queues in each flow's SKILL.md == the FLOWS table in orch_check.py; every subagent row has a
roles.md section and every section has a row; flowData fields the checker reads are declared;
links resolve; names match folders; old names are gone; the always-on files stay small.
"""
import glob
import importlib.util
import os
import re

import pytest

from conftest import ORCH_CHECK, SET, SKILLS

spec = importlib.util.spec_from_file_location("orch_check", ORCH_CHECK)
orch_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(orch_check)
FLOWS = orch_check.FLOWS
FLOW_SKILL = {"refactor": "refactor", "spike": "spike", "review": "review-pr", "incident": "incident"}
AGENTS = ["orch-implementer", "orch-verifier", "orch-analyst", "orch-curator"]


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def skill_dirs():
    return sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    assert m, "no frontmatter"
    return dict(re.findall(r"^([a-z-]+):\s*(.*)$", m.group(1), flags=re.M))


def queue_rows(skill_md):
    """(todo, gate, runs_in) from the first Queue table in a flow SKILL.md."""
    rows = []
    for line in skill_md.splitlines():
        m = re.match(r"^\s*\|\s*\d+\s*\|\s*([a-z0-9-]+)\s*\|\s*(★?)\s*\|\s*([^|]+)\|\s*pending\s*\|", line)
        if m:
            rows.append((m.group(1), m.group(2) == "★", m.group(3).strip()))
    return rows


# --- skills -----------------------------------------------------------------------------------

@pytest.mark.parametrize("d", skill_dirs())
def test_skill_frontmatter(d):
    fm = frontmatter(read(SKILLS, d, "SKILL.md"))
    assert fm.get("name") == d, f"name: {fm.get('name')} but folder {d}"
    desc = fm.get("description", "")
    assert 120 <= len(desc) <= 1024, f"{d}: description length {len(desc)}"
    assert "Use when" in desc or "Use only when" in desc, f"{d}: description should say when to use it"


def test_skill_count_matches_docs():
    n = len(skill_dirs())
    for doc in ("README.md", "INSTALL.md"):
        claims = set(re.findall(r"(\d+) skills", read(SET, doc)))
        assert claims == {str(n)}, f"{doc} says {claims} skills, the set has {n}"


def test_relative_links_resolve():
    broken = []
    for f in glob.glob(os.path.join(SET, "**", "*.md"), recursive=True):
        if "/original/" in f or "/tests/" in f:
            continue
        for m in re.finditer(r"\]\(([^)#\s]+)(#[^)]*)?\)", read(f)):
            t = m.group(1)
            if t.startswith(("http", "mailto")):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), t))):
                broken.append(f"{os.path.relpath(f, SET)} → {t}")
    assert not broken, broken


# Commands that belong to Cursor or to a plugin we only mention
FOREIGN = {"add-plugin", "create-skill", "wtf"}


def test_slash_commands_exist():
    """Every command a file tells someone to type, in `backticks` or in a code block, is a skill of this set."""
    names, missing, seen = set(skill_dirs()), set(), 0
    for f in glob.glob(os.path.join(SET, "**", "*.md"), recursive=True) + glob.glob(os.path.join(SET, "**", "*.mdc"), recursive=True):
        rel = os.path.relpath(f, SET)
        if rel.startswith("original/") or "CHANGELOG" in f:
            continue
        for cmd in re.findall(r"(?:(?<![\w)>])`|^\s*)/([a-z]+(?:-[a-z]+)*)(?=[`\s])", read(f), flags=re.M):
            seen += 1
            if cmd not in names | FOREIGN and not cmd.startswith("ce-"):
                missing.add(f"{rel}: /{cmd}")
    assert seen > 60 and not missing, sorted(missing)


def test_names_are_short():
    """The pstack way: a name is what you would say out loud, at most three words."""
    for d in skill_dirs():
        assert len(d.split("-")) <= 3 and len(d) <= 20, d


OLD = r"(?<![\w-])(test-driven-ticket|fixing-bugs-test-first|safe-refactoring|time-boxed-spike|reviewing-pull-requests|incident-response|setting-up-a-repo|using-ai-orchestrator|handing-off-a-session|handling-requirement-changes|recalling-learnings|capturing-learnings|refreshing-learnings|designing-test-cases|planning-slices|writing-failing-tests|implementing-a-slice|documenting-the-api|reviewing-ticket-changes|verifying-and-closing|defining-the-contract|scanning-the-codebase)(?![\w-])|tdd-(implementer|verifier|analyst|curator|help|setup-repo|handoff-session|recall-learnings|capture-learning|refresh-learnings)\b|tdd_doctor|tdd_learning_check|Desktop/skill"
MIGRATION_FILES = {"install.sh", "CHANGELOG.md", "orch_doctor.py", "setup-repo/SKILL.md", "INSTALL.md"}


def test_old_names_only_in_migration_code():
    hits = []
    for f in glob.glob(os.path.join(SET, "**", "*"), recursive=True):
        rel = os.path.relpath(f, SET)
        if not os.path.isfile(f) or rel.startswith(("original/", "tests/", ".git/")) or "__pycache__" in rel \
                or any(rel.endswith(m) for m in MIGRATION_FILES):
            continue
        try:
            text = read(f)
        except UnicodeDecodeError:
            continue
        if re.search(OLD, text):
            hits.append(rel)
    assert not hits, hits


# --- agents -----------------------------------------------------------------------------------

@pytest.mark.parametrize("a", AGENTS)
def test_agent_files(a):
    text = read(SET, "agents", f"{a}.md")
    fm = frontmatter(text)
    assert fm["name"] == a
    assert fm["readonly"] == ("true" if a == "orch-analyst" else "false")
    if a != "orch-curator":
        assert "# Other flows" in text and "# TDD todos" in text, f"{a} must cover TDD and the other flows"
        assert "RESULT <todo>" in text.split("# Other flows")[1]


def test_no_extra_agents():
    assert sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(SET, "agents"))) == sorted(AGENTS)


# --- flows ------------------------------------------------------------------------------------

@pytest.mark.parametrize("flow", FLOWS)
def test_queue_matches_checker(flow):
    rows = queue_rows(read(SKILLS, FLOW_SKILL[flow], "SKILL.md"))
    assert [(t, g) for t, g, _ in rows] == [(t, g) for t, (_, g, _) in FLOWS[flow]["todos"].items()], \
        f"{flow}: SKILL.md queue and orch_check.py FLOWS differ"


@pytest.mark.parametrize("flow", FLOWS)
def test_every_subagent_row_has_a_roles_section(flow):
    skill = FLOW_SKILL[flow]
    roles = read(SKILLS, skill, "references", "roles.md")
    sections = set(re.findall(r"^## (orch-[a-z]+): (\S+)", roles, flags=re.M))
    for todo, _, runs in queue_rows(read(SKILLS, skill, "SKILL.md")):
        for agent in ("orch-implementer", "orch-verifier", "orch-analyst"):
            if agent in runs:
                assert (agent, todo) in sections, f"{skill}: {todo} runs in {agent} but roles.md has no '## {agent}: {todo}'"
    if FLOWS[flow]["variable_after"]:
        assert any(a == "orch-implementer" and t.startswith("<prefix>-NN-") for a, t in sections), f"{skill}: numbered steps need an implementer section"


@pytest.mark.parametrize("flow", FLOWS)
def test_no_orphan_roles_sections(flow):
    skill = FLOW_SKILL[flow]
    todos = {t for t, _, _ in queue_rows(read(SKILLS, skill, "SKILL.md"))}
    roles = read(SKILLS, skill, "references", "roles.md")
    for agent, todo in re.findall(r"^## (orch-[a-z]+): (\S+)", roles, flags=re.M):
        assert todo in todos or todo.startswith("<prefix>-NN-"), f"{skill}/roles.md has a section for {todo}, which is not in the queue"


@pytest.mark.parametrize("flow", FLOWS)
def test_artifacts_are_described(flow):
    skill = FLOW_SKILL[flow]
    docs = read(SKILLS, skill, "SKILL.md") + "".join(
        read(SKILLS, skill, "references", f) for f in os.listdir(os.path.join(SKILLS, skill, "references")))
    for todo, (art, _, _) in FLOWS[flow]["todos"].items():
        if art:
            assert art in docs, f"{skill}: {todo} needs {art} but no file of the skill mentions it"


CHECKED_FIELDS = {
    "refactor": ["netTests", "netGreen", "behaviorChanges"],
    "spike": ["timeboxExperiments", "merged", "disposed"],
    "review": ["posted", "worktree"],
    "incident": ["severity", "stabilizedAt"],
}


@pytest.mark.parametrize("flow", FLOWS)
def test_checker_fields_are_declared(flow):
    text = read(SKILLS, FLOW_SKILL[flow], "SKILL.md")
    block = re.search(r"flowData:\n(.*?)```", text, flags=re.S)
    assert block, f"{flow}: SKILL.md has no flowData block"
    for field in CHECKED_FIELDS[flow]:
        assert re.search(rf"^\s+{field}:", block.group(1), flags=re.M), f"{flow}: orch_check reads flowData.{field} but SKILL.md does not declare it"


@pytest.mark.parametrize("flow", FLOWS)
def test_flow_names_its_engine(flow):
    text = read(SKILLS, FLOW_SKILL[flow], "SKILL.md")
    assert "../_shared/references/flow-engine.md" in text and "references/roles.md" in text
    assert f"docs/{flow}/<ID>" in text, f"{flow}: work folder must be docs/{flow}/<ID>"


# --- always-on files stay small ---------------------------------------------------------------

def test_guardrails_rule_is_small_and_covers_every_flow():
    text = read(SKILLS, "setup-repo", "templates", "rules", "orch-guardrails.mdc")
    body = text.split("---", 2)[2]
    assert len(body.split()) <= 120, f"guardrails rule has {len(body.split())} words; it is in every chat"
    for flow in list(FLOWS) + ["tdd"]:
        assert flow in body


def test_agents_section_is_small():
    text = read(SKILLS, "setup-repo", "templates", "AGENTS.section.md")
    assert len(re.sub(r"<!--.*?-->", "", text, flags=re.S).split()) <= 220


@pytest.mark.parametrize("flow", FLOWS)
def test_skill_lists_every_stage(flow):
    text = read(SKILLS, FLOW_SKILL[flow], "SKILL.md")
    line = next((l for l in text.splitlines() if "Stages (set `stage:`" in l), "")
    assert line, f"{flow}: SKILL.md has no Stages line"
    for st in FLOWS[flow]["stages"]:
        assert f"`{st}`" in line, f"{flow}: stage {st} missing from the Stages line"
    for todo, (_, _, st) in FLOWS[flow]["todos"].items():
        assert f"`{st}`" in line


# --- Compound Engineering stays an add-on -----------------------------------------------------

TDD_STEPS = ["feature/phases", "test-cases", "slice-plan", "red-tests", "build-slice",
             "api-docs", "review-ticket", "close-ticket",
             "requirement-changed", "bug-fix"]


@pytest.mark.parametrize("d", TDD_STEPS)
def test_tdd_steps_do_not_depend_on_compound_engineering(d):
    for f in glob.glob(os.path.join(SKILLS, d, "**", "*.md"), recursive=True):
        hit = re.search(r"Compound Engineering|\bce-[a-z]+", read(f))
        assert not hit, f"{os.path.relpath(f, SET)} names '{hit.group(0)}'; it belongs in feature/references/compound-engineering.md"


def test_compound_engineering_has_one_conditional_link():
    text = read(SKILLS, "feature", "SKILL.md")
    lines = [l for l in text.splitlines() if "compound-engineering.md" in l]
    assert len(lines) == 1 and "only when AGENTS.md says `Compound Engineering: enabled`" in lines[0]
    assert "Compound Engineering: disabled" in read(SKILLS, "setup-repo", "templates", "AGENTS.section.md")


# --- a TDD story is five phases ---------------------------------------------------------------

TDD = os.path.join(SKILLS, "feature")


def phase_table():
    """{'1 Understand': (todo ids, instructions cell)} from feature/SKILL.md."""
    rows = re.findall(r"^\| (\d [^|]+?) \| [^|]+ \| ([^|]+) \| ([^|]+) \|$", read(TDD, "SKILL.md"), flags=re.M)
    return {name: (re.findall(r"`(p\d\d-[a-z-]+)`", todos), where) for name, todos, where in rows}


def test_phases_cover_every_todo_once_and_in_order():
    queue = re.findall(r"`(p\d\d-[a-z-]+)`", read(TDD, "references", "todo-queue.md").split("## Required skeleton")[1].split("## Invalid plan")[0])
    in_phases = [t for todos, _ in phase_table().values() for t in todos]
    assert len(phase_table()) == 5 and in_phases == sorted(set(queue)), in_phases


def test_what_to_do_uses_the_same_phases():
    spec = importlib.util.spec_from_file_location("what_to_do", os.path.join(SKILLS, "what-to-do", "scripts", "what_to_do.py"))
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    table = phase_table()
    assert w.PHASES == list(table)
    assert {t[:3]: w.PHASES[w.PHASE_OF[t[:3]]] for t in w.SKELETON} == {t[:3]: name for name, (todos, _) in table.items() for t in todos}


def test_phase_files_hold_their_todos_and_are_not_skills():
    files = sorted(os.listdir(os.path.join(TDD, "phases")))
    assert files and "SKILL.md" not in files
    for f in files:
        name = next(n for n in phase_table() if n[0] == f[0])
        todos, where = phase_table()[name]
        text = read(TDD, "phases", f)
        assert f"phases/{f}" in where, f"{f} is not linked from the phase table"
        assert [t for t in re.findall(r"^## (p\d\d-[a-z-]+)", text, flags=re.M)] == todos, f
        assert f"Phase {name[0]} of 5 {name[2:]} ·" in text and f"Phase {name[0]} done:" in text, f


def test_every_tdd_step_says_its_phase():
    names = {f"Phase {n[0]} of 5 {n[2:]} ·" for n in phase_table()}
    for f in glob.glob(os.path.join(SKILLS, "**", "*.md"), recursive=True):
        text = read(f)
        assert not re.search(r"Stage \d+/10", text), f"{os.path.relpath(f, SET)} still counts ten stages"
        for label in re.findall(r"Phase \d of 5 [A-Za-z ]+ ·", text):
            assert label in names, f"{os.path.relpath(f, SET)}: '{label}'"


def test_paths_given_to_subagents_exist():
    """Subagents open files by '<skillsDir>/...'; a moved file breaks them without any other sign."""
    seen, missing = 0, []
    for f in glob.glob(os.path.join(SKILLS, "**", "*.md"), recursive=True) + glob.glob(os.path.join(SET, "agents", "*.md")):
        for p in re.findall(r"<skillsDir>/([\w./-]+\.(?:md|py))", read(f)):
            seen += 1
            if not os.path.isfile(os.path.join(SKILLS, p)):
                missing.append(f"{os.path.relpath(f, SET)} → {p}")
    assert seen > 5 and not missing, missing


# --- Cursor plugin ----------------------------------------------------------------------------

def test_plugin_manifest():
    import json
    m = json.loads(read(SET, ".cursor-plugin", "plugin.json"))
    assert m["version"] == read(SET, "VERSION").strip(), "bump .cursor-plugin/plugin.json together with VERSION"
    assert re.fullmatch(r"[a-z0-9]([a-z0-9.-]*[a-z0-9])?", m["name"])
    for key in ("skills", "agents"):
        assert m[key].startswith("./") and os.path.isdir(os.path.join(SET, m[key])), key
    entry, = json.loads(read(SET, ".cursor-plugin", "marketplace.json"))["plugins"]
    assert entry["name"] == m["name"] and entry["source"] == "."


@pytest.mark.parametrize("d", skill_dirs())
def test_every_skill_shows_in_the_menu_when_installed_as_a_plugin(d):
    """Cursor hides a plugin's skills from the / menu when they carry this flag (forum.cursor.com/t/155748)."""
    assert "disable-model-invocation" not in frontmatter(read(SKILLS, d, "SKILL.md"))
