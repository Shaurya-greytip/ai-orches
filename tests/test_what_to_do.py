"""/what-to-do: done, pending and options come from the files, for every flow and every awkward state."""
import os
import re
import shutil

import pytest

from conftest import SET, SKILLS, flow_state, py, run, write

SCRIPT = os.path.join(SKILLS, "what-to-do", "scripts", "what_to_do.py")
EX = os.path.join(SET, "examples", "billing-dry-run", "docs")
GATES = ("p05", "p06", "p08", "p10", "p11", "p17")


def ask(repo, *args):
    code, out = py(SCRIPT, str(repo), *args)
    assert "Traceback" not in out, out
    return code, out


def section(out, title):
    m = re.search(rf"^{re.escape(title)}.*?\n(.*?)(?=\n\n|\Z)", out, flags=re.M | re.S)
    return m.group(1) if m else ""


def story(repo, last, nxt, approved, green=0, stage="implementing", drop=(), extra=""):
    """PROJ-42 rewound: history kept up to `last`, the first `approved` gates approved."""
    t = repo / "docs" / "tdd" / "PROJ-42"
    shutil.copytree(os.path.join(EX, "tdd", "PROJ-42"), t)
    text = (t / "state.md").read_text()
    head, hist = text.split("## History")
    kept = []
    for line in hist.splitlines():
        if line.startswith("2026-"):
            kept.append(line)
            if f"| {last} |" in line:
                break
    head = re.sub(r"^stage: \w[\w-]*", f"stage: {stage}", head, flags=re.M)
    head = re.sub(r"^nextTodo: .*$", f"nextTodo: {nxt}", head, flags=re.M)
    head = re.sub(r"^  green: \d+", f"  green: {green}", head, flags=re.M)
    for g in GATES[approved:]:
        head = re.sub(rf"^  {g}: approved.*$", f"  {g}: pending", head, flags=re.M)
    if approved < 2:
        head = head.replace("locked: true", "locked: false").replace("approvedTcCount: 9", "approvedTcCount: 0")
    (t / "state.md").write_text(head + "## History\n\n" + "\n".join(kept) + "\n" + extra)
    for f in drop:
        (t / f).unlink()
    return t


def test_mid_slice_shows_done_pending_and_next(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    code, out = ask(git_repo)
    assert code == 0 and "Phase 4 of 5: Build · Done 14 of 23 · Pending 9 · Tests GREEN 2 of 9" in out, out
    assert "lf-02-validation" in section(out, "DONE") and "lf-03" not in section(out, "DONE")
    assert "lf-03-fee-periods  ← next" in section(out, "PENDING"), out
    assert "Waiting on you:  nothing" in out and "Check first" not in out
    assert re.search(r"1\. next +run lf-03-fee-periods", out)
    assert "run lf-03-fee-periods to lf-04-gold-exemption" in out
    assert "/requirement-changed PROJ-42" in out


def test_green_count_that_history_does_not_support_is_flagged(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=8)
    _, out = ask(git_repo)
    assert "state.md says 8 of 9 tests are GREEN, but its last History line says 2" in out, out


def test_skipped_step_is_pending_and_offered_first(git_repo):
    story(git_repo, "lf-02-validation", "lf-04-gold-exemption", 5, green=2)
    _, out = ask(git_repo)
    assert "lf-03-fee-periods before it is not recorded as finished" in out, out
    assert "lf-03-fee-periods  ← next" in section(out, "PENDING")
    assert re.search(r"1\. proceed to lf-03-fee-periods", out)


def test_gate_not_shown_yet(git_repo):
    story(git_repo, "p07-impl-plan", "p08-plan-review-gate", 2, stage="planning", drop=["06-tc-mapping.md"])
    _, out = ask(git_repo)
    assert "Phase 3 of 5: Plan and RED · Done 7 of 23" in out and re.search(r"1\. next +show p08-plan-review-gate for your review \(05-plan.md\)", out), out


def test_written_gate_waits_for_approval_and_nothing_after_it_counts(git_repo):
    # the implementer moves nextTodo on by itself after p10; the gate still has to be approved
    story(git_repo, "p10-tc-mapping", "p11-red-baseline", 3, stage="test-suite")
    _, out = ask(git_repo)
    assert 'Waiting on you:  your "approved" for p10-tc-mapping (read 06-tc-mapping.md)' in out, out
    assert re.search(r"1\. approved +pass p10-tc-mapping", out) and "Check first" not in out


def test_story_before_the_plan_says_slices_are_unknown(git_repo):
    story(git_repo, "p02-recon", "p03-test-strategy", 0, stage="recon",
          drop=["03-test-cases.md", "04-lock-ledger.md", "05-plan.md", "06-tc-mapping.md"])
    _, out = ask(git_repo)
    assert "Phase 2 of 5: Test cases · Done 2 · Pending 16 + preflight, scaffold and slices" in out, out
    assert "/requirement-changed" not in out and "Tests GREEN" not in out


def test_brand_new_ticket_starts_at_p01_with_all_five_phases(git_repo):
    template = open(os.path.join(SKILLS, "feature", "references", "state-template.md"), encoding="utf-8").read()
    write(git_repo / "docs/tdd/PROJ-123/state.md", template)
    _, out = ask(git_repo)
    assert "Phase 1 of 5: Understand · Done 0 · Pending 18" in out and "p01-contract  ← next" in out, out
    assert "Check first" not in out and re.search(r"1\. next +run p01-contract", out), out
    assert [l.split()[0] for l in section(out, "PENDING").splitlines()] == ["1", "2", "3", "4", "5"], out


QUESTIONS = """
## Open questions

- Q1 (waiting for finance): Do GOLD customers get it too?
- Q2: Do weekends count?
- Q3 (deferred): Can the 2% change per country?
- Q4:

## Answered questions

- Q5: Does day 10 count? → yes (user, 2026-12-23) → BR-007
"""


def test_open_questions_wait_on_the_user_until_the_test_case_review(git_repo):
    """Found by the phase 1 eval: 'Waiting on you: nothing' with eight questions open."""
    t = story(git_repo, "p02-recon", "p03-test-strategy", 0, stage="recon",
              drop=["03-test-cases.md", "04-lock-ledger.md", "05-plan.md", "06-tc-mapping.md"])
    (t / "01-contract.md").write_text("# Contract\n" + QUESTIONS)
    _, out = ask(git_repo)
    assert "Waiting on you:  2 open questions in 01-contract.md, to close before p05" in out, out
    assert "Q1 (waiting for finance): Do GOLD" in out and "Q2: Do weekends count?" in out
    assert "Q3" not in out and "Q4" not in out and "Q5" not in out, "deferred, empty and answered ones do not wait"
    assert re.search(r"2\. Q2: <your answer>", out), "offer one the user can answer now, not the one finance has"


def test_questions_do_not_show_once_the_test_cases_are_approved(git_repo):
    t = story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    (t / "01-contract.md").write_text("# Contract\n" + QUESTIONS)
    assert "open question" not in ask(git_repo)[1]


def test_empty_contract_template_has_no_open_question(git_repo):
    t = story(git_repo, "p01-contract", "p02-recon", 0, stage="contract",
              drop=["02-recon.md", "03-test-cases.md", "04-lock-ledger.md", "05-plan.md", "06-tc-mapping.md"])
    shutil.copy(os.path.join(SKILLS, "feature", "references", "contract-template.md"), t / "01-contract.md")
    assert "Waiting on you:  nothing" in ask(git_repo)[1]


def test_long_results_are_cut(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2, extra=f"2026-12-14 | lf-02-validation | DONE {'x' * 300} | 2/9 |\n")
    assert max(len(l) for l in ask(git_repo)[1].splitlines() if l.startswith("Last done")) < 150


def test_step_sent_back_by_a_review_runs_again(git_repo):
    t = story(git_repo, "p15-adversarial", "p14-traceability", 5, green=9, stage="review")
    _, out = ask(git_repo)
    assert "p14-traceability" in section(out, "PENDING") and "p15-adversarial" in section(out, "PENDING"), out
    assert "p13-regression" in section(out, "DONE") and (t / "state.md").exists()


def test_blocked_step_is_not_done(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2,
          extra="2026-12-14 | lf-03-fee-periods | BLOCKED: no database | 2/9 |\n")
    _, out = ask(git_repo)
    assert "Done 14 of 23" in out and "lf-03-fee-periods is blocked" in out, out


def test_open_question_from_a_subagent_comes_first(git_repo):
    t = story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    p = t / "state.md"
    p.write_text(p.read_text().replace("lastRun:                   # set by the main chat when a subagent returns NEEDS_DECISION\n  todo: none",
                                       "lastRun:\n  todo: lf-03-fee-periods"))
    _, out = ask(git_repo)
    assert "Waiting on you:  your answer to a question from lf-03-fee-periods" in out, out


def test_bug_in_progress(git_repo):
    write(git_repo / "docs/tdd/BUG-9/state.md", """
        # State
        ```yaml
        ticket: BUG-9
        flow: tdd
        type: bugfix
        title: wrong total
        stage: bug-root-cause
        nextTodo: b2-root-cause
        ```
        ## History
        2026-12-14 | b1-repro | fails for the reported reason
        """)
    _, out = ask(git_repo)
    assert "BUG-9 · TDD bug · wrong total" in out and "Done 1 of 4 · Pending 3" in out and "Phase" not in out, out
    assert "run b2" not in out.replace("run b2-root-cause", "", 1)


def test_queue_flows_use_the_queue_and_name_the_waiting_gate(git_repo):
    rows = [("r01-goal", True, "approved 2026-12-13"), ("r02-recon", False, "done"), ("r03-baseline", False, "done"),
            ("r04-safety-net", False, "done"), ("r05-net-gate", True, "done"), ("r06-plan", True, "pending")]
    write(git_repo / "docs/refactor/T-1/state.md",
          flow_state("refactor", rows, "r05-net-gate", "safety-net", {"netTests": 14, "netGreen": 14}))
    _, out = ask(git_repo)
    assert "Done 4 of 6 · Pending 2 · Safety net GREEN 14 of 14" in out, out
    assert 'your "approved" for r05-net-gate (read 03-safety-net.md)' in out


def test_several_open_items_are_short_and_use_full_commands(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    write(git_repo / "docs/incident/INC-1/state.md",
          flow_state("incident", [("i01-triage", False, "done"), ("i02-evidence", False, "pending")], "i02-evidence", "evidence",
                     {"severity": "SEV2", "status": "open"}).replace("id: T-1", "id: INC-1"))
    _, out = ask(git_repo)
    assert out.index("INC-1 · Incident") < out.index("PROJ-42 · TDD story"), "production first"
    assert "\nDONE" not in out and "/feature PROJ-42" in out and "/incident INC-1" in out, out
    assert not re.search(r"\d\. next ", out), "a bare next is ambiguous with two open items"
    code, one = ask(git_repo, "proj-42")
    assert code == 0 and "\nPENDING" in one and "INC-1" not in one and not re.search(r"\d\. next ", one), one


def test_uncommitted_work_offers_commit(git_repo):
    story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    assert re.search(r"\d\. commit +save the last finished step \(\d+ changed files", ask(git_repo)[1])
    run(["git", "-C", str(git_repo), "add", "-A"])
    run(["git", "-C", str(git_repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"])
    assert not re.search(r"\d\. commit ", ask(git_repo)[1])


def test_empty_repo_and_unknown_id(git_repo):
    code, out = ask(git_repo)
    assert code == 0 and "Nothing is recorded in this repo yet" in out and "/setup-repo" in out, out
    code, out = ask(git_repo, "NOPE-1")
    assert code == 1 and "No work item 'NOPE-1'" in out


def test_unreadable_state_is_named_not_hidden(git_repo):
    write(git_repo / "docs/tdd/X-1/state.md", "# notes only\n")
    _, out = ask(git_repo)
    assert "Could not read docs/tdd/X-1/state.md" in out


@pytest.mark.parametrize("flow,item", [(f, i) for f in ("tdd", "refactor", "spike", "review", "incident")
                                       for i in sorted(os.listdir(os.path.join(EX, f))) if not i.startswith(".")])
def test_finished_examples_are_fully_done(git_repo, flow, item):
    shutil.copytree(os.path.join(EX, flow, item), git_repo / "docs" / flow / item)
    code, out = ask(git_repo, item)
    assert code == 0 and "Pending 0" in out and "FINISHED" in out and "Check first" not in out, out


def test_changes_no_file(git_repo):
    t = story(git_repo, "lf-02-validation", "lf-03-fee-periods", 5, green=2)
    before = {f: f.read_bytes() for f in git_repo.rglob("*") if f.is_file() and ".git" not in f.parts}
    ask(git_repo)
    assert {f: f.read_bytes() for f in git_repo.rglob("*") if f.is_file() and ".git" not in f.parts} == before and t.is_dir()


def test_every_offered_command_exists():
    src = open(SCRIPT, encoding="utf-8").read()
    names = set(re.findall(r'"/([a-z-]+)', src)) | set(re.findall(r'f"/([a-z-]+)', src))
    missing = [n for n in names if not os.path.isfile(os.path.join(SKILLS, n, "SKILL.md"))]
    assert names and not missing, missing
