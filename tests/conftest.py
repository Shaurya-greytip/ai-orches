"""Shared helpers. Run: make test"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
sys.path[:0] = [str(SKILLS / "_shared/scripts"), str(SKILLS / "prove/scripts"), str(SKILLS / "story/scripts"), str(ROOT / "evals")]
sys.dont_write_bytecode = True


def run(cmd, cwd=None, **env):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env={**os.environ, **env}, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def py(script, *args, **kw):
    return run([sys.executable, SKILLS / script, *args], **kw)


def put(root, files):
    for name, text in files.items():
        p = Path(root) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
