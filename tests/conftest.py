"""Shared helpers for the ai-orchestrator self-tests. Run: make test (or pytest -q tests)."""
import os
import subprocess
import sys
import textwrap

import pytest

SET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(SET, "skills")
ORCH_CHECK = os.path.join(SKILLS, "_shared", "scripts", "orch_check.py")
TDD_CHECK = os.path.join(SKILLS, "test-driven-ticket", "scripts", "tdd_check.py")
DOCTOR = os.path.join(SKILLS, "setting-up-a-repo", "scripts", "orch_doctor.py")
LEARNING_CHECK = os.path.join(SKILLS, "capturing-learnings", "scripts", "learning_check.py")
INSTALL = os.path.join(SET, "install.sh")


def run(cmd, cwd=None, env=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def py(script, *args, env=None, cwd=None):
    return run([sys.executable, script, *args], env=env, cwd=cwd)


@pytest.fixture
def git_repo(tmp_path):
    """An empty git repository; returns its path."""
    repo = tmp_path / "repo"
    repo.mkdir()
    run(["git", "init", "-q", str(repo)])
    return repo


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n"))
    return path


def flow_state(flow, rows, next_todo, stage, flow_data=None, repo="REPO", prefix="px", batch="none"):
    """state.md text for a non-TDD flow. rows: [(todo, is_gate, status)]."""
    fd = "\n".join(f"  {k}: {v}" for k, v in (flow_data or {}).items()) or "  none: none"
    queue = "\n".join(f"| {i + 1} | {t} | {'★' if g else ''} | x | {s} |" for i, (t, g, s) in enumerate(rows))
    hist = "\n".join(f"2026-12-13 | {t} | ok" for t, _, s in rows if s.split(":")[0].split()[0] in ("done", "approved"))
    return (
        f"# State\n\n```yaml\nflow: {flow}\nid: T-1\nrepo: {repo}\nprefix: {prefix}\nstage: {stage}\n"
        f"currentTodo: x\nnextTodo: {next_todo}\nbatch: {batch}\nflowData:\n{fd}\ncompound:\n  lessons: []\n```\n\n"
        f"## Queue\n\n| # | Todo | Gate | Runs in | Status |\n| --- | --- | --- | --- | --- |\n{queue}\n\n## History\n\n{hist}\n"
    )


def progress(spec, upto, gate_status="approved 2026-12-13"):
    """Rows for a queue spec [(todo, is_gate)] with the first `upto` finished."""
    return [(t, bool(g), ((gate_status if g else "done") if i < upto else "pending")) for i, (t, g) in enumerate(spec)]
