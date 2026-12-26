#!/usr/bin/env python3
"""See, trace and undo the work on a story. The answers come from git and the test reports, not from memory.

Reads only (safe from any chat, also while another chat is building):
  slices.py where <repo> [ID]                  what is done, what is left, what waits for you, what you can do
  slices.py show  <story folder> <slice>       the report of one slice again (add --diff for the code)
  slices.py why   <story folder> <file:line>   which slice, case, rule and story sentence a line comes from
  slices.py debug <story folder> <C3>          the test of a case: where it is, how to run it, how to debug it
  slices.py back  <story folder> <slice|start> what going back would change
  slices.py touches <story folder> "C3 R1"     what a clarification of these cases, rules, sentences or questions reaches

Changes the story (only the chat that builds it):
  slices.py start <story folder> <slice>       before a slice. Says if files changed since the last save
  slices.py save  <story folder> <slice>       after a slice: its cases must have passed; then report and save point
  slices.py back  <story folder> <slice|start> --yes
  slices.py clean <story folder>               delete the save points of a finished story
  slices.py note  <story folder> "text"        leave something for the building chat (the one write allowed to others)

A save point is a hidden git ref (refs/devflow/...). Your branch, your commits and what you staged are not
touched, and a normal push does not send it. Files that git ignores are not saved.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared", "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from devflow_common import Diff, Story, git, ids, junit, read, test_index  # noqa: E402
from story_check import VAGUE, approval  # noqa: E402

WHO = {"GIT_AUTHOR_NAME": "devflow", "GIT_AUTHOR_EMAIL": "devflow@localhost", "GIT_COMMITTER_NAME": "devflow", "GIT_COMMITTER_EMAIL": "devflow@localhost"}


WELCOME = """Welcome to DevFlow. No stories here yet.

You say what you want. It agrees with you on one page, builds it in small steps with tests,
and shows you proof that it works. It stops for your yes, and commits nothing unless you ask.

Copy one, and put in your own words:
- /story GET /orders/{id} returns 500 for an unknown id, it should be 404
- /impact who uses GET /orders/{id}?
- /devflow-help which command do I use to review a pull request?"""


class Saves:
    def __init__(self, s):
        self.s = s
        self.proj = os.path.realpath(os.path.join(s.folder, "..", "..", ".."))
        self.top = os.path.realpath(git(self.proj, "rev-parse", "--show-toplevel").strip() or sys.exit("this story is not in a git repo"))
        self.ref = "refs/devflow/" + re.sub(r"[^\w-]+", "-", s.id)
        self.own = os.path.relpath(os.path.realpath(s.folder), self.top).replace(os.sep, "/") + "/"

    def do(self, *a, **env):
        r = subprocess.run(["git", "-C", self.top, "-c", "core.quotepath=off", *a], capture_output=True, text=True, errors="replace", env={**os.environ, **env})
        if r.returncode:
            sys.exit(f"git {a[0]} failed: {r.stderr.strip()[:300]}")
        return r.stdout

    def get(self, name):
        return git(self.top, "rev-parse", "--verify", "-q", f"{self.ref}/{name}^{{commit}}").strip()

    def take(self, label):
        """A commit of everything as it is now, on top of the last save point. No ref is moved."""
        d = tempfile.mkdtemp()
        try:
            idx = os.path.join(d, "index")
            real = self.do("rev-parse", "--path-format=absolute", "--git-path", "index").strip()
            if os.path.exists(real):
                shutil.copy2(real, idx)
            self.do("add", "-A", "--", ".", GIT_INDEX_FILE=idx)
            tree = self.do("write-tree", GIT_INDEX_FILE=idx).strip()
        finally:
            shutil.rmtree(d, ignore_errors=True)
        parent = self.get("tip") or git(self.top, "rev-parse", "--verify", "-q", "HEAD").strip()
        return self.do("commit-tree", tree, *(["-p", parent] if parent else []), "-m", f"devflow {self.s.id} {label}", **WHO).strip()

    def put(self, name, sha):
        self.do("update-ref", f"{self.ref}/{name}", sha)

    def changed(self, a, b):
        """[(status, path)] between two commits, without the story's own files."""
        out = self.do("diff", "--name-status", "--no-renames", "-z", a, b).split("\0")
        return [(x, p) for x, p in zip(out[::2], out[1::2]) if p and not p.startswith(self.own)]

    def before(self, name):
        sha = self.get(name)
        return git(self.top, "rev-parse", "--verify", "-q", sha + "^").strip() if sha else ""

    def label(self, sha):
        m = re.match(r"devflow (\S+) (.+)", git(self.top, "log", "-1", "--format=%s", sha).strip())
        return m.group(2) if m and m.group(1) == self.s.id else ""


def edit(s, f):
    """Change story.md as it is on disk now."""
    t = f(read(s.path))
    with open(s.path, "w", encoding="utf-8") as h:
        h.write(t)


def meta(t, key, value):
    line = f"- {key}: {value}"
    new, n = re.subn(rf"(?mi)^- {key}:.*$", lambda _: line, t, count=1)
    if n:
        return new
    head, sep, rest = t.partition("\n## ")
    return head.rstrip() + f"\n{line}\n" + sep + rest


def set_slice(t, name, status):
    """Status is the fourth cell of the row in the Slices table."""
    a = re.search(r"(?m)^## Slices\s*$", t)
    if not a:
        return t
    end = t.find("\n## ", a.end())
    part = t[a.end():end if end > 0 else len(t)]
    new = re.sub(rf"(?m)^(\|\s*{re.escape(name)}\s*\|(?:[^|\n]*\|){{2}})[^|\n]*\|", lambda m: f"{m.group(1)} {status} |", part)
    return t[:a.end()] + new + (t[end:] if end > 0 else "")


def log(t, line):
    row = f"- {datetime.now():%Y-%m-%d %H:%M} · {line}"
    a = re.search(r"(?m)^## Log\s*$", t)
    if not a:
        return t.rstrip() + f"\n\n## Log\n\n{row}\n"
    end = t.find("\n## ", a.end())
    body, rest = (t[:end], t[end:]) if end > 0 else (t, "")
    return body.rstrip() + ("\n" if re.search(r"\n- [^\n]*$", body.rstrip()) else "\n\n") + row + "\n" + rest


def row_of(s, name):
    r = next((x for x in s.slices if x[0] == name), None)
    if r is None and name != "tests":
        sys.exit(f"no slice '{name}'. Slices: {', '.join(x[0] for x in s.slices) or 'none planned yet'}")
    return r or ["tests", "all tests, failing", "", ""]


def places(s, v):
    """{case: [(class, method, file relative to project, line)]}"""
    out = {}
    for (cls, method), (label, path, line) in sorted(test_index(v.proj).items(), key=lambda x: x[1][1:]):
        for c in s.cases:
            if re.search(rf"(?<![\w-]){re.escape(s.id)}[ -]{c[0]}(?!\d)", label):
                out.setdefault(c[0], []).append((cls, method, os.path.relpath(path, v.proj), line))
    # one parameterized test may carry several cases in its data: ask the reports
    for c, tests in s.case_tests(v.proj).items():
        for t in tests if c not in out else []:
            cls = re.split(r"[.$]", t["cls"])[-1]
            hit = [(k, x) for k, x in test_index(v.proj).items() if k[0] == cls and re.search(rf"{re.escape(s.id)}[ -]\{{", x[0])]
            for k, x in hit[:1]:
                out[c] = [(cls, k[1], os.path.relpath(x[1], v.proj), x[2])]
    return out


def command(v, cls, method, path):
    m = re.search(r"^\| Some tests \| `([^`]*<TestClass>[^`]*)`", read(os.path.join(v.proj, "AGENTS.md")), re.M)
    if m:
        cmd = m.group(1)
    else:
        mod, d = path.split("src/")[0].strip("/"), v.proj
        maven = os.path.exists(os.path.join(v.proj, "pom.xml"))
        name, up, tool = ("mvnw" if maven else "gradlew"), "./", ("mvn" if maven else "gradle")
        for _ in range(3):
            if os.path.exists(os.path.join(d, name)):
                tool = up + name
                break
            d, up = os.path.dirname(d), ("../" if up == "./" else up + "../")
        cmd = f"{tool} {'-pl ' + mod + ' ' if mod else ''}test -Dtest='<TestClass>'" if maven else f"{tool} {':' + mod.replace('/', ':') + ':' if mod else ''}test --tests '<TestClass>'"
    maven = "-Dtest" in cmd
    cmd = cmd.replace("<TestClass>", cls + ("#" if maven else ".") + method)
    return cmd, cmd + (" -Dmaven.surefire.debug" if maven else " --debug-jvm")


def result(tests):
    if not tests:
        return "no test ran"
    bad = [t for t in tests if t["result"] == "failed"]
    return f"FAILED: {bad[0]['why']}" if bad else "passed" if any(t["result"] == "passed" for t in tests) else "skipped"


def report(s, v, name, a, b, diff=False):
    r = row_of(s, name)
    files = v.changed(a, b)
    word = {"A": "new", "D": "deleted"}
    print(f"Slice {name}: {r[1]}\n\nFiles ({len(files)}):")
    counts = {x[2]: x[:2] for x in (l.split("\t") for l in v.do("diff", "--numstat", "--no-renames", a, b).splitlines()) if len(x) == 3}
    for st, p in files[:30]:
        plus, minus = counts.get(p, ("?", "?"))
        print(f"- {p} · {word.get(st, 'changed')} · +{plus} -{minus}")
    if len(files) > 30:
        print(f"- … {len(files) - 30} more")
    mine = ids("C", r[2])
    if mine:
        got, where = s.case_tests(v.proj), places(s, v)
        print("\n| Case | When → then | Result now | Test |\n| --- | --- | --- | --- |")
        for c in s.cases:
            if c[0] in mine:
                w = where.get(c[0], [])
                print(f"| {c[0]} | {c[2]} → {c[3]} | {result(got[c[0]])} | {w[0][2] + ':' + str(w[0][3]) if w else '-'} |")
    if diff:
        print("\n" + v.do("diff", "--no-renames", a, b, "--", ".", f":(exclude){self_path(v)}"))
    return files


def self_path(v):
    return v.own.rstrip("/")


def find_stories(repo):
    return sorted((p for d in ("docs", "local-docs") for p in glob.glob(os.path.join(repo, d, "stories", "*", "story.md"))), key=os.path.getmtime, reverse=True)


def minutes(stamp):
    try:
        return int((datetime.now() - datetime.strptime(stamp, "%Y-%m-%d %H:%M")).total_seconds() // 60)
    except ValueError:
        return None


def where(repo, only):
    found = [Story(os.path.dirname(p)) for p in find_stories(repo)]
    if only:
        found = [s for s in found if s.id.lower() == only.lower()] or sys.exit(f"no story {only} here")
    if not found:
        print(WELCOME)
        if not re.search(r"(?m)^## DevFlow\b", read(os.path.join(repo, "AGENTS.md"))):
            print("\nFirst time in this repo? Type /setup-repo once. It finds your build and test commands,\nand asks before it writes a file.")
        return
    live = [s for s in found if s.meta.get("status", "").lower() != "done"]
    s = (live or found)[0]
    v, st = Saves(s), s.meta.get("status", "?").lower()
    title = re.search(r"^# (.+)$", s.text, re.M)
    print(f"{title.group(1) if title else s.id}\nStep: {st} · Pace: {s.meta.get('pace') or 'slice'}")
    w = re.match(r"slice (\S+) since (.+)", s.meta.get("working", ""))
    if w:
        m = minutes(w.group(2))
        print(f"Working on slice {w.group(1)} since {w.group(2)}" + (f" ({m} minutes)" if m is not None else ""))
        if v.get("tip"):
            now = v.changed(v.get("tip"), v.take("now"))
            print("Changed so far: " + (", ".join(os.path.basename(p) for _, p in now[:8]) + (f" and {len(now) - 8} more" if len(now) > 8 else "") if now else "nothing yet"))
    done, left = [x for x in s.slices if x[3].lower() == "done"], [x for x in s.slices if x[3].lower() != "done"]
    if s.slices:
        got = s.case_tests(v.proj)
        ok = sum(result(t) == "passed" for t in got.values())
        print(f"\nDone ({len(done)} of {len(s.slices)} slices, {ok} of {len(got)} cases passed when last run):")
        print("\n".join(f"- {x[0]} {x[1]}" for x in done) or "- nothing yet")
        print("Left:\n" + ("\n".join(f"- {x[0]} {x[1]}" + (f"  ({x[3]})" if x[3].lower() not in ("", "todo") else "") for x in left) or "- nothing"))
    open_q = [q for q in s.questions if VAGUE.match(q[2]) and not re.match(r"(?i)not blocking", q[3] if len(q) > 3 else "")]
    wait, can = [f"{q[0]}: {q[1]}" for q in open_q], []
    changed = approval(s, "contract") == "changed"
    assumed = [r[0] for r in s.rules if re.match(r"(?i)assumed", r[2]) and "confirmed" not in r[2].lower()]
    if assumed:
        wait.append("Assumed, please confirm: " + ", ".join(assumed))
    if changed:
        wait.append("Your approval again: the agreed page changed")
    elif st == "agree":
        wait.append("Your approval of the contract and the cases")
    if st == "prove" and s.proof and approval(s, "proof") != "yes":
        wait.append("Your approval of the proof")
    print("\nWaiting for you:\n" + ("\n".join("- " + x for x in wait) or "- nothing"))
    stuck = s.meta.get("stuck", "")
    if stuck:
        print(f"\nStuck: {stuck}")
    notes = read(os.path.join(s.folder, "notes.md")).strip()
    if notes:
        print("\nNotes left for the building chat:\n" + notes)
    if open_q:
        can.append((f"{open_q[0][0]}: <your answer>", "answer the question"))
    if st == "agree" or changed:
        can += [("approved", "the page is right"), ("<case> should be …", "correct it")]
    if st == "build" and not w and not changed:
        can.append(("next", f"slice {left[0][0]}: {left[0][1]}" if left else "prove it"))
    if st == "prove":
        can += [("approved", "the proof convinces you")] if s.proof else [("next", "finish the proof")]
    if st == "understand":
        can.append(("next", "agree on the contract and the cases"))
    if done or w:
        c = next((c for c in s.cases), None)
        can += [(f"/devflow-help why <File.java:42>", "why a line is there"), (f"/devflow-help debug {c[0] if c else 'C1'}", "run or debug one case")]
    if s.slices and st != "done":
        can.append(("clarify: …", "add or correct something; it says first what that changes"))
    if done:
        can += [("this is wrong: …", "it finds out what is wrong, and shows it with a test"), (f"go back to slice {done[-2][0]}" if len(done) > 1 else "go back to the start", "undo, after showing you what goes")]
    if st == "build":
        can += [("I'll do this slice myself", "it waits, then checks your code"), ("pace: approvals", "stop less often (or: step, slice)")]
    if st == "done":
        can += [("/story <what you want>", "start the next one")]
    print("\nYou can say, in the chat that builds it:" if not only or live else "\nYou can say:")
    print("\n".join(f"{i}. {a}   · {b}" for i, (a, b) in enumerate(can, 1)))
    rest = [x for x in live if x is not s]
    if rest:
        print("\nOther open stories: " + ", ".join(f"{x.id} ({x.meta.get('status', '?')})" for x in rest))


def why(s, v, spot):
    m = re.fullmatch(r"(.+?):(\d+)", spot)
    if not m:
        sys.exit("say it as File.java:42")
    name, n = m.group(1), int(m.group(2))
    now = v.take("now")
    names = v.do("ls-tree", "-r", "--name-only", now).splitlines()
    hits = [p for p in names if p == name or p.endswith("/" + name.lstrip("./"))]
    if len(hits) != 1:
        sys.exit(f"{len(hits)} files match {name}" + (": " + ", ".join(hits[:8]) if hits else ". Is it ignored by git?"))
    out = subprocess.run(["git", "-C", v.top, "blame", "--porcelain", "-L", f"{n},{n}", now, "--", hits[0]], capture_output=True, text=True, errors="replace")
    if out.returncode:
        sys.exit(f"{hits[0]} has no line {n}")
    sha, text = out.stdout.split()[0], out.stdout.rstrip("\n").split("\n")[-1].strip()
    print(f"{hits[0]}:{n}\n  {text}\n")
    lab = v.label(sha)
    m = re.fullmatch(r"slice (\S+)", lab)
    if lab == "now":
        print("Changed after the last save point" + (f", while working on {s.meta['working']}" if s.meta.get("working") else ": not made by a saved slice, maybe by hand") + ".")
        return
    if lab == "start":
        print("It was in your working copy, uncommitted, before the story's first slice.")
        return
    if lab == "changes by hand":
        print("Changed by hand between two slices. No case or rule is recorded for it.")
        return
    if not m:
        print("Not from this story. It came with:\n  " + git(v.top, "log", "-1", "--date=short", "--format=%h %ad %s", sha).strip())
        return
    r = row_of(s, m.group(1))
    print(f"Slice {r[0]}: {r[1]}")
    rules = []
    for c in s.cases:
        if c[0] in ids("C", r[2]):
            print(f"  Case {c[0]}: {c[2]} → {c[3]}")
            rules += ids("R", c[1])
    said = {x[0]: x[1] for x in s.sentences}
    for x in s.rules:
        if x[0] in rules:
            print(f"  Rule {x[0]}: {x[1]}\n    from: " + ("; ".join(f'{i} "{said.get(i, "?")}"' for i in ids("S", x[2])) or x[2]))
    if not rules:
        print("  This slice has no cases. Look at Decisions in story.md.")
    print("\nThis is the slice the line came with. If none of these cases needs it, nobody asked for it: say so.")


def touches(s, v, what):
    """Follow sentence -> rule -> case -> slice, so that nobody guesses what a clarification reaches."""
    said, rules, cases = set(ids("S", what)), set(ids("R", what)), set(ids("C", what))
    asked = set(ids("Q", what))
    known = {x[0] for t in (s.sentences, s.rules, s.cases, s.questions) for x in t}
    lost = sorted((said | rules | cases | asked) - known)
    if lost or not (said | rules | cases | asked):
        sys.exit(f"not in story.md: {', '.join(lost)}" if lost else "name cases, rules, sentences or questions, like: C3 R1")
    said |= {x[0] for x in s.sentences if asked & set(ids("Q", x[2]))}
    rules |= {x[0] for x in s.rules if said & set(ids("S", x[2]))} | {r for x in s.sentences if x[0] in said for r in ids("R", x[2])}
    direct = set(cases)
    cases |= {c[0] for c in s.cases if rules & set(ids("R", c[1]))}
    near = {c[0] for c in s.cases if set(ids("R", c[1])) & {r for x in s.cases if x[0] in direct for r in ids("R", x[1])}} - cases
    got, where_ = s.case_tests(v.proj), places(s, v)
    print("Reaches:")
    for r in s.rules:
        if r[0] in rules:
            print(f"- Rule {r[0]}: {r[1]}")
    for c in s.cases:
        if c[0] in cases | near:
            w = where_.get(c[0], [])
            print(f"- Case {c[0]}: {c[2]} → {c[3]} · {result(got[c[0]])}" + (f" · {w[0][2]}:{w[0][3]}" if w else "") + (" · same rule, check it too" if c[0] in near else ""))
    hit = [x for x in s.slices if (cases | near) & set(ids("C", x[2]))]
    done, todo = [x for x in hit if x[3].lower() == "done"], [x for x in hit if x[3].lower() != "done"]
    if done:
        print("Already built, would be opened again: " + "; ".join(f"slice {x[0]} {x[1]}" for x in done))
    if todo:
        print("Not finished yet, simply built the new way: " + "; ".join(f"slice {x[0]} {x[1]}" for x in todo))
    rest = [x[0] for x in s.slices if x not in hit]
    print("Not reached: " + (f"slice {', '.join(rest)}" if rest else "nothing, every slice is reached") if s.slices else "No slices planned yet.")


def debug(s, v, case):
    c = next((x for x in s.cases if x[0].lower() == case.lower()), None) or sys.exit(f"no case {case}. Cases: {', '.join(x[0] for x in s.cases)}")
    print(f"{c[0]} ({c[1]}): {c[2]} → {c[3]}\nLast result: {result(s.case_tests(v.proj)[c[0]])}")
    got = places(s, v).get(c[0])
    if not got:
        print("No test carries this case yet." + (" It is checked in the real run." if len(c) > 4 and "run" in c[4].lower() else ""))
        return
    for cls, method, path, line in got[:3]:
        run, dbg = command(v, cls, method, path)
        print(f"\nTest: {path}:{line}\nRun it (in {v.proj}):\n  {run}\nDebug it: in the IDE, set a breakpoint and choose Debug on that test. Or from the terminal, then attach the debugger to port 5005:\n  {dbg}")
    sl = next((x for x in s.slices if c[0] in ids("C", x[2])), None)
    sha = v.get(f"slice-{sl[0]}") if sl else ""
    if sha:
        main = [p for _, p in v.changed(sha + "^", sha) if "src/main/" in p]
        if main:
            print("\nGood places for a breakpoint, the code of this slice:")
            for p in main[:5]:
                h = re.search(r"^@@ -\S+ \+(\d+)", v.do("diff", "-U0", sha + "^", sha, "--", p), re.M)
                print(f"- {p}:{h.group(1) if h else 1}")
    if s.meta.get("working"):
        print("\nAnother chat is building now. Wait for its next stop before you run this: two builds in one folder disturb each other.")


def start(s, v, name):
    row_of(s, name)
    if s.meta.get("working") and not s.meta["working"].startswith(f"slice {name} "):
        sys.exit(f"Already working on {s.meta['working']}. Is another chat building this story? Ask the user; if not, save or go back first.")
    if approval(s, "contract") in ("no", "changed"):
        sys.exit("The contract is not approved, or changed after the approval.")
    now = v.take("start")
    if not v.get("tip"):
        v.put("start", now)
        v.put("tip", now)
    else:
        other = v.changed(v.get("tip"), now)
        if other:
            print(f"Changed since the last save point, not by a saved slice ({len(other)}). Read these, keep them, and ask if they do not fit:")
            print("\n".join(f"- {p}" for _, p in other[:20]))
            by = v.take("changes by hand")
            v.put("tip", by)
    edit(s, lambda t: log(meta(set_slice(t, name, "doing"), "Working", f"slice {name} since {datetime.now():%Y-%m-%d %H:%M}"), f"slice {name} started"))
    print(f"Slice {name} started.")
    if read(os.path.join(s.folder, "notes.md")).strip():
        print("Notes from another chat, deal with them first:\n" + read(os.path.join(s.folder, "notes.md")).strip())


def save(s, v, name):
    r = row_of(s, name)
    if not v.get("tip"):
        sys.exit(f"Run 'start' for slice {name} first.")
    if name != "tests":
        got = s.case_tests(v.proj)
        need = [c for c in s.cases if c[0] in ids("C", r[2]) and not (len(c) > 4 and c[4].strip().lower() == "run")]
        old = Diff(v.proj).stale(sorted({t["file"] for t in junit(v.proj)})) if need else ""
        bad = [f"{c[0]}: {result(got[c[0]])}" for c in need if result(got[c[0]]) != "passed"]
        if old or bad:
            print(f"Slice {name} is not done:\n" + "\n".join("- " + x for x in ([old] if old else []) + bad))
            sys.exit(1)
    sha = v.take(f"slice {name}")
    a = v.get("tip")
    v.put(f"slice-{name}", sha)
    v.put("tip", sha)
    files = v.changed(a, sha)
    edit(s, lambda t: log(meta(set_slice(t, name, "done"), "Working", ""), f"slice {name} saved: {len(files)} files" + (f", {r[2]} passed" if ids("C", r[2]) else "")))
    s = Story(s.folder)
    report(s, v, name, a, sha)
    notes = read(os.path.join(s.folder, "notes.md")).strip()
    if notes:
        print("\nThe user left this from another chat. Show it, and deal with it before anything else:\n" + notes)
    left = [x for x in s.slices if x[3].lower() != "done"]
    print("\nNext: " + (f"slice {left[0][0]}, {left[0][1]}" if left else "prove it"))
    if notes:
        pass
    elif not left:
        print("Last slice: no stop here, go on to the proof.")
    elif (s.meta.get("pace") or "slice").lower() == "approvals":
        print("Pace is 'approvals': show this report and go on.")
    else:
        print("Pace: show this report, then stop and wait for the user.")


def back(s, v, name, yes):
    ref = "start" if name == "start" else f"slice-{name}"
    to = v.get(ref) or sys.exit(f"no save point '{name}'. There is: " + (", ".join(x.split("/")[-1] for x in git(v.top, "for-each-ref", "--format=%(refname)", v.ref + "/").split() if not x.endswith("/tip")) or "none"))
    now = v.take("before going back")
    files = v.changed(to, now)
    if not files:
        print(f"Nothing to undo: the files are as they were at '{name}'.")
    word = {"A": "will be deleted", "D": "comes back", "M": "goes back"}
    for st, p in files:
        print(f"- {p} · {word.get(st, 'goes back')}")
    if not yes:
        print(f"\nNothing was changed. This also undoes edits made by hand since then. After the user's yes: add --yes")
        return
    keep = f"undone-{datetime.now():%Y%m%d-%H%M%S}"
    v.put(keep, now)
    for st, p in files:
        full = os.path.join(v.top, p)
        if st == "A":
            if os.path.lexists(full):
                os.remove(full)
        else:
            v.do("restore", f"--source={to}", "--worktree", "--", f":(literal){p}")
    v.put("tip", to)
    order = [x[0] for x in s.slices]
    later = order if name == "start" else order[order.index(name) + 1:] if name in order else []
    for x in later:
        if v.get(f"slice-{x}"):
            v.do("update-ref", "-d", f"{v.ref}/slice-{x}")

    def f(t):
        for x in later:
            t = set_slice(t, x, "todo")
        return log(meta(meta(t, "Working", ""), "Status", "build"), f"went back to {name}; the undone work is kept as {v.ref}/{keep}")
    edit(s, f)
    print(f"\nDone. The undone work is kept: git diff {to[:8]} {v.ref}/{keep}\nYour commits and branch were not touched. Test results are now old: run the tests again.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("where", "show", "why", "debug", "touches", "start", "save", "back", "note", "clean"))
    ap.add_argument("path")
    ap.add_argument("what", nargs="?", default="")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--diff", action="store_true")
    a = ap.parse_args()
    if a.command == "where":
        return where(os.path.realpath(a.path), a.what)
    s = Story(a.path)
    v = Saves(s)
    if a.command == "clean":
        if s.meta.get("status", "").lower() != "done":
            sys.exit("The story is not done: its save points are still needed.")
        refs = git(v.top, "for-each-ref", "--format=%(refname)", v.ref + "/").split()
        for r in refs:
            v.do("update-ref", "-d", r)
        return print(f"{len(refs)} save points deleted.")
    if not a.what:
        sys.exit(f"{a.command} what? See --help")
    if a.command == "note":
        with open(os.path.join(s.folder, "notes.md"), "a", encoding="utf-8") as h:
            h.write(f"- {datetime.now():%Y-%m-%d %H:%M} · {' '.join(a.what.split())}\n")
        return print("Noted. The building chat reads it before its next slice.")
    if a.command == "show":
        sha = v.get(f"slice-{a.what}") or sys.exit(f"slice {a.what} was not saved")
        report(s, v, a.what, v.before(f"slice-{a.what}"), sha, a.diff)
        return
    {"why": why, "debug": debug, "touches": touches, "start": start, "save": save}.get(a.command, lambda *x: back(*x, a.yes))(s, v, a.what)


if __name__ == "__main__":
    main()
