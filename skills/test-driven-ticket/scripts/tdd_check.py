#!/usr/bin/env python3
"""Read-only consistency checker for a TDD ticket folder (docs/tdd/<TICKET>).

Usage:
    python3 tdd_check.py <ticket-dir> [--plan <cursor-plan-file>]

Exit code 0 = no errors (warnings allowed), 1 = errors found, 2 = bad usage.
Standard library only. Never modifies files.
"""
import os
import re
import sys

STAGES = [
    "contract", "recon", "test-design", "locked", "planning", "scaffolding",
    "test-suite", "red-baseline", "implementing", "openapi", "review",
    "quality-gate", "done",
]
# artifact -> first stage at which it must exist
REQUIRED = [
    ("01-contract.md", "contract"),
    ("02-recon.md", "recon"),
    ("03-test-cases.md", "test-design"),
    ("04-lock-ledger.md", "locked"),
    ("05-plan.md", "planning"),
    ("06-tc-mapping.md", "red-baseline"),
]
TC_RE = re.compile(r"\bTC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3,}\b")
TC_RANGE_RE = re.compile(r"\b(TC-[A-Z0-9]+(?:-[A-Z0-9]+)*-)(\d{3,})\.\.(?:TC-[A-Z0-9]+(?:-[A-Z0-9]+)*-)?(\d{1,})\b")
TODO_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)+$")
STOP_RE = re.compile(r"STOP\s*[—–-]+\s*ask approval before\s+([a-z0-9-]+)\.?\s*$")

errors, warnings, oks = [], [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def ok(msg):
    oks.append(msg)


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def git_root(path):
    """Nearest folder at or above path that holds .git (a folder, or a file in a worktree)."""
    cur = os.path.abspath(path)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def check_repo(state, tdir):
    repo = state.get("repo", "")
    if not repo or repo.startswith("<"):
        err("state.md has no repo: line (absolute repo root) — subagent briefs need it; add it before any subagent runs")
        return
    root = git_root(tdir)
    if root and os.path.realpath(repo) != os.path.realpath(root):
        err(f"state.md repo: {repo} but this ticket folder is in the git repo {root} — fix repo: before any subagent runs")
    else:
        ok(f"repo: {repo}")


def yaml_blocks(text):
    return re.findall(r"```ya?ml\s*\n(.*?)```", text, flags=re.S)


def parse_simple_yaml(block):
    """Scalars only, nested by indentation: returns {'a.b.c': 'value'}."""
    out, stack = {}, []  # stack of (indent, key)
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


def expand_ranges(text):
    ids = set(TC_RE.findall(text))
    for prefix, start, end in TC_RANGE_RE.findall(text):
        width = len(start)
        s, e = int(start), int(end)
        if e < s:  # shorthand like 001..6
            continue
        for n in range(s, e + 1):
            ids.add(f"{prefix}{n:0{width}d}")
    return ids


def to_int(value, default=None):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def defined_tcs(text):
    """TC IDs on their own definition line: 'TC-X-001', '### TC-X-001', 'Test Case ID: TC-X-001'."""
    counts = {}
    pat = re.compile(r"^\s*(?:#+\s*)?(?:\*\*)?(?:Test Case ID:\s*)?(?:\*\*)?(TC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3,})(?:\*\*)?\s*$")
    for line in text.splitlines():
        m = pat.match(line)
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return counts


def slice_table_ids(text):
    ids = []
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        cand = cells[1]
        if TODO_ID_RE.match(cand) and not set(cand) <= set("-"):
            ids.append(cand)
    return ids


def yaml_todos(text):
    """Returns list of (id, content) from '- id:' / 'content:' lines."""
    todos, current = [], None
    for raw in text.splitlines():
        m = re.match(r"^\s*-\s*id:\s*[\"']?([a-z0-9-]+)[\"']?\s*$", raw)
        if m:
            current = [m.group(1), ""]
            todos.append(current)
            continue
        m = re.match(r"^\s*content:\s*(.*)$", raw)
        if m and current is not None and not current[1]:
            current[1] = m.group(1).strip().strip("\"'")
    return [tuple(t) for t in todos]


def expected_green_by_slice(plan_text):
    """Map slice todo id -> set of TC IDs in its 'Expected GREEN' field."""
    result, current_id, collecting = {}, None, False
    field_re = re.compile(r"^\s*([A-Z][A-Za-z /]+):")
    for line in plan_text.splitlines():
        m = re.match(r"^\s*Todo ID:\s*([a-z0-9-]+)", line)
        if m:
            current_id, collecting = m.group(1), False
            result.setdefault(current_id, set())
            continue
        if current_id is None:
            continue
        if re.match(r"^\s*Expected GREEN:", line):
            collecting = True
            result[current_id] |= expand_ranges(line)
            continue
        fm = field_re.match(line)
        if fm and collecting:
            collecting = False
        if line.strip().startswith("```"):
            collecting = False
        if collecting:
            result[current_id] |= expand_ranges(line)
    return result


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    tdir = argv[1]
    plan_file = None
    if "--plan" in argv:
        i = argv.index("--plan")
        plan_file = argv[i + 1] if i + 1 < len(argv) else None

    if not os.path.isdir(tdir):
        print(f"ERROR: not a folder: {tdir}")
        return 1

    # --- state.md ---
    state_text = read(os.path.join(tdir, "state.md"))
    if state_text is None:
        err("state.md missing (create it from test-driven-ticket/references/state-template.md)")
        return report()
    blocks = yaml_blocks(state_text)
    if not blocks:
        err("state.md has no ```yaml block")
        return report()
    state = parse_simple_yaml(blocks[0])
    stage = state.get("stage", "")
    check_repo(state, tdir)

    if state.get("type", "story") == "bugfix":
        bug_stages = ["bug-repro", "bug-root-cause", "bug-fix", "bug-close", "done"]
        if stage not in bug_stages:
            err(f"bugfix ticket: stage '{stage}' is not one of: {', '.join(bug_stages)}")
            return report()
        ok(f"bugfix ticket — stage={stage}, nextTodo={state.get('nextTodo', '?')}")
        bug = read(os.path.join(tdir, "bug.md"))
        idx = bug_stages.index(stage)
        if idx >= 1 and bug is None:
            err("bug.md missing (needed from bug-root-cause)")
        if bug is not None:
            for section, needed in (("Reproduction", 1), ("Root cause", 2), ("Fix", 3), ("Regression", 4)):
                if idx >= needed and not re.search(rf"^#+\s*{section}", bug, flags=re.M | re.I):
                    err(f"bug.md has no '{section}' section but stage is '{stage}'")
        if stage == "done" and state.get("qualityGate") != "pass":
            warn("bugfix done but qualityGate is not 'pass'")
        return report()
    if stage not in STAGES:
        err(f"state.md stage '{stage}' is not one of: {', '.join(STAGES)}")
        return report()
    ok(f"state.md readable — stage={stage}, nextTodo={state.get('nextTodo', '?')}")
    stage_idx = STAGES.index(stage)

    # --- gate approvals (★): a stage may start only after the gates before it were approved ---
    needs = [("locked", ["p05", "p06"]), ("scaffolding", ["p08"]), ("implementing", ["p10", "p11"]), ("done", ["p17"])]
    has_gates = any(k.startswith("gates.") for k in state)
    if not has_gates:
        if stage_idx > STAGES.index("test-design"):
            err("state.md has no gates: block but the ticket is past test design — add it from the state template and record each approval")
        else:
            warn("state.md has no gates: block (older ticket) — add it from the state template")
    else:
        required = set()
        for from_stage, gates in needs:
            if stage_idx >= STAGES.index(from_stage):
                required.update(gates)
        # also from the queue: every gate todo before nextTodo must be approved (does not depend on stage being set)
        plan_todos = [t for t, _ in yaml_todos(read(os.path.join(tdir, "05-plan.md")) or "")]
        nxt = state.get("nextTodo", "")
        if nxt in plan_todos:
            for t in plan_todos[:plan_todos.index(nxt)]:
                g = t.split("-")[0]
                if g in ("p05", "p06", "p08", "p10", "p11", "p17"):
                    required.add(g)
        elif nxt == "none" and plan_todos:
            required.update(("p05", "p06", "p08", "p10", "p11", "p17"))
        for g in sorted(required):
            if not state.get(f"gates.{g}", "").lower().startswith("approved"):
                err(f"gate {g} is not approved (gates.{g}: {state.get(f'gates.{g}', 'missing')}) but later work started (stage '{stage}', nextTodo '{nxt}') — no work past a gate without an explicit approval")

    # --- artifacts per stage ---
    for name, needed_at in REQUIRED:
        if stage_idx >= STAGES.index(needed_at) and not os.path.exists(os.path.join(tdir, name)):
            err(f"{name} missing but stage is '{stage}' (needed from '{needed_at}')")

    locked = state.get("tcLock.locked", "false").lower() == "true"
    approved = to_int(state.get("tcLock.approvedTcCount"), 0)
    if stage_idx >= STAGES.index("locked") and not locked:
        err(f"stage is '{stage}' but tcLock.locked is not true")

    # --- test cases ---
    tc_text = read(os.path.join(tdir, "03-test-cases.md"))
    defined = set()
    if tc_text is not None:
        counts = defined_tcs(tc_text)
        dups = sorted(k for k, v in counts.items() if v > 1)
        if dups:
            err(f"duplicate TC definitions in 03-test-cases.md: {', '.join(dups)}")
        defined = set(counts)
        if not defined:
            defined = set(TC_RE.findall(tc_text))
            if defined:
                warn("no TC definition lines found (ID alone on a line or 'Test Case ID: …'); using every TC ID mentioned")
        if defined:
            ok(f"03-test-cases.md: {len(defined)} test cases")
        if locked:
            if approved != len(defined):
                err(f"tcLock.approvedTcCount={approved} but 03-test-cases.md defines {len(defined)}")
            if "LOCKED" not in tc_text:
                warn("03-test-cases.md has no 'LOCKED vN' status line")

    # --- ledger ---
    ledger = read(os.path.join(tdir, "04-lock-ledger.md"))
    if ledger is not None and locked:
        entries = len(re.findall(r"^\s*changeId:\s*TC-CHG-\d+", ledger, flags=re.M))
        total = to_int(state.get("tcLock.postLockChanges.total"), 0)
        if entries != total:
            err(f"ledger has {entries} change entries but state says postLockChanges.total={total}")
        else:
            ok(f"ledger consistent: {entries} post-lock changes")
        agent = to_int(state.get("tcLock.postLockChanges.initiatorAGENT"), 0)
        if agent:
            warn(f"{agent} post-lock change(s) initiated by the agent — target is 0")

    # --- plan ---
    plan = read(os.path.join(tdir, "05-plan.md"))
    if plan is not None:
        table = slice_table_ids(plan)
        todo_src = plan
        if plan_file:
            extra = read(plan_file)
            if extra is None:
                err(f"--plan file not readable: {plan_file}")
            else:
                todo_src = extra
        todos = yaml_todos(todo_src)
        todo_ids = [t[0] for t in todos]

        if not todos:
            warn("no Cursor YAML todos found in 05-plan.md (add the todos block, or pass --plan <file>)")
        else:
            if len(todos) < 15:
                err(f"only {len(todos)} YAML todos — a full story needs about 15 or more (one per phase and slice)")
            dup_ids = sorted({i for i in todo_ids if todo_ids.count(i) > 1})
            if dup_ids:
                err(f"duplicate todo ids: {', '.join(dup_ids)}")
            if table and table != todo_ids:
                missing = [i for i in table if i not in todo_ids]
                extra_ids = [i for i in todo_ids if i not in table]
                detail = []
                if missing:
                    detail.append("in table only: " + ", ".join(missing))
                if extra_ids:
                    detail.append("in YAML only: " + ", ".join(extra_ids))
                if not detail:
                    detail.append("same ids, different order")
                err("slice table and YAML todos differ — " + "; ".join(detail))
            elif table:
                ok(f"slice table and YAML todos match ({len(todo_ids)} todos)")
            for idx, (tid, content) in enumerate(todos):
                if idx == len(todos) - 1:
                    if "STOP" not in content:
                        err(f"last todo {tid}: content has no STOP")
                    continue
                m = STOP_RE.search(content)
                nxt = todo_ids[idx + 1]
                if not m:
                    err(f"todo {tid}: content must end with 'STOP — ask approval before {nxt}.'")
                elif m.group(1) != nxt:
                    err(f"todo {tid}: STOP names '{m.group(1)}' but the next todo is '{nxt}'")
            nt = state.get("nextTodo")
            if nt and stage != "done" and nt not in todo_ids:
                warn(f"state nextTodo '{nt}' is not in the YAML todos")

        if locked and defined:
            by_slice = expected_green_by_slice(plan)
            owners = {}
            for sid, tcs in by_slice.items():
                for tc in tcs:
                    owners.setdefault(tc, []).append(sid)
            unassigned = sorted(defined - set(owners))
            multi = sorted(tc for tc, s in owners.items() if len(s) > 1 and tc in defined)
            unknown = sorted(set(owners) - defined)
            if not by_slice:
                warn("no 'Todo ID:' slice blocks with 'Expected GREEN:' found in 05-plan.md")
            else:
                if unassigned:
                    err(f"{len(unassigned)} locked TC(s) not in any slice's Expected GREEN: {', '.join(unassigned)}")
                if multi:
                    err("TC(s) expected GREEN in more than one slice: " + ", ".join(f"{t} ({'/'.join(owners[t])})" for t in multi))
                if unknown:
                    warn(f"plan mentions TC IDs that are not in 03-test-cases.md: {', '.join(unknown)}")
                if not unassigned and not multi:
                    ok(f"every locked TC is assigned to exactly one slice ({len(defined)})")

    # --- mapping ---
    mapping = read(os.path.join(tdir, "06-tc-mapping.md"))
    if mapping is not None and defined:
        mapped = expand_ranges(mapping)
        missing = sorted(defined - mapped)
        if missing:
            err(f"{len(missing)} locked TC(s) not mapped to a test method in 06-tc-mapping.md: {', '.join(missing)}")
        else:
            ok(f"every locked TC is mapped to a test method ({len(defined)})")

    # --- progress sanity ---
    green = to_int(state.get("progress.green"), 0)
    if approved and green > approved:
        err(f"progress.green={green} is more than approvedTcCount={approved}")
    if stage_idx >= STAGES.index("openapi") and approved and green != approved:
        err(f"stage is '{stage}' but only {green}/{approved} locked TCs are GREEN")
    if stage == "done" and state.get("qualityGate") != "pass":
        err("stage is 'done' but qualityGate is not 'pass'")

    return report()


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
