"""The dry-run work folders must stay valid under the current checkers (regression fixtures)."""
import os
import shutil

import pytest

from conftest import LEARNING_CHECK, ORCH_CHECK, SET, TDD_CHECK, py, run

EX = os.path.join(SET, "examples", "billing-dry-run", "docs")
SANDBOX = "/home/claude/sandbox/billing"


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    r = tmp_path_factory.mktemp("fixture") / "billing"
    shutil.copytree(os.path.dirname(EX), r)
    run(["git", "init", "-q", str(r)])
    for dp, _, fs in os.walk(r / "docs"):
        for f in fs:
            if f == "state.md":
                p = os.path.join(dp, f)
                text = open(p).read()
                open(p, "w").write(text.replace(SANDBOX, str(r)))
    return r


def folders(flow):
    d = os.path.join(EX, flow)
    if not os.path.isdir(d):
        return []
    # work folders only: skip files such as macOS .DS_Store
    return sorted(n for n in os.listdir(d) if not n.startswith(".") and os.path.isdir(os.path.join(d, n)))


@pytest.mark.parametrize("flow,item", [(f, i) for f in ("refactor", "spike", "review", "incident") for i in folders(f)])
def test_flow_examples_are_clean(repo, flow, item):
    code, out = py(ORCH_CHECK, str(repo / "docs" / flow / item))
    assert code == 0 and "0 warning(s)" in out, out


@pytest.mark.parametrize("item", folders("tdd"))
def test_tdd_examples_are_clean(repo, item):
    code, out = py(TDD_CHECK, str(repo / "docs" / "tdd" / item))
    assert code == 0 and "0 warning(s)" in out, out


def test_example_learnings_validate(repo):
    code, out = py(LEARNING_CHECK, str(repo / "docs" / "solutions"), "--root", str(repo))
    assert "0 error(s)" in out, out


def test_tdd_gate_enforced_from_plan_position_even_if_stage_was_never_set(tmp_path):
    """Review (verification) major: stages after 'planning' are rarely set; gates must still be enforced."""
    r = tmp_path / "billing"
    shutil.copytree(os.path.join(EX, "tdd", "PROJ-42"), r / "docs" / "tdd" / "PROJ-42")
    run(["git", "init", "-q", str(r)])
    p = r / "docs" / "tdd" / "PROJ-42" / "state.md"
    text = p.read_text().replace(SANDBOX, str(r))
    text = text.replace("stage: done", "stage: planning").replace("nextTodo: none", "nextTodo: lf-03-fee-periods")
    text = text.replace("  p11: approved 2026-12-13", "  p11: pending").replace("  p17: approved 2026-12-13", "  p17: pending")
    text = text.replace("qualityGate: pass", "qualityGate: pending").replace("openapi: deferred", "openapi: pending ")
    p.write_text(text)
    code, out = py(TDD_CHECK, str(p.parent))
    assert code == 1 and "gate p11 is not approved" in out, out
    assert "gate p17" not in out, out
