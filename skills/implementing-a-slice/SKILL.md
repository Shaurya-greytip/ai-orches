---
name: implementing-a-slice
description: TDD stage 6. Has the orch-implementer subagent turn one slice's already-written tests from RED to GREEN in its own context, then shows the short RESULT and asks about the commit. Use when the RED baseline is confirmed and the user says next, proceed to a slice id, or run a range of slices.
---

# TDD Stage 6: Implement a slice

**Mode: Agent.** The slice is implemented in **orch-implementer**, never in this chat, however small it looks. This chat sends the brief, shows the RESULT, asks about the commit, and stops. Brief, fallback, resume and commits: test-driven-ticket `references/subagents.md`.

Start every reply with `━━ TDD · <TICKET> · Stage 6/10 Slices · <slice id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the slice's expected TCs are GREEN, no unexplained files changed, and the user was asked about the commit.

## One slice

1. state.md must show the RED baseline confirmed and `nextTodo` = this slice. If not, say what is missing and stop.
2. Send the brief to **orch-implementer** (`todo: <slice id>`). It reads only this slice's block, implements it, runs the scoped tests, classifies failures with [references/failure-analysis.md](references/failure-analysis.md), updates state.md and returns the RESULT.
3. Act on the status:
   - **DONE:** post the RESULT, run the checker, record `applied:` in state.md `compound.applied`. If it has a `lesson:`, capture it now per AGENTS.md `Learning capture:` (capturing-learnings) so the guard ships in this commit; then ask "Commit this slice?".
   - **More GREEN than expected** (`expected +E, got +Y`, Y > E): name the extra TCs. If they belong to a later slice, note it in that slice's block (its expected count shrinks) and go on. A TC no slice should have touched yet → orch-analyst checks it passes for the right reason before the commit.
   - **NEEDS_DECISION:** ask the user its question. Requirement doubts go to handling-requirement-changes; otherwise resume the same subagent with `answer: <reply>`.
   - **BLOCKED:** show it, suggest the next move, stop.
4. STOP. Wait for `commit`, `next` or `proceed to <id>`.

## Batches

`run <id> to <id>` → one orch-implementer call per slice, in order, one at a time, posting each RESULT. Stop at the first status other than DONE, any unexpected file, or risk above LOW.

## When all locked TCs are GREEN

Say so and set `nextTodo: p12-openapi`. STOP.

With Compound Engineering enabled, an unclear failure can go to `/ce-debug` (Diagnosis only); the fix still happens in a orch-implementer slice. Never `ce-work`.
