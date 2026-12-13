---
name: fixing-bugs-test-first
description: Fixes a bug test-first on a lighter path than a story - a failing regression test reproduces it, the root cause is proven with file:line evidence, a minimal fix turns it GREEN, then regression and the gate run. Use when the user types /fixing-bugs-test-first, asks to fix a bug test-first, or asks to fix a reported bug or bug ticket (like BUG-123) where the code gives a wrong result and the expected result is known. Not for typos, small edits or production outages.
---

# TDD: Fix a bug

**Mode: Agent** (Debug for a hard root cause). Code and test runs happen in subagents, never in this chat: b1 and b3 in **orch-implementer**, b2 in **orch-analyst**, b4 in **orch-verifier**. Four steps, four turns. Briefs: test-driven-ticket `references/subagents.md`.

Start every reply with `━━ TDD · <BUG-ID> · Bugfix <n>/4 · <b1-repro | b2-root-cause | b3-fix | b4-close> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the regression test is GREEN, the full suite and gate pass, and the user approved the commit (or chose diagnosis only).

**Escalate** when the fix needs unspecified new behavior, a locked contract must change (handling-requirement-changes), or the cause is a wrong design or requirement (`/test-driven-ticket` as a story).

## Start

Create `<tdd-docs>/<BUG-ID>/state.md` from the test-driven-ticket template with `type: bugfix`, `repo:` the absolute git root, `stage: bug-repro`, `nextTodo: b1-repro`, and `bug.md` with sections Report, Reproduction, Root cause, Fix, Regression. Fill Report: expected vs actual, trigger, issue link. Started from `/incident-response`: link the incident folder in Report, copy its root cause into bug.md so b2 starts from that evidence, and branch `fix/<BUG-ID>` from the base the incident chose (the deployed commit for a hotfix, or the default branch). Check `docs/solutions/` for a matching note.

## b1-repro (orch-implementer)

Brief `todo: b1-repro`. It adds a regression test, named with the bug id, where existing tests own that behavior, and runs it. It must fail **for the reported reason**; passing means not reproduced. Write the RESULT into bug.md "Reproduction". STOP.

## b2-root-cause (orch-analyst, or Debug mode)

First a orch-curator recall with `work:` the symptoms and module (a recorded lesson may already explain it). Then brief `todo: b2-root-cause`. It returns the causal chain trigger → symptom with file:line per step, the minimal fix, other affected places, and why tests missed it. For an intermittent or environment bug, offer Cursor's **Debug** mode in this chat instead (remove any temporary logging before b3). Write it into bug.md "Root cause" and ask: **fix now** · **diagnosis only** · **escalate**. With Compound Engineering enabled, `/ce-debug` (Diagnosis only) is an alternative.

## b3-fix (orch-implementer)

Brief `todo: b3-fix`, `answer:` the agreed fix and scope. It makes the smallest change, runs the regression and related tests, and returns the RESULT. Write bug.md "Fix". If the RESULT has a `lesson:`, capture it now so the guard ships with the fix. Ask "Commit this fix?".

## b4-close (orch-verifier)

Brief `todo: b4-close`: full suite and quality gate. Write bug.md "Regression", set `stage: done`. Started from an incident: in the incident's state.md set i06 to `done`, `flowData.bugTicket` to this folder, `nextTodo: i07-postmortem`, `stage: postmortem`, and add a History line; then run orch_check on it. Capture every draft in `compound.lessons` (capturing-learnings); a bug is almost always a corrected belief. Ask "Commit and close?". A PR only on request.
