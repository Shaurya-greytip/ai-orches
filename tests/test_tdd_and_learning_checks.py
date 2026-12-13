"""tdd_check.py (TDD tickets) and learning_check.py (docs/solutions)."""
import os

import pytest

from conftest import LEARNING_CHECK, SKILLS, TDD_CHECK, py, write

TEMPLATE = os.path.join(SKILLS, "test-driven-ticket", "references", "state-template.md")


def ticket(git_repo, repo_line=None, stage=None):
    d = git_repo / "docs" / "tdd" / "PROJ-1"
    text = open(TEMPLATE).read()
    if repo_line is not None:
        text = text.replace("repo: <absolute repo root>", repo_line)
    if stage:
        text = text.replace("stage: contract ", f"stage: {stage} ")
    write(d / "state.md", text)
    return d


def test_repo_matches(git_repo):
    d = ticket(git_repo, f"repo: {git_repo}")
    write(d / "01-contract.md", "# Contract\n")
    code, out = py(TDD_CHECK, str(d))
    assert f"OK:    repo: {git_repo}" in out
    assert code == 0, out


def test_repo_mismatch_is_an_error(git_repo):
    d = ticket(git_repo, "repo: /elsewhere")
    write(d / "01-contract.md", "# Contract\n")
    code, out = py(TDD_CHECK, str(d))
    assert code == 1 and "fix repo: before any subagent runs" in out


def test_repo_placeholder_is_an_error(git_repo):
    d = ticket(git_repo)
    write(d / "01-contract.md", "# Contract\n")
    code, out = py(TDD_CHECK, str(d))
    assert code == 1 and "has no repo: line" in out


def test_missing_contract_at_contract_stage(git_repo):
    code, out = py(TDD_CHECK, str(ticket(git_repo, f"repo: {git_repo}")))
    assert code == 1 and "01-contract.md missing" in out


def test_bugfix_stages(git_repo):
    d = git_repo / "docs" / "tdd" / "BUG-1"
    write(d / "state.md", f"```yaml\nflow: tdd\nrepo: {git_repo}\ntype: bugfix\nstage: bug-fix\nnextTodo: b3-fix\n```\n")
    write(d / "bug.md", "# Bug\n## Report\n## Reproduction\n## Root cause\n")
    code, out = py(TDD_CHECK, str(d))
    assert code == 0, out
    write(d / "bug.md", "# Bug\n## Report\n## Reproduction\n")
    code, out = py(TDD_CHECK, str(d))
    assert code == 1 and "'Root cause'" in out


GOOD = """---
title: "Quote totals must round half-even per line, not on the sum"
date: 2026-12-10
module: "billing"
problem_type: logic_error
component: service_layer
severity: high
tags: ["rounding", "invoice"]
category: logic-errors
symptoms: ["invoice total off by one cent"]
root_cause: logic_error
resolution_type: code_fix
---

## Problem
Totals drifted.

## Symptoms
Off by a cent.

## What Didn't Work
Rounding the sum.

## Solution
Round per line in `src/Billing.java`.

## Why This Works
Matches the ledger.

## Prevention
A test pins it.
"""


@pytest.fixture
def store(git_repo):
    write(git_repo / "src" / "Billing.java", "class Billing {}\n")
    return git_repo / "docs" / "solutions" / "logic-errors"


def test_learning_valid(store, git_repo):
    f = write(store / "rounding-per-line.md", GOOD)
    code, out = py(LEARNING_CHECK, str(f), "--root", str(git_repo))
    assert code == 0, out


@pytest.mark.parametrize("mutate,must", [
    (lambda t: t.replace("problem_type: logic_error", "problem_type: oops"), "problem_type"),
    (lambda t: t.replace("`src/Billing.java`", "`src/Missing.java`"), "src/Missing.java"),
    (lambda t: t.replace("Rounding the sum.", "<TODO> fill in"), "TODO"),
    (lambda t: t.replace('symptoms: ["invoice total off by one cent"]\n', ""), "symptoms"),
    (lambda t: t.split("---\n", 2)[2], "frontmatter"),
])
def test_learning_errors(store, git_repo, mutate, must):
    f = write(store / "rounding-per-line.md", mutate(GOOD))
    code, out = py(LEARNING_CHECK, str(f), "--root", str(git_repo))
    assert code == 1 and must in out, out


def gated_ticket(git_repo, stage, approved):
    d = ticket(git_repo, f"repo: {git_repo}")
    text = (d / "state.md").read_text().replace("stage: contract ", f"stage: {stage} ")
    for g in approved:
        text = text.replace(f"  {g}: pending", f"  {g}: approved 2026-12-13")
    (d / "state.md").write_text(text)
    return d


@pytest.mark.parametrize("stage,approved,must", [
    ("locked", ["p05"], "gate p06 is not approved"),
    ("scaffolding", ["p05", "p06"], "gate p08 is not approved"),
    ("implementing", ["p05", "p06", "p08", "p10"], "gate p11 is not approved"),
    ("done", ["p05", "p06", "p08", "p10", "p11"], "gate p17 is not approved"),
])
def test_tdd_gates_are_enforced(git_repo, stage, approved, must):
    code, out = py(TDD_CHECK, str(gated_ticket(git_repo, stage, approved)))
    assert code == 1 and must in out, out


def test_tdd_gates_approved_pass_the_gate_check(git_repo):
    code, out = py(TDD_CHECK, str(gated_ticket(git_repo, "locked", ["p05", "p06"])))
    assert "is not approved" not in out, out


def test_tdd_old_state_without_gates_warns(git_repo):
    d = git_repo / "docs" / "tdd" / "OLD-1"
    write(d / "state.md", f"```yaml\nrepo: {git_repo}\nstage: contract\nnextTodo: p02-recon\n```\n")
    write(d / "01-contract.md", "x\n")
    code, out = py(TDD_CHECK, str(d))
    assert code == 0 and "no gates: block" in out, out


def test_learning_cites_paths_from_a_worktree(tmp_path, git_repo):
    """In a git worktree `.git` is a file; cited repo paths must still resolve (review #41)."""
    write(git_repo / "src" / "Billing.java", "class Billing {}\n")
    write(git_repo / "README.md", "x\n")
    from conftest import run
    run(["git", "-C", str(git_repo), "-c", "user.email=a@b", "-c", "user.name=t", "add", "-A"])
    run(["git", "-C", str(git_repo), "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "x"])
    wt = tmp_path / "wt"
    run(["git", "-C", str(git_repo), "worktree", "add", "-q", str(wt)])
    f = write(wt / "docs" / "solutions" / "logic-errors" / "rounding-per-line.md", GOOD)
    code, out = py(LEARNING_CHECK, str(f))
    assert code == 0, out
