"""install.sh and orch_doctor.py: machine install, migration, repo health, build-tool detection."""
import os
import re
import shutil

import pytest

from conftest import DOCTOR, INSTALL, SKILLS, py, run, write

AGENTS = ["orch-implementer", "orch-verifier", "orch-analyst", "orch-curator"]
N_SKILLS = len([d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))])
TEMPLATES = os.path.join(SKILLS, "setup-repo", "templates")


@pytest.fixture
def cursor_home(tmp_path):
    return tmp_path / "home" / ".cursor"


def install(cursor_home, *args):
    return run(["bash", INSTALL, *args], env={"CURSOR_HOME": str(cursor_home), "HOME": str(cursor_home.parent)})


# --- installer --------------------------------------------------------------------------------

def test_install_puts_skills_and_agents(cursor_home):
    code, out = install(cursor_home)
    assert code == 0, out
    dest = cursor_home / "skills" / "ai-orchestrator"
    assert len([d for d in dest.iterdir() if (d / "SKILL.md").is_file()]) == N_SKILLS
    assert (dest / "_shared" / "scripts" / "orch_check.py").is_file()
    assert (dest / "VERSION").is_file()
    for a in AGENTS:
        assert (cursor_home / "agents" / f"{a}.md").is_file()
    assert os.access(dest / "_shared" / "scripts" / "orch_check.py", os.X_OK)


def test_dry_run_changes_nothing(cursor_home):
    code, out = install(cursor_home, "--dry-run")
    assert code == 0 and "would:" in out, out
    assert not cursor_home.exists()


def test_rerun_replaces_managed_folder(cursor_home):
    install(cursor_home)
    stray = cursor_home / "skills" / "ai-orchestrator" / "old-skill" / "SKILL.md"
    write(stray, "---\nname: old-skill\n---\n")
    code, _ = install(cursor_home)
    assert code == 0 and not stray.exists()


def test_migrates_old_tdd_layout(cursor_home):
    write(cursor_home / "skills" / "tdd" / "tdd-run-ticket" / "SKILL.md", "---\nname: tdd-run-ticket\n---\n")
    for a in ("tdd-implementer", "tdd-verifier", "tdd-analyst", "tdd-curator"):
        write(cursor_home / "agents" / f"{a}.md", "---\nname: x\n---\nTDD subagent\n")
    write(cursor_home / "agents" / "my-own-agent.md", "---\nname: mine\n---\n")
    code, out = install(cursor_home)
    assert code == 0, out
    assert not (cursor_home / "skills" / "tdd").exists()
    assert not (cursor_home / "agents" / "tdd-implementer.md").exists()
    assert (cursor_home / "agents" / "my-own-agent.md").exists(), "never touch other agents"


def test_leaves_unrelated_tdd_folder(cursor_home):
    other = write(cursor_home / "skills" / "tdd" / "README.md", "someone else's tdd folder\n")
    install(cursor_home)
    assert other.exists()


def test_uninstall(cursor_home):
    install(cursor_home)
    code, out = install(cursor_home, "--uninstall", "--yes")
    assert code == 0, out
    assert not (cursor_home / "skills" / "ai-orchestrator").exists()
    assert not any((cursor_home / "agents" / f"{a}.md").exists() for a in AGENTS)


def test_to_harness(tmp_path, cursor_home):
    harness = tmp_path / "harness"
    harness.mkdir()
    code, out = install(cursor_home, "--to-harness", str(harness))
    assert code == 0, out
    assert (harness / "skills" / "ai-orchestrator" / "orch-help" / "SKILL.md").is_file()
    assert (harness / "agents" / "orch-curator.md").is_file()
    assert not cursor_home.exists()


def test_to_harness_needs_existing_folder(tmp_path, cursor_home):
    code, out = install(cursor_home, "--to-harness", str(tmp_path / "missing"))
    assert code == 2


def test_unknown_option(cursor_home):
    code, _ = install(cursor_home, "--frobnicate")
    assert code == 2


def test_shellcheck_clean():
    if not shutil.which("shellcheck"):
        pytest.skip("shellcheck not installed")
    code, out = run(["shellcheck", "-S", "warning", INSTALL])
    assert code == 0, out


# --- doctor -----------------------------------------------------------------------------------

def gradle_repo(repo):
    write(repo / "build.gradle", """
        plugins { id 'java'; id 'info.solidsoft.pitest' version '1.15.0' }
        test { useJUnitPlatform() }
        tasks.register('qualityGate') { dependsOn 'check' }
    """)
    write(repo / "gradlew", "#!/bin/sh\n")
    write(repo / "src/main/java/com/acme/Invoice.java", "package com.acme;\n@Entity\npublic class Invoice {}\n")
    write(repo / "src/test/java/com/acme/InvoiceTest.java", "package com.acme;\nclass InvoiceTest {}\n")
    return repo


GRADLE = {"Compile": "`./gradlew compileJava compileTestJava`", "Scoped tests": "`./gradlew test --tests 'X'`",
          "All tests": "`./gradlew test --continue`", "Quality gate": "`./gradlew qualityGate`"}


def filled_section(commands):
    """The template with every <TODO> answered, as /setup-repo leaves it."""
    lines = []
    for line in open(os.path.join(TEMPLATES, "AGENTS.section.md")).read().splitlines():
        m = re.match(r"^\| (Compile|Scoped tests|All tests|Quality gate) \|", line)
        if m:
            line = f"| {m.group(1)} | {commands[m.group(1)]} |"
        elif "<TODO" in line and line.startswith("|"):
            continue                                   # optional rows deleted
        elif line.startswith("- Stack:"):
            line = "- Stack: java · Spring Boot: no"
        elif "<TODO" in line:
            line = re.sub(r"\s*<TODO:[^>]*?(?:<[^>]*>[^>]*?)*>", "", line).replace("Committed:", "Committed: yes")
        lines.append(line)
    return "\n".join(lines)  # keep the template's comment: the doctor must ignore it


def set_up(repo, commands=GRADLE):
    """What /setup-repo writes after every yes."""
    rules = repo / ".cursor" / "rules"
    rules.mkdir(parents=True, exist_ok=True)
    shutil.copy(os.path.join(TEMPLATES, "rules", "orch-guardrails.mdc"), rules)
    shutil.copy(os.path.join(TEMPLATES, "rules", "naming-conventions.mdc"), rules)
    write(repo / "AGENTS.md", "# Agents\n\n" + filled_section(commands))
    write(repo / "CONCEPTS.md", "# Concepts\n\n**Invoice** — a bill.\n")
    (repo / "docs" / "solutions").mkdir(parents=True, exist_ok=True)


def doctor(repo, cursor_home):
    return py(DOCTOR, str(repo), env={"CURSOR_HOME": str(cursor_home), "HOME": str(cursor_home.parent)})


def test_doctor_fresh_repo_fails_with_fixes(git_repo, cursor_home):
    install(cursor_home)
    code, out = doctor(gradle_repo(git_repo), cursor_home)
    assert code == 1
    assert "orch-guardrails.mdc missing" in out and "'## AI orchestrator'" in out


def test_doctor_after_setup_is_clean(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    code, out = doctor(git_repo, cursor_home)
    assert code == 0, out
    assert re.search(r"0 fail, \d+ warn", out)
    assert "WARN" not in out.replace("gh CLI not found", ""), out


def test_doctor_without_install_fails(git_repo, cursor_home):
    set_up(gradle_repo(git_repo))
    code, out = doctor(git_repo, cursor_home)
    assert code == 1 and "subagent(s) missing" in out and "not where Cursor looks" in out


def test_doctor_flags_old_setup(git_repo, cursor_home):
    install(cursor_home)
    gradle_repo(git_repo)
    write(git_repo / "AGENTS.md", "## TDD workflow\n\n| Compile | x |\n")
    write(git_repo / ".cursor/rules/tdd-guardrails.mdc", "old\n")
    write(cursor_home / "skills" / "tdd" / "tdd-run-ticket" / "SKILL.md", "---\nname: tdd-run-ticket\n---\n")
    code, out = doctor(git_repo, cursor_home)
    assert "old '## TDD workflow' section" in out
    assert "tdd-guardrails.mdc is the old rule" in out
    assert "old set at" in out


def test_doctor_flags_a_skill_installed_twice(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    write(git_repo / ".cursor" / "skills" / "copy" / "feature" / "SKILL.md", "---\nname: feature\n---\n")
    code, out = doctor(git_repo, cursor_home)
    assert "skill 'feature' installed 2 times" in out


def test_doctor_flags_old_skill_names_in_agents_md(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    p = git_repo / "AGENTS.md"
    p.write_text(p.read_text().replace("/feature", "/tdd-run-ticket").replace("/review-pr", "/reviewing-pull-requests"))
    code, out = doctor(git_repo, cursor_home)
    assert "uses old skill names (reviewing-pull-requests, tdd-run-ticket)" in out


def test_doctor_flags_outdated_rule(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    (git_repo / ".cursor/rules/orch-guardrails.mdc").write_text("---\nalwaysApply: true\n---\nolder text\n")
    code, out = doctor(git_repo, cursor_home)
    assert "differs from this set's version" in out


@pytest.mark.parametrize("files,expect", [
    ({"pom.xml": "<project><build>pitest</build></project>", "mvnw": ""}, ["Maven project", "./mvnw -q test-compile", "pitest-maven"]),
    ({"package.json": '{"devDependencies":{"vitest":"1"}}', "tsconfig.json": "{}"}, ["Node project", "npx tsc --noEmit", "npx vitest run"]),
    ({"pyproject.toml": "[tool.ruff]\n[tool.mypy]\n"}, ["Python project", "ruff check . && mypy . && pytest -q"]),
    ({"go.mod": "module x\n"}, ["Go module", "go test ./...", "go test -race"]),
    ({"README.md": "nothing"}, ["no build file found"]),
])
def test_doctor_detects_build_tools(git_repo, cursor_home, files, expect):
    for name, body in files.items():
        write(git_repo / name, body)
    _, out = doctor(git_repo, cursor_home)
    for e in expect:
        assert e in out, out


def test_doctor_reads_template_concepts_as_unfilled(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    shutil.copy(os.path.join(TEMPLATES, "CONCEPTS.template.md"), git_repo / "CONCEPTS.md")
    _, out = doctor(git_repo, cursor_home)
    assert "still the template" in out


def test_doctor_warns_on_commands_for_another_build_tool(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo), commands={k: "`npm test`" for k in GRADLE})
    _, out = doctor(git_repo, cursor_home)
    assert "do not look like Gradle commands" in out, out


@pytest.mark.parametrize("url,expect", [
    ("git@github.com:acme/billing.git", "origin is on GitHub"),
    ("https://gitlab.acme.test/billing.git", "origin is not GitHub"),
])
def test_doctor_pr_tool_follows_origin(git_repo, cursor_home, url, expect):
    run(["git", "-C", str(git_repo), "remote", "add", "origin", url])
    _, out = doctor(gradle_repo(git_repo), cursor_home)
    if shutil.which("gh"):
        assert expect in out, out
    else:
        assert "gh CLI not found" in out


def test_doctor_lists_records_and_enums_when_no_entities(git_repo, cursor_home):
    write(git_repo / "build.gradle", "plugins { id 'java' }\n")
    write(git_repo / "src/main/java/a/Invoice.java", "package a;\npublic record Invoice(long id) {}\n")
    write(git_repo / "src/main/java/a/Tier.java", "package a;\npublic enum Tier { GOLD }\n")
    _, out = doctor(git_repo, cursor_home)
    assert "domain types (records, enums)" in out and "Invoice" in out and "Tier" in out, out


def test_uninstall_without_terminal_needs_yes(cursor_home):
    install(cursor_home)
    code, out = install(cursor_home, "--uninstall")
    assert code == 2 and "--yes" in out
    assert (cursor_home / "skills" / "ai-orchestrator").exists()


# --- stack detection --------------------------------------------------------------------------

def test_doctor_detects_java_stack_and_spring_boot(git_repo, cursor_home):
    install(cursor_home)
    gradle_repo(git_repo)
    write(git_repo / "app" / "build.gradle", "plugins { id 'org.springframework.boot' version '3.4.0' }\n")
    _, out = doctor(git_repo, cursor_home)
    assert "stack: java, Spring Boot: yes" in out, out
    assert "- Stack: java · Spring Boot: yes" in out, out


def test_doctor_plain_java_is_not_spring(git_repo, cursor_home):
    install(cursor_home)
    _, out = doctor(gradle_repo(git_repo), cursor_home)
    assert "stack: java, Spring Boot: no" in out, out


def test_doctor_no_build_file_has_no_pack(git_repo, cursor_home):
    _, out = doctor(git_repo, cursor_home)
    assert "stack: other" in out and "- Stack: other" in out, out


def set_stack_line(repo, line):
    text = (repo / "AGENTS.md").read_text()
    (repo / "AGENTS.md").write_text(re.sub(r"^- Stack:.*$", line, text, flags=re.M))


def test_doctor_warns_when_stack_line_missing(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    set_stack_line(git_repo, "")
    _, out = doctor(git_repo, cursor_home)
    assert "has no 'Stack:' line" in out, out


def test_doctor_fails_on_unknown_stack_pack(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    set_stack_line(git_repo, "- Stack: cobol · Spring Boot: no")
    code, out = doctor(git_repo, cursor_home)
    assert code == 1 and "no such stack pack" in out, out


def test_doctor_warns_when_stack_line_disagrees(git_repo, cursor_home):
    install(cursor_home)
    set_up(gradle_repo(git_repo))
    set_stack_line(git_repo, "- Stack: java · Spring Boot: yes")
    _, out = doctor(git_repo, cursor_home)
    assert "detected 'Stack: java · Spring Boot: no'" in out, out


def test_install_ships_the_stack_packs(cursor_home):
    install(cursor_home)
    assert (cursor_home / "skills" / "ai-orchestrator" / "_shared" / "stacks" / "java" / "testing.md").is_file()


def test_doctor_is_fine_with_compound_engineering_installed_but_off(git_repo, cursor_home):
    install(cursor_home)
    set_up(git_repo)
    write(cursor_home / "skills" / "ce-compound" / "SKILL.md", "---\nname: ce-compound\n---\n")
    _, out = doctor(git_repo, cursor_home)
    assert "the flows ignore it" in out, out
    assert not [l for l in out.splitlines() if l.startswith("WARN") and "Compound" in l], out


def test_installed_what_to_do_finds_its_helpers(git_repo, cursor_home):
    """The script borrows the two checkers' readers, so the installed layout must keep them reachable."""
    install(cursor_home)
    code, out = py(str(cursor_home / "skills" / "ai-orchestrator" / "what-to-do" / "scripts" / "what_to_do.py"), str(git_repo))
    assert code == 0 and "Nothing is recorded in this repo yet" in out, out


# --- Cursor plugin ----------------------------------------------------------------------------

def plugin_dir(cursor_home):
    return cursor_home / "plugins" / "local" / "ai-orchestrator"


def test_plugin_install_is_complete_and_replaces_the_plain_one(cursor_home):
    install(cursor_home)
    write(cursor_home / "agents" / "my-own-agent.md", "---\nname: mine\n---\n")
    code, out = install(cursor_home, "--plugin")
    assert code == 0 and "plain install found" in out, out
    p = plugin_dir(cursor_home)
    assert not p.is_symlink(), "Cursor skips links that point outside plugins/local"
    assert (p / ".cursor-plugin" / "plugin.json").is_file() and (p / "VERSION").is_file()
    assert len([d for d in (p / "skills").iterdir() if (d / "SKILL.md").is_file()]) == N_SKILLS
    assert sorted(f.stem for f in (p / "agents").iterdir()) == sorted(AGENTS)
    assert not (cursor_home / "skills" / "ai-orchestrator").exists()
    assert [f.name for f in (cursor_home / "agents").iterdir()] == ["my-own-agent.md"]


def test_plain_install_replaces_the_plugin(cursor_home):
    install(cursor_home, "--plugin")
    code, out = install(cursor_home)
    assert code == 0 and "plugin found" in out, out
    assert not plugin_dir(cursor_home).exists() and (cursor_home / "skills" / "ai-orchestrator" / "feature").is_dir()


def test_plugin_rerun_dry_run_and_uninstall(cursor_home):
    assert install(cursor_home, "--plugin", "--dry-run")[0] == 0 and not cursor_home.exists()
    install(cursor_home, "--plugin")
    stray = write(plugin_dir(cursor_home) / "skills" / "old-skill" / "SKILL.md", "---\nname: old-skill\n---\n")
    install(cursor_home, "--plugin")
    assert not stray.exists()
    assert install(cursor_home, "--uninstall", "--yes")[0] == 0 and not plugin_dir(cursor_home).exists()


def test_plugin_and_harness_do_not_mix(tmp_path, cursor_home):
    code, out = install(cursor_home, "--plugin", "--to-harness", str(tmp_path))
    assert code == 2 and "do not go together" in out


def test_doctor_accepts_the_plugin(git_repo, cursor_home):
    install(cursor_home, "--plugin")
    set_up(gradle_repo(git_repo))
    code, out = doctor(git_repo, cursor_home)
    assert code == 0 and f"all {N_SKILLS} ai-orchestrator skills installed (as a Cursor plugin)" in out, out
    assert "subagents orch-implementer, orch-verifier, orch-analyst, orch-curator installed" in out and "times" not in out


def test_doctor_reports_plugin_plus_plain_install_once(git_repo, cursor_home):
    install(cursor_home, "--plugin")
    set_up(gradle_repo(git_repo))
    shutil.copytree(plugin_dir(cursor_home) / "skills", cursor_home / "skills" / "ai-orchestrator")
    _, out = doctor(git_repo, cursor_home)
    assert "the set is installed 2 times" in out and out.count("installed 2 times") == 1, out


def test_doctor_counts_only_the_newest_cached_copy(git_repo, cursor_home):
    install(cursor_home, "--plugin")
    set_up(gradle_repo(git_repo))
    for sha in ("aaa", "bbb"):
        shutil.copytree(plugin_dir(cursor_home), cursor_home / "plugins" / "cache" / "ai-orches" / "ai-orchestrator" / sha)
    shutil.rmtree(plugin_dir(cursor_home))
    code, out = doctor(git_repo, cursor_home)
    assert code == 0 and "times" not in out and "(as a Cursor plugin)" in out, out


def test_doctor_sees_competing_skills_inside_plugins(git_repo, cursor_home):
    install(cursor_home, "--plugin")
    set_up(gradle_repo(git_repo))
    other = cursor_home / "plugins" / "cache" / "cursor-public" / "superpowers" / "abc"
    write(other / ".cursor-plugin" / "plugin.json", '{"name": "superpowers"}')
    write(other / "skills" / "test-driven-development" / "SKILL.md", "---\nname: test-driven-development\n---\n")
    _, out = doctor(git_repo, cursor_home)
    assert "competing skill 'test-driven-development'" in out, out
