#!/usr/bin/env python3
"""Break the code on purpose, in a temporary copy, and see whether a test notices.

  break_check.py <repo or module> --breaks breaks.json --test "./gradlew test --tests '*OrderApiTest'" [--json]

breaks.json: [{"rule": "R3", "file": "src/main/java/.../ApprovalPolicy.java", "old": "> 0", "new": ">= 0",
               "test": "optional command for this break only"}]
"old" must appear exactly once in the file. Your checkout is never changed: tracked and untracked files
(not ignored ones) are copied to a hidden folder beside the repo, and it is deleted at the end.
Exit 1 when a break was not caught.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared", "scripts"))
from devflow_common import JUNIT, find, git, junit, read  # noqa: E402


def run_tests(cmd, cwd, limit):
    """(exit code, test results, last output lines). Old reports are removed first, so what we read is new."""
    for p in find(cwd, *JUNIT):
        os.remove(p)
    try:
        r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, errors="replace", timeout=limit)
    except subprocess.TimeoutExpired:
        return None, [], f"stopped after {limit} s"
    lines = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    err = [x for x in lines if "error:" in x or "ERROR" in x or "What went wrong" in x]
    return r.returncode, junit(cwd), " / ".join((err or lines)[-2:])[:300]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--breaks", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--timeout", type=int, default=600, help="seconds for one test run")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.realpath(a.repo)
    top = git(repo, "rev-parse", "--show-toplevel").strip()
    if not top:
        sys.exit("not in a git repo")
    top = os.path.realpath(top)
    try:
        breaks = json.loads(read(a.breaks))
        assert isinstance(breaks, list) and breaks and all(isinstance(b.get(k), str) for b in breaks for k in ("rule", "file", "old", "new"))
    except (ValueError, AssertionError, AttributeError):
        sys.exit('--breaks must be a JSON list of {"rule", "file", "old", "new"}')
    for b in breaks:
        p = os.path.realpath(os.path.join(repo, b["file"]))
        if not p.startswith(top + os.sep):
            sys.exit(f"{b['file']} is outside the repo")
        n = read(p).count(b["old"]) if b["old"] else 0
        if n != 1 or b["old"] == b["new"]:
            sys.exit(f"{b['rule']}: \"{b['old']}\" appears {n} times in {b['file']}. It must appear once, and differ from \"new\".")
    copy = tempfile.mkdtemp(prefix=".devflow-break-", dir=os.path.dirname(top))
    out, began = [], time.time()
    try:
        for f in git(top, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0"):
            src = os.path.join(top, f)
            if f and os.path.isfile(src):
                dst = os.path.join(copy, f)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
        cwd = os.path.join(copy, os.path.relpath(repo, top))
        for cmd in dict.fromkeys(b.get("test") or a.test for b in breaks):
            code, tests, last = run_tests(cmd, cwd, a.timeout)
            if code != 0 or not any(t["result"] == "passed" for t in tests):
                sys.exit(f"The tests must pass before anything is broken. `{cmd}` gave exit {code}, {len(tests)} tests. {last}")
        for b in breaks:
            p = os.path.join(cwd, b["file"])
            good = read(p)
            with open(p, "w", encoding="utf-8") as f:
                f.write(good.replace(b["old"], b["new"]))
            code, tests, last = run_tests(b.get("test") or a.test, cwd, a.timeout)
            failed = sorted({t["cls"].split(".")[-1] + ": " + t["name"] for t in tests if t["result"] == "failed"})
            res = "caught" if failed else "not caught" if code == 0 else "not a fair test: " + (last or "the build failed")
            out.append({**{k: b[k] for k in ("rule", "file", "old", "new")}, "result": res, "failed_tests": failed})
            with open(p, "w", encoding="utf-8") as f:
                f.write(good)
    finally:
        shutil.rmtree(copy, ignore_errors=True)
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        print("| Rule | What was broken | Result | Noticed by |\n| --- | --- | --- | --- |")
        for o in out:
            esc = lambda x: x.replace("|", "\\|").replace("\n", " ")
            print(f"| {o['rule']} | `{os.path.basename(o['file'])}`: `{esc(o['old'])}` → `{esc(o['new'])}` | {'yes' if o['result'] == 'caught' else '**' + esc(o['result']) + '**'} | {esc('; '.join(o['failed_tests'][:4])) or '-'} |")
        print(f"\n{sum(o['result'] == 'caught' for o in out)} of {len(out)} breaks caught, in {time.time() - began:.0f} s. Your checkout was not changed.")
    sys.exit(0 if all(o["result"] == "caught" for o in out) else 1)


if __name__ == "__main__":
    main()
