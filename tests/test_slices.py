"""slices.py: reports, tracing and undo tell the truth, and never touch the user's branch, index or commits."""
import subprocess

import pytest
from conftest import git, put, py
from test_story_check import page

SL = "story/scripts/slices.py"
A = "src/main/java/a/A.java"
STORY = page(Slices="| Slice | adds | Cases | Status |\n| --- | --- | --- | --- |\n| 1 | first | C1 | todo |\n| 2 | second | C2 | todo |").replace("Status: agree", "Status: build")


def out(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout


def junit_says(r, **res):
    bad = '<failure message="expected 409"/>'
    cases = "".join(f'<testcase classname="a.ATest" name="{m}">{"" if ok else bad}</testcase>' for m, ok in res.items())
    put(r, {"build/test-results/test/TEST-a.ATest.xml": f"<testsuite>{cases}</testsuite>"})


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "svc"
    put(r, {"build.gradle": "", "gradlew": "", ".gitignore": "build/\n", A: "class A {\n    int old;\n}\n", "gone.txt": "x\n", "docs/stories/P-1/story.md": STORY,
            "src/test/java/a/ATest.java": 'class ATest {\n    @Test\n    @DisplayName("P-1 C1 x")\n    void one() {}\n\n    @Test @DisplayName("P-1 C2 y") void two() {}\n}\n'})
    git(r, "init", "-qb", "main")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "before the story")
    assert py("story/scripts/story_check.py", "approve", r / "docs/stories/P-1", "contract")[0] == 0
    return r


def two_slices(r):
    d = r / "docs/stories/P-1"
    assert py(SL, "start", d, "1")[0] == 0
    put(r, {A: "class A {\n    int old;\n    int one;\n}\n", "src/main/java/a/New.java": "class New {}\n"})
    junit_says(r, one=True, two=False)
    code, o = py(SL, "save", d, "1")
    assert code == 0, o
    assert py(SL, "start", d, "2")[0] == 0
    put(r, {A: "class A {\n    int old;\n    int one;\n    int two;\n}\n", "src/main/java/a/Two.java": "class Two {}\n"})
    (r / "gone.txt").unlink()
    junit_says(r, one=True, two=True)
    code, o2 = py(SL, "save", d, "2")
    assert code == 0, o2
    return d, o, o2


def test_report_has_the_facts_and_the_pace(repo):
    d, one, two = two_slices(repo)
    assert "Files (2)" in one and "A.java · changed · +1 -0" in one and "New.java · new" in one
    assert "| C1 | 1 → 2 | passed | src/test/java/a/ATest.java:4 |" in one
    assert "stop and wait" in one and "Last slice" in two and "gone.txt · deleted" in two
    text = (d / "story.md").read_text()
    assert "| 1 | first | C1 | done |" in text and "slice 2 saved: 4 files" not in text and "slice 2 saved: 3 files, C2 passed" in text
    assert py("story/scripts/story_check.py", "check", d, "--for", "prove")[0] == 0, "progress keeps the approval"


def test_pace_approvals_goes_on(repo):
    f = repo / "docs/stories/P-1/story.md"
    f.write_text(f.read_text().replace("- Status: build", "- Status: build\n- Pace: approvals"))
    assert "and go on" in two_slices(repo)[1]


def test_save_refuses_a_failing_or_missing_test(repo):
    d = repo / "docs/stories/P-1"
    py(SL, "start", d, "2")
    junit_says(repo, one=True, two=False)
    code, o = py(SL, "save", d, "2")
    assert code == 1 and "C2: FAILED: expected 409" in o
    assert "| 2 | second | C2 | doing |" in (d / "story.md").read_text()


def test_branch_index_and_commits_are_untouched(repo):
    put(repo, {"staged.txt": "s\n"})
    git(repo, "add", "staged.txt")
    head, staged = out(repo, "rev-parse", "HEAD"), out(repo, "diff", "--cached")
    d, _, _ = two_slices(repo)
    assert py(SL, "back", d, "1", "--yes")[0] == 0
    assert (out(repo, "rev-parse", "HEAD"), out(repo, "diff", "--cached")) == (head, staged)
    assert out(repo, "branch", "--format=%(refname:short)").split() == ["main"]


def test_why(repo):
    d, _, _ = two_slices(repo)
    o = py(SL, "why", d, "A.java:4")[1]
    assert "Slice 2: second" in o and "Case C2" in o and 'S1 "a"' in o
    assert "Slice 1: first" in py(SL, "why", d, "A.java:3")[1]
    assert "before the story" in py(SL, "why", d, "A.java:2")[1]
    put(repo, {A: (repo / A).read_text().replace("int two;", "int mine;")})
    assert "maybe by hand" in py(SL, "why", d, "A.java:4")[1]
    assert "no line 99" in py(SL, "why", d, "A.java:99")[1]


def test_back_shows_first_then_undoes_and_keeps_a_copy(repo):
    d, _, _ = two_slices(repo)
    put(repo, {"mine.txt": "by hand\n"})
    code, o = py(SL, "back", d, "1")
    assert code == 0 and "Nothing was changed" in o and "mine.txt · will be deleted" in o and "gone.txt · comes back" in o
    assert (repo / "mine.txt").exists()
    code, o = py(SL, "back", d, "1", "--yes")
    assert code == 0, o
    assert "int two" not in (repo / A).read_text() and "int one" in (repo / A).read_text()
    assert (repo / "gone.txt").exists() and not (repo / "src/main/java/a/Two.java").exists() and not (repo / "mine.txt").exists()
    text = (d / "story.md").read_text()
    assert "| 1 | first | C1 | done |" in text and "| 2 | second | C2 | todo |" in text
    kept = o.split("refs/devflow/")[1].split()[0]
    assert out(repo, "show", f"refs/devflow/{kept}:mine.txt") == "by hand\n"
    assert py(SL, "back", d, "start", "--yes")[0] == 0 and "int one" not in (repo / A).read_text()


def test_changes_by_hand_and_notes_are_shown_at_the_start(repo):
    d = repo / "docs/stories/P-1"
    py(SL, "start", d, "1")
    junit_says(repo, one=True)
    py(SL, "save", d, "1")
    put(repo, {A: "class A {\n    int mine;\n}\n"})
    py(SL, "note", d, "C2 must be 409")
    o = py(SL, "start", d, "2")[1]
    assert "A.java" in o and "C2 must be 409" in o
    junit_says(repo, one=True, two=True)
    o = py(SL, "save", d, "2")[1]
    assert "Files (0)" in o, "the user's edit is not reported as the slice's work"
    assert "by hand" in py(SL, "why", d, "A.java:2")[1]
    assert "notes.md" in py("story/scripts/story_check.py", "check", d, "--for", "prove")[1]


def test_two_chats_do_not_build_at_once(repo):
    d = repo / "docs/stories/P-1"
    py(SL, "start", d, "1")
    code, o = py(SL, "start", d, "2")
    assert code == 1 and "another chat" in o
    assert py(SL, "start", d, "1")[0] == 0, "the same slice may be picked up again"


def test_where(repo):
    d = repo / "docs/stories/P-1"
    o = py(SL, "where", repo)[1]
    assert "Left:\n- 1 first" in o and "1. next" in o
    py(SL, "start", d, "1")
    put(repo, {A: "class A {}\n"})
    before = (d / "story.md").read_text()
    o = py(SL, "where", repo)[1]
    assert "Working on slice 1 since" in o and "Changed so far: A.java" in o and "1. next" not in o
    assert (d / "story.md").read_text() == before
    f = d / "story.md"
    f.write_text(f.read_text().replace("| C1 | R1 | 1 | 2 |", "| C1 | R1 | 1 | 9 |"))
    assert "Your approval again" in py(SL, "where", repo, "p-1")[1]


def test_debug_gives_place_and_commands(repo):
    d, _, _ = two_slices(repo)
    o = py(SL, "debug", d, "c2")[1]
    assert "src/test/java/a/ATest.java:6" in o and "./gradlew test --tests 'ATest.two' --debug-jvm" in o and "A.java:4" in o
    put(repo, {"AGENTS.md": "| Some tests | `mvn test -Dtest='<TestClass>'` |\n"})
    assert "mvn test -Dtest='ATest#two' -Dmaven.surefire.debug" in py(SL, "debug", d, "C2")[1]


def test_clean_only_when_done(repo):
    d, _, _ = two_slices(repo)
    assert py(SL, "clean", d)[0] == 1
    f = d / "story.md"
    f.write_text(f.read_text().replace("Status: build", "Status: done"))
    assert py(SL, "clean", d)[0] == 0 and not out(repo, "for-each-ref", "refs/devflow")


def test_touches_follows_the_page(repo):
    d, _, _ = two_slices(repo)
    o = py(SL, "touches", d, "C2")[1]
    assert "Case C2: 2 → 3 · passed" in o and "C1" in o and "same rule, check it too" in o
    assert "opened again: slice 1 first; slice 2 second" in o
    f = d / "story.md"
    t = f.read_text().replace("| S2 | b | not testable: only background |", "| S2 | b | Q1 |").replace("| R1 | a | S1 |", "| R1 | a | S1 |\n| R2 | b | S2 |")
    t = t.replace("| C2 | R1 |", "| C2 | R2 |").replace("| Blocking |\n| --- | --- | --- | --- |", "| Blocking |\n| --- | --- | --- | --- |\n| Q1 | what? | | |")
    f.write_text(t.replace("| 2 | second | C2 | done |", "| 2 | second | C2 | todo |"))
    before = f.read_text()
    o = py(SL, "touches", d, "Q1")[1]
    assert "Rule R2" in o and "Case C2" in o and "Case C1" not in o and "built the new way: slice 2" in o and "Not reached: slice 1" in o
    assert f.read_text() == before
    assert "not in story.md: C9" in py(SL, "touches", d, "C9")[1]


def test_a_note_left_during_a_slice_is_shown_when_it_ends(repo):
    d = repo / "docs/stories/P-1"
    py(SL, "start", d, "1")
    py(SL, "note", d, "customer means the company")
    junit_says(repo, one=True)
    o = py(SL, "save", d, "1")[1]
    assert "customer means the company" in o and "before anything else" in o


def test_a_built_slice_can_be_opened_again(repo):
    d, _, _ = two_slices(repo)
    assert py(SL, "start", d, "1")[0] == 0
    assert "| 1 | first | C1 | doing |" in (d / "story.md").read_text()
    assert py(SL, "save", d, "1")[0] == 0


def test_welcome_in_a_repo_without_stories(tmp_path):
    code, o = py(SL, "where", tmp_path)
    assert code == 0 and "Welcome to DevFlow" in o and "- /story " in o and "/setup-repo" in o
    put(tmp_path, {"AGENTS.md": "# Mine\n\n## DevFlow\n"})
    o = py(SL, "where", tmp_path)[1]
    assert "Welcome to DevFlow" in o and "/setup-repo" not in o
    assert sorted(p.name for p in tmp_path.iterdir()) == ["AGENTS.md"], "it writes nothing"


def test_no_welcome_once_there_is_a_story(repo):
    assert "Welcome" not in py(SL, "where", repo)[1]
