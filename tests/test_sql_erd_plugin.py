"""The sql-erd-generator plugin: valid for Cursor, installs as a copy, and works from there."""
import json
import os
import re

from conftest import SET, py, run

PLUGIN = os.path.join(SET, "plugins", "sql-erd-generator")
SKILL = os.path.join(PLUGIN, "skills", "sql-erd-generator")


def test_manifest_and_skill_are_valid_for_cursor():
    m = json.load(open(os.path.join(PLUGIN, ".cursor-plugin", "plugin.json"), encoding="utf-8"))
    assert m["name"] == "sql-erd-generator" and re.fullmatch(r"\d+\.\d+\.\d+", m["version"])
    assert m["skills"].startswith("./") and os.path.isdir(os.path.join(PLUGIN, m["skills"]))
    head = open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read().split("---")[1]
    fields = dict(re.findall(r"^([a-z-]+):\s*(.*)$", head, flags=re.M))
    assert fields["name"] == os.path.basename(SKILL)          # Cursor takes the name from the folder
    assert 120 <= len(fields["description"]) <= 1024
    assert "disable-model-invocation" not in fields           # hides a plugin's skill from the / menu


def test_name_does_not_clash_with_the_set():
    assert "sql-erd-generator" not in os.listdir(os.path.join(SET, "skills"))


def test_own_tests_pass():
    code, out = py(os.path.join(SKILL, "tests", "test_sql_erd.py"))
    assert code == 0, out


def test_installed_copy_draws_from_another_folder(tmp_path):
    env = {"CURSOR_HOME": str(tmp_path / "home with space" / ".cursor")}
    script = os.path.join(PLUGIN, "install.sh")
    code, out = run(["bash", script], env=env)
    assert code == 0, out
    dest = tmp_path / "home with space" / ".cursor" / "plugins" / "local" / "sql-erd-generator"
    assert (dest / ".cursor-plugin" / "plugin.json").is_file()
    skill = dest / "skills" / "sql-erd-generator"
    code, out = py(str(skill / "scripts" / "sql_erd.py"), str(skill / "evals" / "hr-suite-full-erd" / "files"),
                   "--out", "docs/erd", "--formats", "html,md,svg", cwd=str(tmp_path))
    assert code == 0 and "19 tables in 4 modules" in out, out
    assert (tmp_path / "docs" / "erd" / "erd.html").stat().st_size > 10000
    code, out = run(["bash", script, "--uninstall"], env=env)
    assert code == 0 and not dest.exists()
