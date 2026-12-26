#!/usr/bin/env python3
"""Do the tests satisfy the story, and is any changed code never run? Reads JUnit and JaCoCo reports.

  coverage_check.py <repo or module> [--base BRANCH] [--story docs/stories/PROJ-123] [--write] [--json]

--story  every case in story.md needs a test labelled '<story id> C<n>' that ran and passed.
--write  put the 'does it satisfy the story' table at the top of proof.md in that folder.
Exit 1 when a case has no passing test. Unreached lines are listed for you to judge.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared", "scripts"))
from devflow_common import Diff, Story, find, ids, junit, parse, read  # noqa: E402

START, END = "<!-- devflow:table -->", "<!-- /devflow:table -->"


def reached(repo, d):
    """(state, [never run], [half-tested branches], changed lines with code, of which run)"""
    reports = [p for p in find(repo, "build/reports/jacoco/**/*.xml", "build/reports/jacoco/*/*.xml", "target/site/jacoco*/jacoco.xml")]
    if not reports:
        return "not run: no JaCoCo XML report found", [], [], 0, 0
    if d.stale(reports, shared=True):
        return d.stale(reports, shared=True), [], [], 0, 0
    seen = {}
    for p in reports:
        root = parse(p)
        for pkg in (root.iter("package") if root is not None else []):
            for sf in pkg.iter("sourcefile"):
                key = f"{pkg.get('name')}/{sf.get('name')}"
                for l in sf.iter("line"):
                    v = tuple(int(l.get(k)) for k in ("mi", "ci", "mb", "cb"))
                    n = int(l.get("nr"))
                    o = seen.setdefault(key, {}).get(n)
                    # several reports (unit, integration): a line is run if any of them ran it
                    seen[key][n] = v if o is None else (min(o[0], v[0]), max(o[1], v[1]), min(o[2], v[2]), max(o[3], v[3]))
    never, half, total, run = [], [], 0, 0
    for f, lines in d.added.items():
        m = re.search(r"src/main/(?:java|kotlin)/(.+)$", f)
        if not m:
            continue
        got = seen.get(m.group(1), {})
        for n in sorted(lines):
            if n in got:
                mi, ci, mb, cb = got[n]
                total += 1
                run += ci > 0
                if ci == 0:
                    never.append({"file": f, "line": n, "text": lines[n].strip()[:100]})
                elif mb:
                    half.append({"file": f, "line": n, "text": lines[n].strip()[:100], "missed": mb, "of": mb + cb})
    return "ran", never, half, total, run


def state(tests):
    if not tests:
        return "no test"
    if any(t["result"] == "failed" for t in tests):
        return "failed"
    return "passed" if any(t["result"] == "passed" for t in tests) else "skipped"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--base", default="")
    ap.add_argument("--story", default="")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.realpath(a.repo)
    d = Diff(repo, a.base)
    how, never, half, total, run = reached(repo, d)
    r = {"jacoco": how, "changed_lines": total, "run": run, "never_run": never, "half_tested": half}
    bad, table_md = [], ""
    if a.story:
        s = Story(a.story if os.path.exists(a.story) else os.path.join(repo, a.story))
        tests = s.case_tests(repo)
        old = d.stale(sorted({t["file"] for t in junit(repo)}))
        states = {c: "the results are older than the code" if old and t else state(t) for c, t in tests.items()}
        bad = [f"{c}: {v}" for c, v in states.items() if v != "passed"]
        said = {x[0]: x[1] for x in s.sentences}
        caught = {}
        for b in s.breaks:
            for rule in ids("R", b[0]):
                caught.setdefault(rule, []).append(b)
        rows = []
        for rule in s.rules:
            mine = [c for c in s.cases if rule[0] in ids("R", c[1])]
            src = "; ".join(said.get(x, x) for x in ids("S", rule[2])) or rule[2]
            classes = sorted({re.split(r"[.]", t["cls"])[-1] for c in mine for t in tests[c[0]]})
            ok = sum(states[c[0]] == "passed" for c in mine)
            br = caught.get(rule[0], [])
            res = "; ".join(x[2] for x in br) if br else "**not tried**"
            rows.append([src, f"{rule[0]}: {rule[1]}", ", ".join(c[0] for c in mine) or "**none**", ", ".join(f"`{x}`" for x in classes) or "**none**",
                         f"{ok} of {len(mine)}" if ok == len(mine) else f"**{ok} of {len(mine)}**", res])
        esc = lambda x: x.replace("|", "\\|")
        table_md = "\n".join(["| Story says | Rule | Cases | Test | Ran and passed | Caught a deliberate break |", "| --- | --- | --- | --- | --- | --- |"]
                             + ["| " + " | ".join(esc(x) for x in row) + " |" for row in rows])
        r.update({"cases": states, "missing": bad})
        if a.write:
            p = os.path.join(s.folder, "proof.md")
            t = read(p)
            block = f"{START}\n{table_md}\n{END}"
            t = t[:t.index(START)] + block + t[t.index(END) + len(END):] if START in t and END in t else f"# Proof: {s.id}\n\n## Does it satisfy the story?\n\n{block}\n" + ("\n" + t if t else "")
            with open(p, "w", encoding="utf-8") as f:
                f.write(t)
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        if a.story:
            print(table_md + "\n")
            print(f"Cases without a passing test ({len(bad)}):" if bad else f"All {len(r['cases'])} cases have a test that ran and passed.")
            print("\n".join("- " + b for b in bad) + ("\n" if bad else ""))
        print(f"JaCoCo: {how}" + (f". {run} of {total} changed lines with code were run by a test." if how == "ran" else ""))
        for title, rows in (("Changed lines no test runs. Each one is a missing case, or code nobody asked for", [f"{x['file']}:{x['line']} · {x['text']}" for x in never]),
                            ("Conditions tested in only some directions", [f"{x['file']}:{x['line']} · {x['missed']} of {x['of']} ways never taken · {x['text']}" for x in half])):
            if rows:
                print(f"\n{title} ({len(rows)}):")
                print("\n".join("- " + x for x in rows[:40]) + (f"\n- … {len(rows) - 40} more" if len(rows) > 40 else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
