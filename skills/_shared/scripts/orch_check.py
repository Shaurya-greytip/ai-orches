#!/usr/bin/env python3
"""Read-only consistency checker for a refactor, spike, review or incident work folder.

Usage:
    python3 orch_check.py <work-dir>

Checks state.md against the flow's rules: repo, queue order, gate approvals,
required artifacts, history lines and the flow's own invariants.
Exit code 0 = no errors (warnings allowed), 1 = errors found, 2 = bad usage.
Standard library only. Never modifies files. (TDD tickets use tdd_check.py.)
"""
import os
import re
import sys

# Per flow: stages in order; fixed todos -> (artifact or None, gate, stage while it is next);
# the fixed todo after which variable <prefix>-NN-<slug> todos may appear, and their stage.
FLOWS = {
    "refactor": {
        "stages": ["goal", "recon", "safety-net", "planning", "refactoring", "review", "learnings", "done"],
        "todos": {
            "r01-goal": ("01-goal.md", True, "goal"),
            "r02-recon": ("02-recon.md", False, "recon"),
            "r03-baseline": ("03-safety-net.md", False, "safety-net"),
            "r04-safety-net": ("03-safety-net.md", False, "safety-net"),
            "r05-net-gate": ("03-safety-net.md", True, "safety-net"),
            "r06-plan": ("04-plan.md", True, "planning"),
            "r90-equivalence": ("05-review.md", False, "review"),
            "r91-verify": ("05-review.md", True, "review"),
            "r95-learnings": (None, False, "learnings"),
            "r99-close": ("06-summary.md", False, "learnings"),
        },
        "variable_after": "r06-plan",
        "variable_end": "r99-close",      # steps, review-fix steps and drop-pins sit anywhere before the close
        "variable_stage": "refactoring",
    },
    "spike": {
        "stages": ["question", "prior-art", "design", "experimenting", "findings", "learnings", "done"],
        "todos": {
            "s01-question": ("01-question.md", True, "question"),
            "s02-prior-art": ("02-prior-art.md", False, "prior-art"),
            "s03-experiments": ("03-experiments.md", True, "design"),
            "s90-findings": ("04-findings.md", True, "findings"),
            "s95-learnings": (None, False, "learnings"),
            "s99-dispose": (None, False, "learnings"),
        },
        "variable_after": "s03-experiments",
        "variable_stage": "experimenting",
    },
    "review": {
        "stages": ["context", "recon", "build", "review", "comments", "post", "learnings", "done"],
        "todos": {
            "v01-context": ("01-context.md", False, "context"),
            "v02-recon": ("02-recon.md", False, "recon"),
            "v03-build": ("03-build.md", False, "build"),
            "v04-review": ("04-findings.md", False, "review"),
            "v05-comments": ("05-comments.md", True, "comments"),
            "v06-post": ("05-comments.md", True, "post"),
            "v95-learnings": (None, False, "learnings"),
            "v99-close": (None, False, "learnings"),
        },
        "variable_after": None,
        "variable_stage": None,
    },
    "incident": {
        "stages": ["triage", "evidence", "mitigation", "stabilized", "root-cause", "fix", "postmortem", "learnings", "done"],
        "todos": {
            "i01-triage": ("01-incident.md", False, "triage"),
            "i02-evidence": ("02-evidence.md", False, "evidence"),
            "i03-mitigate": ("03-mitigation.md", True, "mitigation"),
            "i04-stabilized": ("03-mitigation.md", False, "stabilized"),
            "i05-root-cause": ("04-root-cause.md", False, "root-cause"),
            "i06-fix": (None, False, "fix"),
            "i07-postmortem": ("05-postmortem.md", True, "postmortem"),
            "i95-learnings": (None, False, "learnings"),
            "i99-close": (None, False, "learnings"),
        },
        "variable_after": "i03-mitigate",
        "variable_stage": "mitigation",
    },
}
FINISHED = ("done", "approved", "skipped")

errors, warnings, oks = [], [], []


def err(m): errors.append(m)
def warn(m): warnings.append(m)
def ok(m): oks.append(m)


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def parse_yaml(block):
    """Scalars only, nested by indentation: {'a.b': 'value'}; inline lists kept as text."""
    out, stack = {}, []
    for raw in block.splitlines():
        line = re.sub(r"\s+#.*$", "", raw.rstrip())
        if not line.strip() or line.lstrip().startswith(("#", "- ")):
            continue
        m = re.match(r"^(\s*)([A-Za-z0-9_.-]+):\s*(.*)$", line)
        if not m:
            continue
        indent, key, value = len(m.group(1)), m.group(2), m.group(3).strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        path = ".".join([k for _, k in stack] + [key])
        if value:
            out[path] = value.strip("\"'")
        else:
            stack.append((indent, key))
    return out


def section(text, title):
    m = re.search(rf"^##\s+{re.escape(title)}\s*$(.*?)(?=^##\s|\Z)", text, flags=re.M | re.S)
    return m.group(1) if m else None


def table_rows(text):
    rows = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|\s*-{3,}", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    return rows[1:] if rows else []  # drop the header row


def git_root(path):
    cur = os.path.abspath(path)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def status_word(s):
    """'approved 2026-12-13' -> 'approved'; 'skipped: reason' -> 'skipped'."""
    head = s.split(":")[0].strip().lower()
    return head.split()[0] if head else ""


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    wdir = argv[1]
    if not os.path.isdir(wdir):
        print(f"ERROR: not a folder: {wdir}")
        return 1
    text = read(os.path.join(wdir, "state.md"))
    if text is None:
        err("state.md missing (copy _shared/references/state-template.md)")
        return report()
    blocks = re.findall(r"```ya?ml\s*\n(.*?)```", text, flags=re.S)
    if not blocks:
        err("state.md has no ```yaml block")
        return report()
    st = parse_yaml(blocks[0])
    flow = st.get("flow", "")
    if flow == "tdd":
        err("this is a TDD ticket: use test-driven-ticket/scripts/tdd_check.py")
        return report()
    if flow not in FLOWS:
        err(f"flow '{flow}' is not one of: {', '.join(FLOWS)}")
        return report()
    spec = FLOWS[flow]
    stage = st.get("stage", "")
    if stage not in spec["stages"]:
        err(f"stage '{stage}' is not one of: {', '.join(spec['stages'])}")
    ok(f"{flow} · {st.get('id', '?')} · stage={stage} · nextTodo={st.get('nextTodo', '?')}")

    # repo
    repo = st.get("repo", "")
    if not repo or repo.startswith("<"):
        err("state.md has no repo: (absolute repo root) — subagent briefs need it")
    else:
        root = git_root(wdir)
        if root and os.path.realpath(repo) != os.path.realpath(root):
            err(f"repo: {repo} but this work folder is in the git repo {root}")
        else:
            ok(f"repo: {repo}")

    # queue
    rows = table_rows(section(text, "Queue"))
    if not rows:
        err("state.md has no ## Queue table")
        return report()
    queue = []
    for r in rows:
        if len(r) < 5:
            err(f"queue row has {len(r)} cells, needs 5 (#, Todo, Gate, Runs in, Status): {' | '.join(r)}")
            continue
        queue.append({"id": r[1].strip("` "), "gate": "★" in r[2], "runs": r[3], "status": r[4]})
    ids = [q["id"] for q in queue]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        err(f"duplicate todo ids in the queue: {', '.join(dup)}")
    prefix = st.get("prefix", "px")
    var_re = re.compile(rf"^{re.escape(prefix)}-\d{{2,}}-[a-z0-9-]+$")
    for todo_id, (_, gate, _) in spec["todos"].items():
        if todo_id not in ids:
            err(f"fixed todo {todo_id} missing from the queue")
        elif gate and not next(q for q in queue if q["id"] == todo_id)["gate"]:
            err(f"{todo_id} must be marked ★ (a hard gate)")
    for q in queue:
        if q["id"] not in spec["todos"] and not var_re.match(q["id"]):
            err(f"todo id '{q['id']}' is neither a fixed {flow} todo nor '{prefix}-NN-<slug>'")
        if status_word(q["status"]) not in ("pending", "blocked", "done", "approved", "skipped"):
            err(f"{q['id']}: status '{q['status']}' is not pending | blocked | done | approved | skipped: <reason>")
        if status_word(q["status"]) == "approved" and not q["gate"]:  # harmless, but say so
            warn(f"{q['id']} is 'approved' but is not a gate; use 'done'")
    # variable todos sit after their planning gate and before the next fixed todo
    if spec["variable_after"] and spec["variable_after"] in ids:
        start = ids.index(spec["variable_after"])
        later_fixed = [i for i, x in enumerate(ids) if x in spec["todos"] and i > start]
        if spec.get("variable_end") in ids:
            end = ids.index(spec["variable_end"])
        else:
            end = later_fixed[0] if later_fixed else len(ids)
        for i, x in enumerate(ids):
            if var_re.match(x) and not (start < i < end):
                err(f"{x} is outside its block (after {spec['variable_after']}, before {ids[end] if end < len(ids) else 'the end'})")
    # fixed todos keep their order
    fixed_pos = [ids.index(t) for t in spec["todos"] if t in ids]
    if fixed_pos != sorted(fixed_pos):
        err("fixed todos are out of order: " + ", ".join(t for t in spec["todos"] if t in ids))

    # order and gates: a gate is finished only when approved (or skipped); "done" means waiting for approval
    def finished(q):
        w = status_word(q["status"])
        return w in ("approved", "skipped") if q["gate"] else w in FINISHED
    first_open = next((i for i, q in enumerate(queue) if not finished(q)), None)
    for i, q in enumerate(queue):
        s = status_word(q["status"])
        if first_open is None or i <= first_open or s not in ("done", "approved"):
            continue
        blocker = queue[first_open]
        if blocker["gate"]:
            err(f"{q['id']} is {s} but gate {blocker['id']} is not approved — work went past a gate without an explicit approval")
        else:
            err(f"{q['id']} is {s} but an earlier todo ({blocker['id']}) is not finished — one todo at a time, in order")
    expected_next = queue[first_open]["id"] if first_open is not None else "none"
    nxt = st.get("nextTodo", "")
    if first_open is None:
        if stage != "done":
            warn("every todo is finished but stage is not 'done'")
        else:
            ok("all todos finished")
    elif nxt != expected_next:
        err(f"nextTodo is '{nxt}' but the first unfinished todo in the queue is '{expected_next}'")
    else:
        if expected_next in spec["todos"]:
            want = spec["todos"][expected_next][2]
        else:  # a numbered step: planned steps have the flow's step stage; a fix added after a later fixed todo has none
            pos = ids.index(expected_next)
            after_fixed = [t for t in spec["todos"] if t in ids and ids.index(t) < pos]
            want = spec["variable_stage"] if after_fixed and after_fixed[-1] == spec["variable_after"] else None
        if want and stage != want:
            warn(f"stage is '{stage}' but the next todo {expected_next} belongs to stage '{want}' — set stage: {want}")
        waiting = queue[first_open]["gate"] and status_word(queue[first_open]["status"]) == "done"
        ok(f"queue consistent: {sum(1 for q in queue if finished(q))}/{len(queue)} finished"
           + (f" · gate {expected_next} is waiting for an explicit approval" if waiting else ""))
    if st.get("batch", "none") not in ("none", "") and first_open is not None and queue[first_open]["gate"]:
        err(f"batch '{st.get('batch')}' is set but the next todo {expected_next} is a gate — batches stop at gates")

    # artifacts and history
    history = section(text, "History") or ""
    for q in queue:
        s = status_word(q["status"])
        if s not in ("done", "approved"):
            continue
        art = spec["todos"].get(q["id"], (None, False, None))[0]
        if art and not os.path.isfile(os.path.join(wdir, art)):
            err(f"{q['id']} is {s} but {art} is missing")
        if q["id"] not in history:
            warn(f"{q['id']} is {s} but has no History line")
    for lesson in re.findall(r"lessons/[\w.-]+\.md", st.get("compound.lessons", "") + " " + " ".join(re.findall(r"lessons/[\w.-]+\.md", blocks[0]))):
        if not os.path.isfile(os.path.join(wdir, lesson)):
            warn(f"compound.lessons lists {lesson} but the file is missing")

    flow_rules(flow, st, queue, wdir, prefix, var_re)
    return report()


def done(queue, todo):
    q = next((q for q in queue if q["id"] == todo), None)
    return q is not None and status_word(q["status"]) in FINISHED


def flow_rules(flow, st, queue, wdir, prefix, var_re):
    fd = {k[len("flowData."):]: v for k, v in st.items() if k.startswith("flowData.")}
    if flow == "refactor":
        steps = [q for q in queue if var_re.match(q["id"])]
        if done(queue, "r06-plan") and not steps:
            err("r06-plan is approved but the queue has no refactoring steps")
        tests, green = fd.get("netTests"), fd.get("netGreen")
        if any(status_word(q["status"]) == "done" for q in steps):
            if not (tests and green and tests.isdigit() and green.isdigit()):
                err("refactoring steps ran but flowData.netTests / netGreen are not recorded")
            elif int(green) < int(tests):
                err(f"safety net is RED ({green}/{tests}) — a refactor step must leave every net test GREEN")
        if fd.get("behaviorChanges", "0") not in ("0", "none"):
            err(f"flowData.behaviorChanges = {fd.get('behaviorChanges')} — a refactor changes no behavior; move that change to a TDD story or bug")
    elif flow == "spike":
        budget = fd.get("timeboxExperiments", "")
        run = sum(1 for q in queue if var_re.match(q["id"]) and status_word(q["status"]) == "done")
        if budget.isdigit() and run > int(budget):
            warn(f"{run} experiments run against a time box of {budget} — write findings with what is known")
        if fd.get("merged", "never") not in ("never", "no", "false"):
            err("flowData.merged is set — spike code is never merged; rebuild it test-first as a story")
        if done(queue, "s99-dispose") and fd.get("disposed", "no") in ("no", "false", ""):
            err("s99-dispose is done but flowData.disposed does not say how (deleted | archived:<tag>)")
    elif flow == "review":
        posted = fd.get("posted", "no")
        if posted not in ("no", "false") and not (next((q for q in queue if q["id"] == "v06-post"), {}).get("status", "").lower().startswith("approved")):
            err("flowData.posted is set but v06-post was not approved — nothing is posted without an explicit approval")
        if done(queue, "v99-close") and fd.get("worktree", "none") not in ("none", "removed", ""):
            warn(f"review closed but worktree {fd.get('worktree')} is still recorded — remove it")
    elif flow == "incident":
        sev = fd.get("severity", "")
        if done(queue, "i01-triage") and not re.match(r"^SEV[1-4]$", sev):
            err("i01-triage is done but flowData.severity is not SEV1–SEV4")
        if done(queue, "i04-stabilized") and fd.get("stabilizedAt", "") in ("", "none"):
            err("i04-stabilized is done but flowData.stabilizedAt (UTC time the user confirmed recovery) is empty")
        pm = read(os.path.join(wdir, "05-postmortem.md"))
        if pm and done(queue, "i07-postmortem"):
            items = table_rows(section(pm, "Action items"))
            if not items:
                err("05-postmortem.md has no '## Action items' table")
            for r in items:
                if len(r) >= 3 and (not r[2] or r[2].startswith("<")):
                    warn(f"postmortem action without an owner: {r[0] if r else '?'}")


def report():
    for m in oks:
        print(f"OK:    {m}")
    for m in warnings:
        print(f"WARN:  {m}")
    for m in errors:
        print(f"ERROR: {m}")
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
