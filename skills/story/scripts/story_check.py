#!/usr/bin/env python3
"""Check story.md: nothing from the story lost, no empty edge-case box, no approval that no longer fits.

  story_check.py check <story folder> [--for agree|build|prove|done]   default: the stage its status names
  story_check.py approve <story folder> contract|proof                 only after the user approved it in chat
  story_check.py status <repo>                                         every story and what it waits for

An approval stores a fingerprint of what was approved. Change the rules, contract, edge cases or cases
afterwards and the check fails until the user approves again. Exit 1 when something is missing.
"""
import argparse
import glob
import hashlib
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared", "scripts"))
from devflow_common import Story, ids, read, sections  # noqa: E402

STAGES = ["understand", "agree", "build", "prove", "done"]
KINDS = ["new behaviour", "bug", "refactor", "question", "incident"]
# First words of the 13 rows in references/edge-cases-api.md
GRID = ["Input", "Limits", "Not found", "Duplicate", "Access", "Wrong state", "Two at once", "Lists", "Dates",
        "Money", "Other service", "Events", "Old data"]
APPROVED = ["rules", "contract", "edge cases", "cases"]
VAGUE = re.compile(r"^\W*(n/?a|not applicable|none|-|–|\?|tbd|todo)?\W*$", re.I)


def fingerprint(s, what):
    text = "\n".join(s.sec.get(k, "") for k in APPROVED) if what == "contract" else re.sub(r"(?m)^- Approved:.*$", "", s.proof)
    return hashlib.sha256(re.sub(r"\s+", " ", text).strip().encode()).hexdigest()[:8]


def approval(s, what):
    """'no', 'yes', 'changed' or 'not needed'"""
    v = s.meta.get(f"{what} approved", "")
    if v.startswith("not needed"):
        return "not needed"
    m = re.match(r"yes\b.*#([0-9a-f]{8})", v)
    return "no" if not m else "yes" if m.group(1) == fingerprint(s, what) else "changed"


def check(s, stage):
    bad = []
    say = bad.append
    kind, size = s.meta.get("kind", "").lower(), s.meta.get("size", "").lower()
    if kind not in KINDS:
        say(f"Kind must be one of: {', '.join(KINDS)}")
    if s.meta.get("status", "").lower() not in STAGES:
        say(f"Status must be one of: {', '.join(STAGES)}")
    if re.search(r"<[A-Za-z][^>\n]*…?>|<TODO", re.sub(r"`[^`]*`|<!--.*?-->", "", s.text, flags=re.S)):
        say("a <placeholder> from the template is still there")
    if kind == "question" or stage == "understand":
        return bad
    n = STAGES.index(stage)
    rules, cases, qs = {r[0]: r for r in s.rules}, {c[0]: c for c in s.cases}, {q[0]: q for q in s.questions}
    for name, rows, k in (("Story", s.sentences, "S"), ("Rules", s.rules, "R"), ("Cases", s.cases, "C")):
        got = [r[0] for r in rows]
        if not rows:
            say(f"the {name} table is empty")
        for g in sorted({g for g in got if got.count(g) > 1 or not re.fullmatch(k + r"\d+", g)}):
            say(f"{name}: '{g}' is repeated or not a number like {k}1")
    # story -> rules
    for r in s.sentences:
        to = ids("R", r[2]) + ids("Q", r[2])
        if not to and not re.match(r"(?i)not testable\W+\w.{4,}", r[2]):
            say(f"{r[0]} becomes nothing: give it a rule, a question, or 'not testable: reason'")
        for x in to:
            if x not in rules and x not in qs:
                say(f"{r[0]} points to {x}, which does not exist")
    linked = {x for r in s.sentences for x in ids("R", r[2])}
    for r in s.rules:
        assumed = re.match(r"(?i)assumed", r[2])
        for x in ids("S", r[2]):
            if x not in {y[0] for y in s.sentences}:
                say(f"{r[0]} comes from {x}, which does not exist")
        if not ids("S", r[2]) and not assumed:
            say(f"{r[0]} has no sentence behind it: mark it 'assumed: why'")
        elif ids("S", r[2]) and r[0] not in linked:
            say(f"{r[0]} says it comes from {', '.join(ids('S', r[2]))}, but that sentence does not point back to it")
        if assumed and n >= 2 and not re.search(r"(?i)confirmed", r[2]):
            say(f"{r[0]} is assumed and nobody confirmed it")
        if not any(r[0] in ids("R", c[1]) for c in s.cases):
            say(f"{r[0]} has no case")
    # rules -> cases
    for c in s.cases:
        if not ids("R", c[1]) or any(x not in rules for x in ids("R", c[1])):
            say(f"{c[0]} belongs to no existing rule")
        if len(c) < 4 or not c[2] or not c[3]:
            say(f"{c[0]} needs both a 'When' and an exact 'Then'")
    head, grid = s.grid
    if kind == "new behaviour" or grid:
        names = {re.sub(r"[*`]", "", g[0]).lower(): g for g in grid}
        for want in GRID:
            row = next((g for k, g in names.items() if k.startswith(want.lower())), None)
            if row is None:
                say(f"edge cases: the row '{want}' is missing")
                continue
            for col, cell in list(zip(head, row))[1:]:
                refs = ids("C", cell) + ids("Q", cell)
                if refs:
                    for x in refs:
                        if x not in cases and x not in qs:
                            say(f"edge cases: {want} / {col} points to {x}, which does not exist")
                elif VAGUE.match(cell) or not re.match(r"(?i)n/a\W+\w.{4,}", cell):
                    say(f"edge cases: {want} / {col} needs a case, a question, or 'n/a: reason'")
        if len(head) < 2:
            say("edge cases: no column for an endpoint, listener or job")
    if kind == "new behaviour" and size != "small" and not s.sec.get("second list"):
        say("the second list is empty: another agent has not listed cases on its own")
    if not s.sec.get("impact"):
        say("impact is empty: run /impact, or say why this cannot touch another service")
    if n >= 2:
        for q in s.questions:
            if VAGUE.match(q[2]) and not re.match(r"(?i)not blocking", q[3] if len(q) > 3 else ""):
                say(f"{q[0]} is not answered. Ask it, or mark it 'not blocking: why'")
        got = approval(s, "contract")
        if got == "not needed" and size != "small" and kind == "new behaviour":
            say("the contract needs approval: only a small change may skip it")
        elif got in ("no", "changed"):
            say("the contract is not approved" if got == "no" else "the rules, contract, edge cases or cases changed after the approval: show the user what changed and ask again")
        planned = [x for sl in s.slices for x in ids("C", sl[2])]
        for c in cases:
            if planned.count(c) != 1:
                say(f"{c} is in {planned.count(c)} slices, it must be in exactly one")
        for x in dict.fromkeys(planned):
            if x not in cases:
                say(f"a slice names {x}, which does not exist")
    if n >= 3:
        for sl in s.slices:
            if sl[3].lower() != "done":
                say(f"slice {sl[0]} is not done")
        if os.path.exists(os.path.join(s.folder, "notes.md")):
            say("notes.md holds notes from another chat: deal with each one, then delete the file")
    if n >= 4:
        if not s.proof:
            say("there is no proof.md")
        for r in rules:
            b = [x for x in s.breaks if r in ids("R", x[0])]
            if not b:
                say(f"{r}: no deliberate break was tried")
            for x in b:
                if not re.match(r"(?i)yes\b|(not possible|skipped)\W+\w.{4,}", x[2]):
                    say(f"{r}: the break '{x[1]}' was not caught")
        if approval(s, "proof") != "yes":
            say("the proof is not approved" if approval(s, "proof") == "no" else "proof.md changed after the approval")
    return bad


def approve(s, what):
    line = f"- {what.capitalize()} approved: yes {date.today().isoformat()} #{fingerprint(s, what)}"
    t, k = re.subn(rf"(?mi)^- {what} approved:.*$", line, s.text, count=1)
    if not k:
        sys.exit(f"story.md has no '- {what.capitalize()} approved:' line")
    with open(s.path, "w", encoding="utf-8") as f:
        f.write(t)
    print(line[2:])


def status(repo):
    found = sorted(p for d in ("docs", "local-docs") for p in glob.glob(os.path.join(repo, d, "stories", "*", "story.md")))
    if not found:
        print("No stories here yet. Start one: /story <what you want>")
        return
    print("| Story | Kind | Stage | Slices done | Waits for |\n| --- | --- | --- | --- | --- |")
    for p in found:
        s = Story(os.path.dirname(p))
        open_q = [q[0] for q in s.questions if VAGUE.match(q[2])]
        st = s.meta.get("status", "?").lower()
        wait = "-" if st == "done" else f"your answer: {', '.join(open_q)}" if open_q and st in ("understand", "agree") else \
            "your approval of the contract" if st == "agree" else \
            "your approval again: it changed" if approval(s, "contract") == "changed" else \
            "your approval of the proof" if st == "prove" and s.proof else s.meta.get("next", "") or "say next"
        done = sum(x[3].lower() == "done" for x in s.slices)
        print(f"| {s.id} | {s.meta.get('kind', '?')} | {st} | {done} of {len(s.slices)} | {wait} |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("check", "approve", "status"))
    ap.add_argument("path")
    ap.add_argument("what", nargs="?", choices=("contract", "proof"))
    ap.add_argument("--for", dest="stage", choices=STAGES)
    a = ap.parse_args()
    if a.command == "status":
        return status(a.path)
    s = Story(a.path)
    if a.command == "approve":
        if not a.what:
            sys.exit("approve what? contract or proof")
        bad = check(s, "agree") if a.what == "contract" else []
        if bad:
            sys.exit("Fix these first:\n- " + "\n- ".join(bad))
        return approve(s, a.what)
    stage = a.stage or s.meta.get("status", "understand").lower()
    bad = check(s, stage if stage in STAGES else "understand")
    if bad:
        print(f"{s.id}: {len(bad)} thing(s) missing for '{stage}'\n- " + "\n- ".join(bad))
        sys.exit(1)
    print(f"{s.id}: complete for '{stage}'")


if __name__ == "__main__":
    main()
