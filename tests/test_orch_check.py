"""orch_check.py: queue order, gates, artifacts, repo and each flow's invariants."""
import pytest

from conftest import ORCH_CHECK, flow_state, progress, py, write

RF = [("r01-goal", 1), ("r02-recon", 0), ("r03-baseline", 0), ("r04-safety-net", 0), ("r05-net-gate", 1),
      ("r06-plan", 1), ("bil-01-extract-quote", 0), ("bil-02-move-discount", 0), ("r90-equivalence", 0),
      ("r91-verify", 1), ("r95-learnings", 0), ("r99-close", 0)]
RF_ART = ["01-goal.md", "02-recon.md", "03-safety-net.md", "04-plan.md"]
RF_OK = {"netTests": "40", "netGreen": "40", "behaviorChanges": "0"}
SP = [("s01-question", 1), ("s02-prior-art", 0), ("s03-experiments", 1), ("cache-01-redis", 0),
      ("cache-02-caffeine", 0), ("s90-findings", 1), ("s95-learnings", 0), ("s99-dispose", 0)]
SP_ART = ["01-question.md", "02-prior-art.md", "03-experiments.md", "04-findings.md"]
RV = [("v01-context", 0), ("v02-recon", 0), ("v03-build", 0), ("v04-review", 0), ("v05-comments", 1),
      ("v06-post", 1), ("v95-learnings", 0), ("v99-close", 0)]
RV_ART = ["01-context.md", "02-recon.md", "03-build.md", "04-findings.md", "05-comments.md"]
IN = [("i01-triage", 0), ("i02-evidence", 0), ("i03-mitigate", 1), ("inc-01-revert", 0), ("i04-stabilized", 0),
      ("i05-root-cause", 0), ("i06-fix", 0), ("i07-postmortem", 1), ("i95-learnings", 0), ("i99-close", 0)]
IN_ART = ["01-incident.md", "02-evidence.md", "03-mitigation.md", "04-root-cause.md"]
PM_OK = ("# PM\n\n## Action items\n\n| Action | Type | Owner | Due | Ticket |\n| --- | --- | --- | --- | --- |\n"
         "| Add timeout | prevent | Asha | 2026-12-20 | OPS-1 |\n")


def check(git_repo, flow, text, artifacts=(), extra=None, name="T-1"):
    d = git_repo / "docs" / flow / name
    write(d / "state.md", text.replace("repo: REPO", f"repo: {git_repo}"))
    for a in artifacts:
        write(d / a, "x\n")
    for f, body in (extra or {}).items():
        write(d / f, body)
    return py(ORCH_CHECK, str(d))


def with_status(rows, todo, status, gate=None):
    return [(t, g if gate is None or t != todo else gate, status if t == todo else s) for t, g, s in rows]


# --- valid states -----------------------------------------------------------------------------

@pytest.mark.parametrize("flow,spec,upto,nxt,stage,fd,arts,prefix,extra", [
    ("refactor", RF, 7, "bil-02-move-discount", "refactoring", RF_OK, RF_ART, "bil", None),
    ("refactor", RF, 0, "r01-goal", "goal", {}, [], "bil", None),
    ("spike", SP, 8, "none", "done", {"timeboxExperiments": "3", "merged": "never", "disposed": "deleted"}, SP_ART, "cache", None),
    ("review", RV, 6, "v95-learnings", "learnings", {"posted": "yes"}, RV_ART, "pr812", None),
    ("incident", IN, 8, "i95-learnings", "learnings", {"severity": "SEV2", "stabilizedAt": "2026-12-13T10:42Z"},
     IN_ART, "inc", {"05-postmortem.md": PM_OK}),
])
def test_valid_states_pass_clean(git_repo, flow, spec, upto, nxt, stage, fd, arts, prefix, extra):
    code, out = check(git_repo, flow, flow_state(flow, progress(spec, upto), nxt, stage, fd, prefix=prefix), arts, extra)
    assert code == 0, out
    assert "0 warning(s)" in out, out


def test_skipped_rows_are_finished(git_repo):
    rows = with_status(with_status(progress(RV, 8), "v03-build", "skipped: CI passing, quick review"),
                       "v06-post", "skipped: reviewer posts by hand")
    code, out = check(git_repo, "review", flow_state("review", rows, "none", "done", {"posted": "no", "worktree": "removed"}, prefix="pr812"),
                      [a for a in RV_ART if a != "03-build.md"])
    assert code == 0, out


# --- engine rules -----------------------------------------------------------------------------

@pytest.mark.parametrize("case,mutate,must", [
    ("gate bypassed", lambda r: progress(RF, 7, gate_status="done"), "work went past a gate"),
    ("out of order", lambda r: with_status(r, "r90-equivalence", "done"), "one todo at a time"),
    ("bad status word", lambda r: with_status(r, "r02-recon", "finished"), "is not pending"),
    ("unknown id", lambda r: r[:1] + [("random-step", False, "pending")] + r[1:], "neither a fixed"),
    ("missing fixed todo", lambda r: [x for x in r if x[0] != "r95-learnings"], "r95-learnings missing"),
    ("gate unmarked", lambda r: with_status(r, "r06-plan", "approved 2026-12-13", gate=False), "must be marked ★"),
    ("duplicate id", lambda r: r + [("r99-close", False, "pending")], "duplicate todo ids"),
])
def test_engine_rules(git_repo, case, mutate, must):
    rows = mutate(progress(RF, 7))
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "bil-02-move-discount", "refactoring", RF_OK, prefix="bil"),
                      RF_ART + ["05-review.md"])
    assert code == 1, out
    assert must in out, out


def test_wrong_next_todo(git_repo):
    code, out = check(git_repo, "refactor", flow_state("refactor", progress(RF, 7), "r90-equivalence", "refactoring", RF_OK, prefix="bil"), RF_ART)
    assert code == 1 and "first unfinished" in out, out


def test_variable_step_outside_its_block(git_repo):
    rows = progress(RF, 3)
    rows.insert(1, ("bil-09-early", False, "pending"))
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "r04-safety-net", "safety-net", RF_OK, prefix="bil"), RF_ART)
    assert code == 1 and "outside its block" in out, out


def test_missing_artifact(git_repo):
    code, out = check(git_repo, "refactor", flow_state("refactor", progress(RF, 7), "bil-02-move-discount", "refactoring", RF_OK, prefix="bil"), RF_ART[:2])
    assert code == 1 and "04-plan.md is missing" in out, out


def test_repo_mismatch(git_repo):
    text = flow_state("refactor", progress(RF, 2), "r03-baseline", "recon", RF_OK, prefix="bil", repo="/somewhere/else")
    code, out = check(git_repo, "refactor", text, RF_ART)
    assert code == 1 and "repo:" in out, out


def test_repo_missing(git_repo):
    text = flow_state("refactor", progress(RF, 2), "r03-baseline", "recon", RF_OK, prefix="bil", repo="<absolute repo root>")
    code, out = check(git_repo, "refactor", text, RF_ART)
    assert code == 1 and "no repo:" in out, out


def test_batch_cannot_cross_a_gate(git_repo):
    text = flow_state("refactor", progress(RF, 4), "r05-net-gate", "safety-net", RF_OK, prefix="bil", batch="r04..r06")
    code, out = check(git_repo, "refactor", text, RF_ART)
    assert code == 1 and "batches stop at gates" in out, out


def test_history_line_missing_warns(git_repo):
    text = flow_state("refactor", progress(RF, 2), "r03-baseline", "recon", RF_OK, prefix="bil").replace("2026-12-13 | r02-recon | ok\n", "")
    code, out = check(git_repo, "refactor", text, RF_ART)
    assert code == 0 and "r02-recon is done but has no History line" in out, out


def test_tdd_state_is_redirected(git_repo):
    code, out = check(git_repo, "tdd", flow_state("tdd", progress(IN, 1), "x", "triage"))
    assert code == 1 and "tdd_check.py" in out


def test_usage_without_args():
    code, out = py(ORCH_CHECK)
    assert code == 2 and "Usage" in out


# --- flow invariants --------------------------------------------------------------------------

@pytest.mark.parametrize("fd,must", [
    ({"netTests": "40", "netGreen": "38"}, "safety net is RED"),
    ({"netTests": "0", "netGreen": "0", "behaviorChanges": "1"}, "changes no behavior"),
    ({}, "netTests / netGreen are not recorded"),
])
def test_refactor_invariants(git_repo, fd, must):
    code, out = check(git_repo, "refactor", flow_state("refactor", progress(RF, 7), "bil-02-move-discount", "refactoring", fd, prefix="bil"), RF_ART)
    assert code == 1 and must in out, out


def test_refactor_plan_without_steps(git_repo):
    spec = [r for r in RF if not r[0].startswith("bil-")]
    code, out = check(git_repo, "refactor", flow_state("refactor", progress(spec, 6), "r90-equivalence", "refactoring", RF_OK, prefix="bil"), RF_ART)
    assert code == 1 and "no refactoring steps" in out, out


@pytest.mark.parametrize("upto,nxt,fd,ok,must", [
    (5, "s90-findings", {"timeboxExperiments": "3", "merged": "yes"}, False, "never merged"),
    (8, "none", {"merged": "never", "disposed": "no"}, False, "disposed"),
    (5, "s90-findings", {"timeboxExperiments": "1", "merged": "never"}, True, "time box"),
])
def test_spike_invariants(git_repo, upto, nxt, fd, ok, must):
    stage = "done" if nxt == "none" else "findings"
    code, out = check(git_repo, "spike", flow_state("spike", progress(SP, upto), nxt, stage, fd, prefix="cache"), SP_ART)
    assert (code == 0) == ok and must in out, out


def test_review_posted_without_approval(git_repo):
    rows = with_status(progress(RV, 5), "v06-post", "pending")
    code, out = check(git_repo, "review", flow_state("review", rows, "v06-post", "post", {"posted": "yes"}, prefix="pr812"), RV_ART)
    assert code == 1 and "nothing is posted" in out, out


def test_review_closed_with_worktree_warns(git_repo):
    code, out = check(git_repo, "review", flow_state("review", progress(RV, 8), "none", "done", {"posted": "yes", "worktree": "/tmp/wt"}, prefix="pr812"), RV_ART)
    assert code == 0 and "still recorded" in out, out


@pytest.mark.parametrize("upto,nxt,stage,fd,extra,ok,must", [
    (1, "i02-evidence", "evidence", {"severity": "none"}, None, False, "SEV1"),
    (5, "i05-root-cause", "root-cause", {"severity": "SEV1", "stabilizedAt": "none"}, None, False, "stabilizedAt"),
    (8, "i95-learnings", "learnings", {"severity": "SEV2", "stabilizedAt": "t"}, {"05-postmortem.md": PM_OK.replace("| Asha |", "|  |")}, True, "without an owner"),
    (8, "i95-learnings", "learnings", {"severity": "SEV2", "stabilizedAt": "t"}, {"05-postmortem.md": "# PM\n"}, False, "Action items"),
])
def test_incident_invariants(git_repo, upto, nxt, stage, fd, extra, ok, must):
    code, out = check(git_repo, "incident", flow_state("incident", progress(IN, upto), nxt, stage, fd, prefix="inc"), IN_ART, extra)
    assert (code == 0) == ok and must in out, out


def test_incident_back_to_evidence(git_repo):
    """Mitigation failed: i02–i04 pending again, finished prep row skipped as superseded."""
    rows = progress(IN, 5)
    for t in ("i02-evidence", "i03-mitigate", "i04-stabilized"):
        rows = with_status(rows, t, "pending")
    rows = with_status(rows, "inc-01-revert", "skipped: superseded")
    code, out = check(git_repo, "incident", flow_state("incident", rows, "i02-evidence", "evidence", {"severity": "SEV1"}, prefix="inc"), IN_ART)
    assert code == 0, out


# --- gates: waiting vs bypassed (review finding #1) -------------------------------------------

def test_gate_waiting_for_approval_is_clean(git_repo):
    """A gate whose artifact is written but not yet approved: status done, nextTodo is the gate."""
    rows = with_status(progress(RF, 0), "r01-goal", "done")
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "r01-goal", "goal", {}, prefix="bil"), RF_ART[:1])
    assert code == 0, out
    assert "waiting for an explicit approval" in out


def test_gate_waiting_mid_flow_is_clean(git_repo):
    rows = with_status(progress(RF, 5), "r06-plan", "done")
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "r06-plan", "planning", RF_OK, prefix="bil"), RF_ART)
    assert code == 0, out


def test_bypassed_gate_is_caught_even_when_everything_is_done(git_repo):
    rows = with_status(progress(RV, 8), "v05-comments", "done")
    code, out = check(git_repo, "review", flow_state("review", rows, "none", "done", {"posted": "no", "worktree": "removed"}, prefix="pr812"), RV_ART)
    assert code == 1, out
    assert "gate v05-comments is not approved" in out


def test_moving_next_past_a_waiting_gate_is_caught(git_repo):
    rows = with_status(progress(RF, 0), "r01-goal", "done")
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "r02-recon", "recon", {}, prefix="bil"), RF_ART[:1])
    assert code == 1 and "first unfinished todo in the queue is 'r01-goal'" in out, out


# --- late steps and stages --------------------------------------------------------------------

def test_fix_step_after_review_resets_review(git_repo):
    rows = progress(RF, 9)                               # steps done, r90 done
    rows.insert(8, ("bil-03-fix-scale", False, "pending"))  # finding → new step before r90, r90 back to pending
    rows = with_status(rows, "r90-equivalence", "pending")
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "bil-03-fix-scale", "refactoring", RF_OK, prefix="bil"), RF_ART)
    assert code == 0 and "0 warning(s)" in out, out


def test_drop_pins_before_close(git_repo):
    rows = progress(RF, 11)
    rows.insert(11, ("bil-04-drop-pins", False, "pending"))
    code, out = check(git_repo, "refactor", flow_state("refactor", rows, "bil-04-drop-pins", "learnings", RF_OK, prefix="bil"),
                      RF_ART + ["05-review.md"])
    assert code == 0, out


def test_stage_mismatch_warns(git_repo):
    code, out = check(git_repo, "refactor", flow_state("refactor", progress(RF, 2), "r03-baseline", "goal", RF_OK, prefix="bil"), RF_ART)
    assert code == 0 and "set stage: safety-net" in out, out


@pytest.mark.parametrize("flow", ["refactor", "spike", "review", "incident"])
def test_unknown_stage_name_is_an_error(git_repo, flow):
    code, out = check(git_repo, flow, flow_state(flow, [("x-01-a", False, "pending")], "x-01-a", "invented-stage"))
    assert code == 1 and "invented-stage" in out


def test_incident_after_tdd_fix_bug_hands_back(git_repo):
    """b4 of /fixing-bugs-test-first marks i06 done and moves the incident on to the postmortem."""
    rows = progress(IN, 7)
    code, out = check(git_repo, "incident", flow_state("incident", rows, "i07-postmortem", "postmortem",
                      {"severity": "SEV2", "stabilizedAt": "2026-12-13T10:55Z", "bugTicket": "docs/tdd/INC-1-fix"}, prefix="inc"), IN_ART)
    assert code == 0 and "0 warning(s)" in out, out
