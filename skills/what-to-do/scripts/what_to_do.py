#!/usr/bin/env python3
"""Read-only answer to "what is done, what is pending, what can I do now?".

Usage:
    python3 what_to_do.py [<repo root>] [<ID>]

Reads every docs/<flow>/<ID>/state.md (and local-docs/) in the repo and prints what is done,
what is pending and the commands that make sense now. With an <ID>: only that work item.
Exit code 0 = printed, 1 = that ID was not found, 2 = bad usage.
Standard library only. Never modifies files, never runs a build or a test.
"""
import glob
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(SKILLS, "_shared", "scripts"), os.path.join(SKILLS, "feature", "scripts")]
import orch_check  # noqa: E402  (queue table, stages and gates of the four non-TDD flows)
import tdd_check   # noqa: E402  (plan todos of a TDD ticket)

START = {  # flow key -> (name, command)
    "tdd": ("TDD story", "/feature"),
    "bugfix": ("TDD bug", "/bug-fix"),
    "refactor": ("Refactor", "/refactor"),
    "spike": ("Spike", "/spike"),
    "review": ("PR review", "/review-pr"),
    "incident": ("Incident", "/incident"),
}
NEW_WORK = [
    ("/feature <TICKET>", "build new behavior from a story"),
    ("/bug-fix <BUG-ID>", "fix a bug, failing test first"),
    ("/refactor <target> <goal>", "better structure, same behavior"),
    ("/spike <question>", "find out if something can work"),
    ("/review-pr <number>", "review someone's PR"),
    ("/incident <INC-ID> <symptom>", "production is broken now"),
]
# A TDD story before its plan exists. The slices are only known once p07 has written 05-plan.md.
SKELETON = ["p01-contract", "p02-recon", "p03-test-strategy", "p04-test-cases", "p05-tc-review-gate", "p06-tc-lock",
            "p07-impl-plan", "p08-plan-review-gate", "p09-test-suite", "p10-tc-mapping", "p11-red-baseline",
            "p12-openapi", "p13-regression", "p14-traceability", "p15-adversarial", "p16-learnings",
            "p17-quality-gate", "p18-changelog"]
PHASES = ["1 Understand", "2 Test cases", "3 Plan and RED", "4 Build", "5 Close"]  # same as feature/SKILL.md
PHASE_OF = {"p01": 0, "p02": 0, "p03": 1, "p04": 1, "p05": 1, "p06": 1, "p07": 2, "p08": 2, "p09": 2, "p10": 2, "p11": 2,
            "p12": 4, "p13": 4, "p14": 4, "p15": 4, "p16": 4, "p17": 4, "p18": 4}
TDD_GATES = {"p05": "03-test-cases.md", "p06": "03-test-cases.md", "p08": "05-plan.md", "p10": "06-tc-mapping.md",
             "p11": "the RED baseline report", "p17": "the quality gate results"}
BUG_STEPS = [("b1-repro", "Reproduce"), ("b2-root-cause", "Root cause"), ("b3-fix", "Fix"), ("b4-close", "Close")]
NOT_FINISHED = re.compile(r"^(blocked|failed|needs_decision)\b", re.I)


class Step:
    def __init__(self, sid, group, gate=False, read=None):
        self.id, self.group, self.gate, self.read = sid, group, gate, read
        self.done = False       # finished, and approved when it is a gate
        self.waiting = False    # a gate that is written and waits for "approved"
        self.blocked = False


def history_lines(text):
    """[(date, todo id, [cells after the id])] in file order."""
    out = []
    for line in (orch_check.section(text, "History") or "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and re.match(r"^\d{4}-\d{2}-\d{2}", cells[0]):
            out.append((cells[0], cells[1].strip("`"), cells[2:]))
    return out


def shorten(text, width=100):
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def open_questions(folder):
    """['Q1 (waiting for finance): …'] still open in a story's 01-contract.md; answered and deferred ones do not count."""
    text = orch_check.section(orch_check.read(os.path.join(folder, "01-contract.md")) or "", "Open questions") or ""
    found = re.findall(r"^\s*[-*]\s*\**(Q\d+)\**\s*(\([^)]*\))?\**\s*:\**\s*(\S.*)$", text, flags=re.M)
    return [f"{q}{' ' + note if note else ''}: {ask}" for q, note, ask in found if "deferred" not in note.lower()]


def number(value):
    return int(value) if str(value or "").strip().isdigit() else None


class Item:
    """One work folder, read from its state.md (and 05-plan.md for a TDD story)."""

    def __init__(self, folder):
        self.folder = folder
        self.text = orch_check.read(os.path.join(folder, "state.md")) or ""
        blocks = tdd_check.yaml_blocks(self.text)
        self.st = tdd_check.parse_simple_yaml(blocks[0]) if blocks else {}
        self.flow = self.st.get("flow", "")
        self.key = "bugfix" if self.flow == "tdd" and self.st.get("type") == "bugfix" else self.flow
        self.id = self.st.get("ticket") or self.st.get("id") or os.path.basename(folder)
        self.title = self.st.get("title", "")
        self.readable = self.key in START
        self.finished = self.st.get("stage") == "done"
        self.next_todo = self.st.get("nextTodo", "none")
        self.history = history_lines(self.text)
        self.checks, self.slices_unknown = [], False
        self.steps = []
        if self.readable:
            self.steps = self.tdd_steps() if self.flow == "tdd" else self.queue_steps()
        self.next = self.find_next()
        # they have to be closed by the test-case review, so until then they wait on the user
        closed = self.st.get("gates.p05", "").lower().startswith("approved")
        self.questions = open_questions(folder) if self.key == "tdd" and not self.finished and not closed else []

    # --- steps ---------------------------------------------------------------------------------

    def tdd_steps(self):
        if self.key == "bugfix":
            steps = [Step(t, g) for t, g in BUG_STEPS]
        else:
            plan = tdd_check.read(os.path.join(self.folder, "05-plan.md")) or ""
            ids = [t for t, _ in tdd_check.yaml_todos(plan)] or tdd_check.slice_table_ids(plan)
            if not ids:
                ids, self.slices_unknown = SKELETON, True
            steps, seen_red = [], False
            for t in ids:
                p = t.split("-")[0]
                group = PHASES[PHASE_OF.get(p, 3 if seen_red else 2)]  # <prefix>-NN: scaffold before p11, a slice after it
                seen_red = seen_red or p == "p11"
                steps.append(Step(t, group, p in TDD_GATES, TDD_GATES.get(p)))
        last = {t: cells for _, t, cells in self.history}
        for s in steps:
            result = (last.get(s.id) or [""])[0]
            s.blocked = bool(NOT_FINISHED.match(result))
            ran = s.id in last and not s.blocked
            if s.gate:
                s.done = self.st.get(f"gates.{s.id.split('-')[0]}", "").lower().startswith("approved")
                s.waiting = ran and not s.done
            else:
                s.done = ran
        # Sent back to an earlier step (a review found something): that step and all after it run again.
        ids = [s.id for s in steps]
        if self.next_todo in ids and not self.finished:
            for s in steps[ids.index(self.next_todo):]:
                s.done = False
        return steps

    def queue_steps(self):
        spec, steps = orch_check.FLOWS[self.flow], []
        for r in orch_check.table_rows(orch_check.section(self.text, "Queue")):
            if len(r) < 5:
                continue
            sid, word = r[1].strip("` "), orch_check.status_word(r[4])
            art, gate, stage = spec["todos"].get(sid, (None, False, spec["variable_stage"] or "steps"))
            s = Step(sid, stage.replace("-", " ").capitalize(), gate or "★" in r[2], art)
            s.done = word in (("approved", "skipped") if s.gate else orch_check.FINISHED)
            s.waiting = s.gate and word == "done"
            s.blocked = word == "blocked"
            steps.append(s)
        return steps

    def find_next(self):
        if self.finished or not self.steps:
            return None
        first = next((s for s in self.steps if not s.done), None)
        ids = [s.id for s in self.steps]
        if first is None:
            return None
        if self.next_todo in ids and ids.index(self.next_todo) > ids.index(first.id) and not first.waiting:
            self.checks.append(f"state.md says the next step is {self.next_todo}, but {first.id} before it is not recorded as finished.")
        elif self.next_todo not in ids:
            self.checks.append(f"state.md says the next step is '{self.next_todo}', which is not in this item's list of steps.")
        return first

    # --- counts --------------------------------------------------------------------------------

    def key_count(self):
        if self.flow == "tdd":
            total, green = number(self.st.get("tcLock.approvedTcCount")), number(self.st.get("progress.green"))
            if not total or green is None:
                return ""
            seen = [m for _, _, cells in self.history for c in cells[1:] for m in [re.search(r"(\d+)\s*/\s*(\d+)", c)] if m]
            if seen and int(seen[-1].group(1)) != green:
                self.checks.append(f"state.md says {green} of {total} tests are GREEN, but its last History line says {seen[-1].group(1)}. Run the tests before you trust either.")
            return f"Tests GREEN {green} of {total}"
        fd = {k[len("flowData."):]: v for k, v in self.st.items() if k.startswith("flowData.")}
        if self.flow == "refactor" and fd.get("netTests"):
            return f"Safety net GREEN {fd.get('netGreen', '?')} of {fd['netTests']}"
        if self.flow == "spike" and fd.get("timeboxExperiments"):
            ran = sum(1 for s in self.steps if s.done and s.id not in orch_check.FLOWS["spike"]["todos"])
            return f"Experiments {ran} of {fd['timeboxExperiments']}"
        if self.flow == "review" and fd.get("blocking"):
            return f"Blocking findings {fd['blocking']}"
        if self.flow == "incident" and fd.get("severity"):
            return " · ".join(x for x in (fd["severity"], fd.get("status", "")) if x)
        return ""

    def last_done(self):
        done = {s.id for s in self.steps if s.done}
        for date, t, cells in reversed(self.history):
            if t in done:
                return f"{t} — {shorten(cells[0])} ({date})" if cells and cells[0] else f"{t} ({date})"
        return ""


# --- printing ----------------------------------------------------------------------------------

def grouped(steps, mark_next=None, slices_unknown=False):
    """One line per group, groups in order of first appearance."""
    order, by = [], {}
    for s in steps:
        if s.group not in by:
            order.append(s.group)
            by[s.group] = []
        by[s.group].append(s.id + (" ★" if s.gate else "") + ("  ← next" if s is mark_next else ""))
    if slices_unknown and PHASES[4] in by:
        order.insert(order.index(PHASES[4]), PHASES[3])
        by[PHASES[3]] = ["one step per slice, listed once p07-impl-plan has planned them"]
    width = max((len(g) for g in order), default=0)
    return [f"  {g:<{width}}  {', '.join(by[g])}" for g in order]


def headline(item, count):
    done, total = sum(s.done for s in item.steps), len(item.steps)
    parts = [f"Done {done} of {total}", f"Pending {total - done}"]
    if item.slices_unknown:  # a total would be wrong: preflight, scaffold and slices are not in any file yet
        parts = [f"Done {done}", f"Pending {total - done} + preflight, scaffold and slices (counted once p07 has planned them)"]
    phase = [f"Phase {item.next.group[0]} of 5: {item.next.group[2:]}"] if item.key == "tdd" and item.next else []
    return " · ".join(phase + parts + ([count] if count else []))


def waiting_on_you(item):
    out, q = [], item.st.get("lastRun.todo", "none")
    if q not in ("none", ""):
        out.append(f"your answer to a question from {q}")
    if item.next and item.next.waiting:
        out.append(f'your "approved" for {item.next.id}' + (f" (read {item.next.read})" if item.next.read else ""))
    elif item.next and item.next.blocked:
        out.append(f"{item.next.id} is blocked; see its History line in state.md")
    if item.questions:
        n = len(item.questions)
        out.append(f"{n} open question{'s' if n > 1 else ''} in 01-contract.md, to close before p05-tc-review-gate")
    return out or ["nothing"]


def print_item(item, root, full):
    name = START[item.key][0]
    print(f"{item.id} · {name}" + (f" · {item.title}" if item.title else ""))
    count = item.key_count()
    print(headline(item, count) + (" · FINISHED" if item.finished else ""))
    done, pending = [s for s in item.steps if s.done], [s for s in item.steps if not s.done]
    if full:
        if done:
            print("\nDONE")
            print("\n".join(grouped(done)))
        if pending and not item.finished:
            print("\nPENDING")
            print("\n".join(grouped(pending, item.next, item.slices_unknown)))
        print()
    if item.last_done():
        print(f"Last done:       {item.last_done()}")
    if not item.finished:
        if not full and item.next:
            print(f"Next:            {item.next.id}" + (" ★" if item.next.gate else ""))
        print("Waiting on you:  " + ("\n" + " " * 17).join(waiting_on_you(item)))
        if full:
            for q in item.questions:
                print(" " * 17 + shorten(q))
    for c in item.checks:
        print(f"Check first:     {c}")
    print(f"From:            {os.path.relpath(os.path.join(item.folder, 'state.md'), root)}")


def options_for(item, only_one, dirty, root):
    """[(command, what it does)] for one open item, most useful first."""
    out, nxt, start = [], item.next, f"{START[item.key][1]} {item.id}"
    go = "next" if only_one else start
    notes = sorted(glob.glob(os.path.join(item.folder, "handoff-*.md")))
    if notes and os.path.getmtime(notes[-1]) >= os.path.getmtime(os.path.join(item.folder, "state.md")):
        out.append((f"/pause-safely resume {os.path.relpath(notes[-1], root)}", "pick up the notes from the last session"))
    if item.st.get("lastRun.todo", "none") not in ("none", ""):
        out.append((go, f"see the question from {item.st['lastRun.todo']} again, then answer it"))
    elif nxt is None:
        out.append((go, "every step is finished; close it"))
    elif item.checks and item.next_todo != nxt.id and not nxt.waiting:
        out.append((f"proceed to {nxt.id}", "run the step with no finished record (or add its History line if it was done)"))
    elif nxt.waiting:
        out.append(("approved" if only_one else start, f"pass {nxt.id}" + (f" after reading {nxt.read}" if nxt.read else "")
                    + ("" if only_one else ', then type "approved"')))
        out.append(("say what to change", f"{nxt.id} stays open until you approve"))
    elif nxt.gate:
        out.append((go, f"show {nxt.id} for your review" + (f" ({nxt.read})" if nxt.read else "")))
    else:
        out.append((go, f"run {nxt.id}"))
        rest = item.steps[item.steps.index(nxt):]
        run = []
        for s in rest:
            if s.gate or s.group != nxt.group:
                break
            run.append(s)
        if only_one and len(run) > 1 and item.key != "bugfix" and nxt.group in (PHASES[3], "Refactoring"):
            out.append((f"run {run[0].id} to {run[-1].id}", f"run these {len(run)} in a row; stops at the first problem"))
    if item.questions:
        yours = next((q for q in item.questions if "(waiting" not in q.split(":")[0]), item.questions[0])
        out.append((f"{yours.split(':')[0].split()[0]}: <your answer>", "answer an open question; the rule goes into the contract"))
    if only_one and dirty and item.flow in ("tdd", "refactor") and any(s.done for s in item.steps):
        out.append(("commit", f"save the last finished step ({dirty} changed file{'s' if dirty != 1 else ''} in the repo)"))
    if item.key == "tdd" and item.st.get("tcLock.locked", "false").lower() == "true":
        out.append((f"/requirement-changed {item.id} <what changed>", "the requirement changed, or a locked test looks wrong"))
    out.append((f"/pause-safely {item.id}", "stop here and save the context"))
    return out


def print_options(options, start=1):
    width = min(max(len(c) for c, _ in options), 52)
    for i, (cmd, what) in enumerate(options, start):
        print(f"  {i:>2}. {cmd:<{width}}  {what}")
    return start + len(options)


def uncommitted(root):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    try:
        r = subprocess.run(["git", "-C", root, "status", "--porcelain", "-uall"], capture_output=True, text=True, env=env, timeout=20)
        return len(r.stdout.splitlines()) if r.returncode == 0 else 0
    except (OSError, subprocess.SubprocessError):
        return 0


def main(argv):
    if any(a in ("-h", "--help") for a in argv[1:]) or len(argv) > 3:
        print(__doc__)
        return 2
    args = argv[1:]
    where = args.pop(0) if args and os.path.isdir(args[0]) else os.getcwd()
    want = args.pop(0) if args else None
    if args:
        print(__doc__)
        return 2
    root = orch_check.git_root(where) or os.path.abspath(where)

    items = [Item(os.path.dirname(p)) for base in ("docs", "local-docs")
             for p in glob.glob(os.path.join(root, base, "*", "*", "state.md"))]
    bad = [i for i in items if not i.readable]
    items = [i for i in items if i.readable]
    items.sort(key=lambda i: os.path.getmtime(os.path.join(i.folder, "state.md")), reverse=True)
    items.sort(key=lambda i: i.flow != "incident")  # stable: production first, then the most recent work

    print(f"━━ What to do · {os.path.basename(root)} ━━\n")
    if want:
        hits = [i for i in items if i.id.lower() == want.lower() or os.path.basename(i.folder).lower() == want.lower()]
        if not hits:
            print(f"No work item '{want}' here. Known: {', '.join(i.id for i in items) or 'none'}")
            return 1
        shown = hits
    else:
        shown = [i for i in items if not i.finished]
    open_items = [i for i in shown if not i.finished]

    if not items:
        print("Nothing is recorded in this repo yet (no docs/<flow>/<ID>/state.md).\n")
    elif not shown:
        print("Nothing is open.\n")
    for item in shown:
        print_item(item, root, full=len(shown) == 1)
        print()
    if len(shown) > 1:
        print("Full list for one of them: /what-to-do <ID>\n")
    for i in bad:
        print(f"Could not read {os.path.relpath(os.path.join(i.folder, 'state.md'), root)}: no known flow: in its YAML block.\n")

    finished = [i for i in items if i.finished and i not in shown]
    if finished and not want:
        finished.sort(key=lambda i: i.history[-1][0] if i.history else "", reverse=True)
        print("FINISHED BEFORE")
        for i in finished[:5]:
            print(f"  {i.id} · {START[i.key][0]}" + (f" · {i.title}" if i.title else ""))
        if len(finished) > 5:
            print(f"  … and {len(finished) - 5} more")
        print()

    n, dirty = 1, uncommitted(root)
    for item in open_items:
        print("YOU CAN" + (f" · {item.id}" if len(open_items) > 1 else ""))
        n = print_options(options_for(item, len(open_items) == 1 and not want or len([i for i in items if not i.finished]) == 1, dirty, root), n)
        print()
    if not want:
        agents = orch_check.read(os.path.join(root, "AGENTS.md")) or ""
        fresh = [] if "## AI orchestrator" in agents else [("/setup-repo", "do this first: this repo is not set up yet")]
        print("OR START SOMETHING NEW" if open_items else "YOU CAN START")
        print_options(fresh + NEW_WORK, n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
