"""story_check.py: nothing lost between story, rules, cases and slices; approvals stop fitting when the page changes."""
import re

import pytest
from conftest import SKILLS, put, py
from story_check import GRID

HEAD = """# P-1: t

- Kind: new behaviour
- Size: normal
- Status: agree
- Contract approved: no
- Proof approved: no

## Goal

x

"""


def page(**change):
    grid = "\n".join(f"| {g} | {'C1' if g == 'Limits' else 'n/a: it cannot happen here'} |" for g in GRID)
    s = {
        "Story": "| S | says | Becomes |\n| --- | --- | --- |\n| S1 | a | R1 |\n| S2 | b | not testable: only background |",
        "Rules": "| Rule | must | From |\n| --- | --- | --- |\n| R1 | a | S1 |",
        "Contract": "POST /x",
        "Edge cases": f"| Kind | POST /x |\n| --- | --- |\n{grid}",
        "Cases": "| Case | Rule | When | Then |\n| --- | --- | --- | --- |\n| C1 | R1 | 1 | 2 |\n| C2 | R1 | 2 | 3 |",
        "Second list": "Nothing new",
        "Impact": "none found, 0 unresolved",
        "Questions": "| Q | Question | Answer | Blocking |\n| --- | --- | --- | --- |",
        "Slices": "| Slice | adds | Cases | Status |\n| --- | --- | --- | --- |\n| 1 | a | C1-C2 | todo |",
    }
    s.update({k.replace("_", " "): v for k, v in change.items()})
    return HEAD + "\n\n".join(f"## {k}\n\n{v}" for k, v in s.items()) + "\n"


def check(tmp_path, text, stage="agree"):
    put(tmp_path, {"P-1/story.md": text})
    return py("story/scripts/story_check.py", "check", tmp_path / "P-1", "--for", stage)


def test_complete_page_passes(tmp_path):
    assert check(tmp_path, page()) == (0, "P-1: complete for 'agree'\n")


BASE = page()
BAD = [
    (BASE.replace("| S2 | b | not testable: only background |", "| S2 | b | |"), "S2 becomes nothing"),
    (BASE.replace("not testable: only background", "not testable"), "S2 becomes nothing"),
    (BASE.replace("| S1 | a | R1 |", "| S1 | a | R1, R9 |"), "R9, which does not exist"),
    (BASE.replace("| R1 | a | S1 |", "| R1 | a | S1 |\n| R2 | b | |"), "R2 has no sentence behind it"),
    (BASE.replace("| R1 | a | S1 |", "| R1 | a | S1 |\n| R2 | b | assumed: usual |"), "R2 has no case"),
    (BASE.replace("| Money | n/a: it cannot happen here |", "| Money | |"), "Money / POST /x needs a case"),
    (BASE.replace("| Money | n/a: it cannot happen here |", "| Money | n/a |"), "Money / POST /x needs a case"),
    (BASE.replace("| Money | n/a: it cannot happen here |", "| Money | C7 |"), "points to C7"),
    (BASE.replace("| Money | n/a: it cannot happen here |\n", ""), "the row 'Money' is missing"),
    (BASE.replace("| C2 | R1 | 2 | 3 |", "| C2 | R1 | 2 | |"), "C2 needs both"),
    (BASE.replace("Nothing new", ""), "second list is empty"),
    (BASE.replace("none found, 0 unresolved", "<!-- x -->"), "impact is empty"),
]


@pytest.mark.parametrize("text,want", BAD, ids=[w for _, w in BAD])
def test_gaps_are_named(tmp_path, text, want):
    code, out = check(tmp_path, text)
    assert code == 1 and want in out, out


def test_untouched_template_fails():
    import tempfile
    from pathlib import Path
    d = Path(tempfile.mkdtemp())
    code, out = check(d, (SKILLS / "story/templates/story.md").read_text())
    assert code == 1 and "placeholder" in out


def test_approval_and_change_after_it(tmp_path):
    code, out = check(tmp_path, page(), "build")
    assert code == 1 and "not approved" in out
    f = tmp_path / "P-1/story.md"
    code, out = py("story/scripts/story_check.py", "approve", tmp_path / "P-1", "contract")
    assert code == 0 and re.search(r"yes \d{4}-\d\d-\d\d #\w{8}", out)
    go = lambda: py("story/scripts/story_check.py", "check", tmp_path / "P-1", "--for", "build")
    assert go()[0] == 0
    f.write_text(f.read_text().replace("| todo |", "| done |"))
    assert go()[0] == 0, "progress must not undo the approval"
    f.write_text(f.read_text().replace("| C1 | R1 | 1 | 2 |", "| C1 | R1 | 1 | 5 |"))
    code, out = go()
    assert code == 1 and "changed after the approval" in out
    put(tmp_path, {"docs/stories/P-1/story.md": f.read_text().replace("Status: agree", "Status: build")})
    assert "your approval again: it changed" in py("story/scripts/story_check.py", "status", tmp_path)[1]


def test_cannot_approve_an_incomplete_page(tmp_path):
    put(tmp_path, {"P-1/story.md": page(Impact="")})
    code, out = py("story/scripts/story_check.py", "approve", tmp_path / "P-1", "contract")
    assert code == 1 and "Fix these first" in out and "approved: no" in (tmp_path / "P-1/story.md").read_text()


def test_build_needs_answers_confirmations_and_every_case_once(tmp_path):
    t = page(Questions="| Q | Question | Answer | Blocking |\n| --- | --- | --- | --- |\n| Q1 | what? | | |",
             Slices="| Slice | adds | Cases | Status |\n| --- | --- | --- | --- |\n| 1 | a | C1 | todo |")
    t = t.replace("| R1 | a | S1 |", "| R1 | a | S1 |\n| R2 | b | assumed: usual |").replace("| C2 | R1 |", "| C2 | R2 |")
    _, out = check(tmp_path, t, "build")
    assert "Q1 is not answered" in out and "R2 is assumed and nobody confirmed it" in out and "C2 is in 0 slices" in out


def test_only_a_small_change_skips_the_approval(tmp_path):
    t = page().replace("Contract approved: no", "Contract approved: not needed: small")
    assert "needs approval" in check(tmp_path, t, "build")[1]
    assert check(tmp_path, t.replace("Size: normal", "Size: small"), "build")[0] == 0


def test_done_needs_breaks_that_were_caught(tmp_path):
    proof = "# Proof\n\n## Deliberate breaks\n\n| Rule | What | Result | Noticed by |\n| --- | --- | --- | --- |\n| R1 | `>` | **not caught** | - |\n"
    put(tmp_path, {"P-1/proof.md": proof})
    t = page().replace("| todo |", "| done |")
    assert "was not caught" in check(tmp_path, t, "done")[1]
    put(tmp_path, {"P-1/proof.md": proof.replace("**not caught**", "yes")})
    put(tmp_path, {"P-1/story.md": t})
    for what in ("contract", "proof"):
        assert py("story/scripts/story_check.py", "approve", tmp_path / "P-1", what)[0] == 0
    code, out = py("story/scripts/story_check.py", "check", tmp_path / "P-1", "--for", "done")
    assert code == 0, out


def test_status_lists_stories(tmp_path):
    put(tmp_path, {"docs/stories/P-1/story.md": page()})
    out = py("story/scripts/story_check.py", "status", tmp_path)[1]
    assert "| P-1 | new behaviour | agree | 0 of 1 | your approval of the contract |" in out
