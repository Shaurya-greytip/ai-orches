#!/usr/bin/env python3
"""Validate docs/solutions learnings: schema, track fields, cited paths, leftovers.

Usage:
    python3 learning_check.py <file.md | dir> [...] [--root <repo root>] [--summary]

Checks (read-only):
  - frontmatter present; required fields; enum values; date format
  - bug track: symptoms (1-5), root_cause, resolution_type; knowledge track: applies_when (warn)
  - status: stale needs stale_reason and stale_date
  - track body sections present (warn)
  - category matches the folder (warn); no date in the filename (warn)
  - every cited repo path exists; path:line is within the file
  - no drafting leftovers (<TODO>, TBD, template placeholders)
  - duplicate titles across the files checked (warn)
Exit 1 if any ERROR.
"""
import os
import re
import sys

BUG = ["build_error", "test_failure", "runtime_error", "performance_issue", "database_issue",
       "security_issue", "ui_bug", "integration_issue", "logic_error"]
KNOWLEDGE = ["architecture_pattern", "design_pattern", "tooling_decision", "convention", "workflow_issue",
             "developer_experience", "documentation_gap", "best_practice"]
SEVERITY = ["critical", "high", "medium", "low"]
RESOLUTION = ["code_fix", "migration", "config_change", "test_fix", "dependency_update", "environment_setup",
              "workflow_improvement", "documentation_update", "tooling_addition", "seed_data_update"]
REQUIRED = ["title", "date", "module", "problem_type", "severity", "tags", "category"]
BUG_SECTIONS = ["Problem", "Symptoms", "What Didn't Work", "Solution", "Why This Works", "Prevention"]
KNOW_SECTIONS = ["Context", "Guidance", "Why This Matters", "When to Apply", "Examples"]
LEFTOVERS = [r"<TODO", r"\bTBD\b", r"<one-line", r"<observable symptom>", r"<keyword>", r"\bLearning \d+\b", r"XXX"]
PATH_RE = re.compile(r"`([A-Za-z0-9_.\-/]+/[A-Za-z0-9_.\-]+\.[A-Za-z0-9]+)(?::(\d+))?`")

results = {"error": 0, "warn": 0, "files": 0, "stale": 0}
titles = {}


def say(level, path, msg):
    results[level] += 1
    print(f"{level.upper():5} {path}: {msg}")


def parse_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, flags=re.S)
    if not m:
        return None, text
    fm, body, key = {}, m.group(2), None
    for raw in m.group(1).splitlines():
        line = re.sub(r"\s+#.*$", "", raw.rstrip())
        if not line.strip():
            continue
        item = re.match(r"^\s*-\s*(.*)$", line)
        if item and key:
            fm.setdefault(key, [])
            if isinstance(fm[key], list):
                fm[key].append(item.group(1).strip().strip("\"'"))
            continue
        kv = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if not kv:
            continue
        key, val = kv.group(1), kv.group(2).strip()
        if val.startswith("[") and val.endswith("]"):
            fm[key] = [v.strip().strip("\"'") for v in val[1:-1].split(",") if v.strip()]
        elif val:
            fm[key] = val.strip("\"'")
        else:
            fm[key] = []
    return fm, body


def find_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, ".git")):  # a folder, or a file in a worktree
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return os.path.abspath(start)
        d = parent


def check(path, root):
    results["files"] += 1
    text = open(path, encoding="utf-8", errors="replace").read()
    fm, body = parse_frontmatter(text)
    rel = os.path.relpath(path, root)
    if fm is None:
        say("error", rel, "no YAML frontmatter")
        return
    for f in REQUIRED:
        if f not in fm or fm[f] in ("", []):
            say("error", rel, f"missing required field '{f}'")
    pt = fm.get("problem_type", "")
    if pt and pt not in BUG + KNOWLEDGE:
        say("error", rel, f"problem_type '{pt}' is not in the schema")
    if fm.get("severity") and fm["severity"] not in SEVERITY:
        say("error", rel, f"severity '{fm['severity']}' must be one of {', '.join(SEVERITY)}")
    if fm.get("date") and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(fm["date"])):
        say("error", rel, "date must be YYYY-MM-DD")
    if pt in BUG:
        sym = fm.get("symptoms")
        if not isinstance(sym, list) or not (1 <= len(sym) <= 5):
            say("error", rel, "bug track needs 1-5 symptoms")
        if not fm.get("root_cause"):
            say("error", rel, "bug track needs root_cause")
        rt = fm.get("resolution_type")
        if not rt:
            say("error", rel, "bug track needs resolution_type")
        elif rt not in RESOLUTION:
            say("error", rel, f"resolution_type '{rt}' is not in the schema")
        sections = BUG_SECTIONS
    else:
        if pt in KNOWLEDGE and not fm.get("applies_when"):
            say("warn", rel, "knowledge track without applies_when is hard to find later")
        sections = KNOW_SECTIONS
    if fm.get("status") == "stale":
        results["stale"] += 1
        for f in ("stale_reason", "stale_date"):
            if not fm.get(f):
                say("error", rel, f"status: stale needs {f}")
    heads = [h.strip() for h in re.findall(r"^#{2,3}\s+(.+)$", body, flags=re.M)]
    missing = [s for s in sections if not any(h.lower().startswith(s.lower()) for h in heads)]
    if pt and missing:
        say("warn", rel, f"missing sections: {', '.join(missing)}")
    folder = os.path.basename(os.path.dirname(path))
    if fm.get("category") and folder != "solutions" and fm["category"] != folder:
        say("warn", rel, f"category '{fm['category']}' does not match folder '{folder}'")
    if re.match(r"^\d{4}-\d{2}-\d{2}", os.path.basename(path)):
        say("warn", rel, "no date in the filename; the date field holds it")
    for pat in LEFTOVERS:
        if re.search(pat, text):
            say("error", rel, f"drafting leftover matches /{pat}/")
    for cited, line in PATH_RE.findall(body):
        full = os.path.join(root, cited)
        if not os.path.exists(full):
            say("error", rel, f"cited path does not exist: {cited}")
        elif line:
            try:
                n = sum(1 for _ in open(full, encoding="utf-8", errors="replace"))
                if int(line) > n:
                    say("error", rel, f"{cited}:{line} is past the end of the file ({n} lines)")
            except OSError:
                pass
    t = str(fm.get("title", "")).strip().lower()
    if t:
        if t in titles:
            say("warn", rel, f"same title as {titles[t]} — consolidate?")
        else:
            titles[t] = rel


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    root = None
    if "--root" in argv:
        i = argv.index("--root")
        root = argv[i + 1]
        args = [a for a in args if a != root]
    summary = "--summary" in argv
    if not args:
        print(__doc__)
        return 2
    root = os.path.abspath(root or find_root(args[0] if os.path.isdir(args[0]) else os.path.dirname(os.path.abspath(args[0]))))
    files = []
    for a in args:
        if os.path.isdir(a):
            for dp, dn, fn in os.walk(a):
                dn[:] = [d for d in dn if not d.startswith(".")]
                files += [os.path.join(dp, f) for f in fn if f.endswith(".md") and f.lower() != "readme.md"]
        elif os.path.isfile(a):
            files.append(a)
    if summary:
        devnull = open(os.devnull, "w")
        real = sys.stdout
        sys.stdout = devnull
    for f in sorted(files):
        check(f, root)
    if summary:
        sys.stdout = real
    print(f"\n{results['files']} learning(s) · {results['error']} error(s) · {results['warn']} warning(s) · {results['stale']} stale")
    return 1 if results["error"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
