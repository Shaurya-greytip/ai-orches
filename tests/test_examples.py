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
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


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
