"""quality_check.py and coverage_check.py on saved reports, Gradle and Maven. No build runs here."""
import json
import os
import time

import pytest
from conftest import git, put, py

A = "src/main/java/a/A.java"
OLD = "package a;\nclass A {\n    int old;\n}\n"
NEW = "package a;\nclass A {\n    int old;\n    int fresh;\n    int f(int x) { return x > 1 ? 1 : 2; }\n}\n"


@pytest.fixture(params=["gradle", "maven"])
def repo(tmp_path, request):
    r = tmp_path / "r"
    build = {"gradle": {"build.gradle": "plugins { id 'java'; id 'checkstyle'; id 'pmd'; id 'jacoco'; id 'com.github.spotbugs' }\n"},
             "maven": {"pom.xml": "<project><build>maven-checkstyle-plugin maven-pmd-plugin spotbugs-maven-plugin jacoco-maven-plugin</build></project>\n"}}[request.param]
    put(r, {**build, A: OLD, ".gitignore": "build/\ntarget/\n"})
    git(r, "init", "-qb", "main")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "x")
    git(r, "checkout", "-qb", "work")
    put(r, {A: NEW})
    reports(r, request.param)
    return r


def reports(r, kind):
    f = r / A
    g = kind == "gradle"
    cs = "".join(f'<error line="{n}" severity="error" message="m{n}" source="x.FooCheck"/>' for n in (3, 4))
    pmd = "".join(f'<violation beginline="{n}" endline="{n}" rule="Unused">p{n}</violation>' for n in (3, 5))
    put(r, {
        "build/reports/checkstyle/main.xml" if g else "target/checkstyle-result.xml": f'<checkstyle><file name="{f}">{cs}</file></checkstyle>',
        "build/reports/pmd/main.xml" if g else "target/pmd.xml": f'<pmd xmlns="http://pmd.sourceforge.net/report/2.0.0"><file name="{f}">{pmd}</file></pmd>',
        "build/reports/spotbugs/main.xml" if g else "target/spotbugsXml.xml":
            '<BugCollection><BugInstance type="NP"><LongMessage>null</LongMessage><SourceLine start="5" end="5" sourcepath="a/A.java"/></BugInstance>'
            '<BugInstance type="UUF"><LongMessage>unused</LongMessage><Class><SourceLine sourcepath="a/A.java"/></Class></BugInstance></BugCollection>',
        "build/reports/jacoco/test/jacocoTestReport.xml" if g else "target/site/jacoco/jacoco.xml":
            '<report name="r"><package name="a"><sourcefile name="A.java"><line nr="4" mi="2" ci="0" mb="0" cb="0"/><line nr="5" mi="0" ci="4" mb="1" cb="1"/></sourcefile></package></report>',
        "build/test-results/test/TEST-a.ATest.xml" if g else "target/surefire-reports/TEST-a.ATest.xml":
            '<testsuite><testcase classname="a.ATest" name="ok"/><testcase classname="a.ATest" name="no"><failure message="expected 1"/></testcase></testsuite>',
    })


def quality(r):
    code, out = py("prove/scripts/quality_check.py", r, "--base", "main", "--json")
    return code, json.loads(out)


def test_new_and_old_are_apart(repo):
    code, q = quality(repo)
    assert code == 1
    assert sorted((x["tool"], x["line"]) for x in q["new"]) == [("Checkstyle", 4), ("PMD", 5), ("SpotBugs", 5)]
    assert q["old_problems"] == 2
    assert [x["rule"] for x in q["line_unknown"]] == ["UUF"]
    assert q["tools"]["Tests"].startswith("fail: 1 passed, 1 failed") and q["failed_tests"][0]["why"] == "expected 1"


def test_old_report_is_not_a_pass(repo):
    later = time.time() + 50
    os.utime(repo / A, (later, later))
    _, q = quality(repo)
    assert all(v.startswith("not run") for v in q["tools"].values()), q["tools"]


def test_untested_module_is_not_hidden_by_a_tested_one(repo):
    put(repo, {"other/src/main/java/b/B.java": "class B {}\n"})
    _, q = quality(repo)
    assert "no report for other" in q["tools"]["Tests"]


def test_missing_and_unconfigured(tmp_path):
    put(tmp_path, {"build.gradle": "plugins { id 'pmd' }\n// checkstyle is only a comment\n", A: OLD})
    git(tmp_path, "init", "-qb", "main")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "x")
    _, q = quality(tmp_path)
    assert q["tools"]["PMD"].startswith("not run") and q["tools"]["Checkstyle"] == "not configured" and q["tools"]["Tests"].startswith("not run")


FLAGS = [
    (A, NEW.replace("int fresh;", "int fresh; // NOSONAR"), "Sonar"),
    (A, NEW.replace("    int fresh;", '    @SuppressWarnings("x") int fresh;'), "warning off"),
    ("src/test/java/a/BTest.java", "import org.junit.jupiter.api.Disabled;\n@Disabled class BTest {}\n", "does not run"),
    ("config/pmd/rules.xml", '<ruleset><exclude name="X"/></ruleset>\n', "excluded"),
    ("more.gradle", "pmd { ignoreFailures = true }\n", "no longer fail"),
]


@pytest.mark.parametrize("f,text,why", FLAGS, ids=[x[2] for x in FLAGS])
def test_weaker_checks_are_flagged(repo, f, text, why):
    put(repo, {f: text})
    flags = quality(repo)[1]["flags"]
    assert len(flags) == 1 and why in flags[0]["why"], flags


def test_removed_test_is_flagged(tmp_path):
    t = "src/test/java/a/ATest.java"
    put(tmp_path, {"build.gradle": "", t: "class ATest {\n  @Test\n  void a() {}\n  @Test\n  void b() {}\n}\n"})
    git(tmp_path, "init", "-qb", "main")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "x")
    put(tmp_path, {t: "class ATest {\n  @Test\n  void a() {}\n}\n"})
    assert quality(tmp_path)[1]["flags"][0]["why"] == "1 test(s) removed"


STORY = """# P-1

## Story

| S | says | Becomes |
| --- | --- | --- |
| S1 | big orders wait | R1 |

## Rules

| Rule | must | From |
| --- | --- | --- |
| R1 | over 1 waits | S1 |

## Cases

| Case | Rule | When | Then |
| --- | --- | --- | --- |
| C1 | R1 | 1 | 2 |
| C2 | R1 | 2 | 1 |
| C12 | R1 | 3 | 1 |
"""


def test_cases_are_matched_to_tests(repo):
    put(repo, {"docs/stories/P-1/story.md": STORY, "src/test/java/a/ATest.java": '''class ATest {
        @Test
        @DisplayName("P-1 C1 one (exactly)")
        void ok() {}
        @Test @DisplayName("P-1 C2 two") void no() {}
        @DisplayName("P-1 C12") @Test void neverRan() {}
    }'''})
    old = repo / "src/test/java/a/ATest.java"
    os.utime(old, (1, 1))
    code, out = py("prove/scripts/coverage_check.py", repo, "--base", "main", "--story", "docs/stories/P-1", "--json", "--write")
    r = json.loads(out)
    assert code == 1 and r["cases"] == {"C1": "passed", "C2": "failed", "C12": "no test"}
    assert [x["line"] for x in r["never_run"]] == [4] and [(x["line"], x["missed"]) for x in r["half_tested"]] == [(5, 1)]
    p = repo / "docs/stories/P-1/proof.md"
    assert "| big orders wait | R1: over 1 waits | C1, C2, C12 | `ATest` | **1 of 3** | **not tried** |" in p.read_text()
    p.write_text(p.read_text() + "\n## Deliberate breaks\n\n| Rule | What | Result | Noticed by |\n| --- | --- | --- | --- |\n| R1 | x | yes | t |\n")
    py("prove/scripts/coverage_check.py", repo, "--story", "docs/stories/P-1", "--write")
    assert p.read_text().count("| Story says |") == 1 and "| **1 of 3** | yes |" in p.read_text()


def shell_repo(tmp_path):
    """A tiny 'build': the test passes while the file says 'limit 10'."""
    r = tmp_path / "svc"
    put(r, {"rule.txt": "limit 10\nname x\n", ".gitignore": "build/\n", "t.sh": '''mkdir -p build/test-results/test
grep -q "name" rule.txt || exit 1
if grep -q "limit 10" rule.txt; then R=""; else R='<failure message="bad"/>'; fi
echo "<testsuite><testcase classname='T' name='limit'>$R</testcase></testsuite>" > build/test-results/test/TEST-T.xml
[ -z "$R" ]
'''})
    git(r, "init", "-qb", "main")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "x")
    return r


def test_breaks(tmp_path):
    r = shell_repo(tmp_path)
    b = tmp_path / "b.json"
    b.write_text(json.dumps([{"rule": "R1", "file": "rule.txt", "old": "limit 10", "new": "limit 11"},
                             {"rule": "R2", "file": "rule.txt", "old": "name x", "new": "name y"},
                             {"rule": "R3", "file": "rule.txt", "old": "name x", "new": ""}]))
    code, out = py("prove/scripts/break_check.py", r, "--breaks", b, "--test", "sh t.sh", "--json")
    got = [x["result"].split(":")[0] for x in json.loads(out)]
    assert code == 1 and got == ["caught", "not caught", "not a fair test"]
    assert (r / "rule.txt").read_text() == "limit 10\nname x\n" and not (r / "build").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["b.json", "svc"], "the copy is gone"


def test_breaks_refuse_a_red_start_and_a_vague_place(tmp_path):
    r = shell_repo(tmp_path)
    b = tmp_path / "b.json"
    b.write_text(json.dumps([{"rule": "R1", "file": "rule.txt", "old": "i", "new": "o"}]))
    assert "must appear once" in py("prove/scripts/break_check.py", r, "--breaks", b, "--test", "sh t.sh")[1]
    b.write_text(json.dumps([{"rule": "R1", "file": "../b.json", "old": "R1", "new": "o"}]))
    assert "outside the repo" in py("prove/scripts/break_check.py", r, "--breaks", b, "--test", "sh t.sh")[1]
    put(r, {"rule.txt": "limit 9\nname x\n"})
    b.write_text(json.dumps([{"rule": "R1", "file": "rule.txt", "old": "limit 9", "new": "limit 8"}]))
    code, out = py("prove/scripts/break_check.py", r, "--breaks", b, "--test", "sh t.sh")
    assert code == 1 and "must pass before anything is broken" in out


def test_doctor(repo, tmp_path):
    code, out = py("setup-repo/scripts/doctor.py", repo, "--json", CURSOR_HOME=str(tmp_path / "none"))
    d = json.loads(out)
    assert code == 0 and d["default_branch"] == "main"
    assert ("checkstyleMain" if d["build"] == "Gradle" else "checkstyle:checkstyle") in d["commands"]["All checks"]
    assert all("XML report found" in d["tools"][t] for t in ("Checkstyle", "PMD", "SpotBugs", "JaCoCo"))
    assert any("no '## DevFlow'" in t for t in d["todo"]) and any("Helpers not installed" in t for t in d["todo"])
