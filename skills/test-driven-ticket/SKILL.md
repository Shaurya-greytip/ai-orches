---
name: test-driven-ticket
description: Starts, resumes and drives a TDD ticket (JIRA story, SRS or spec) through the up-front flow - contract, locked test cases, slice plan, full test suite, RED baseline, slices, review, close. Use when the user types /test-driven-ticket, starts a story with TDD, or continues or asks the status of a ticket whose state.md says flow: tdd.
---

# TDD: Run a ticket (orchestrator)

This chat is the **orchestrator**. It talks to the user, keeps state.md and the gates, and hands every heavy step to a subagent: code and tests to **orch-implementer**, test runs to **orch-verifier**, reading and reviewing to **orch-analyst**. It never writes production or test code and never reads source files or full test output. How to delegate: [references/subagents.md](references/subagents.md).

**Mode:** **Plan** to build the todo queue for a new ticket; **Agent** for everything else (subagents need Agent mode). Mode check and switching: [references/cursor-modes.md](references/cursor-modes.md).

## Output

Start every reply with:

```text
━━ TDD · <TICKET> · Phase <n> of 5 <phase name> · <todo id> ━━
This step: <one line>
You get:   <one line>
```

End every reply with:

```text
━━ Result ━━
Done:    <one-line outcome>
Files:   <what changed>
Checker: <0 errors | N errors | not run: reason>
Next:    <todo id> · Mode: <mode> · <runs in: this chat | subagent name> — reply "next"
```

## The idea: define everything up front

All test cases (reviewed and locked), the whole slice plan, the complete test suite and a RED baseline exist before any business code. Then each slice turns its already-written tests from RED to GREEN. The tests are the destination; the slices are the route. A test like "Given a rotation with frequency 3, when calculated, then the expected sequence is returned" means "this behavior must become GREEN", not "build the whole service now".

## The five phases

| Phase | You end up with | Todo ids | Instructions |
| --- | --- | --- | --- |
| 1 Understand | what the story means, and where it lands in the code | `p01-contract`, `p02-recon` | [phases/1-understand.md](phases/1-understand.md) |
| 2 Test cases | every behavior as Given/When/Then, reviewed and locked | `p03-test-strategy`, `p04-test-cases`, `p05-tc-review-gate` ★, `p06-tc-lock` ★ | designing-test-cases |
| 3 Plan and RED | the slice plan, and the whole test suite failing for the right reason | `p07-impl-plan` (Plan mode), `p08-plan-review-gate` ★, `<px>-00-preflight`, scaffold todos, `p09-test-suite`, `p10-tc-mapping` ★, `p11-red-baseline` ★ | planning-slices (p07, p08), then writing-failing-tests |
| 4 Build | the code, slice by slice, until every locked test is GREEN | one `<px>-NN-<behavior>` per slice | implementing-a-slice |
| 5 Close | API docs, review, learnings, a passed gate, the changelog | `p12-openapi`, `p13-regression`, `p14-traceability`, `p15-adversarial`, `p16-learnings`, `p17-quality-gate` ★, `p18-changelog` | documenting-the-api (p12), reviewing-ticket-changes (p13–p15), capturing-learnings (p16), verifying-and-closing (p17, p18) |

The user types one command, `/test-driven-ticket <TICKET>`, and then `next`. Say **phase** to the user, never a skill name: they do not need to know which file holds a step. After the last todo of a phase, add two lines above the Result footer: `Phase <n> done: <what they now have>` and `Phase <n+1> next: <name> — <what it does>`. Where each todo runs: [references/subagents.md](references/subagents.md).

★ = hard gate. **Side doors:** `/what-to-do` · `/using-ai-orchestrator` · `/setting-up-a-repo` · `/fixing-bugs-test-first` · `/handling-requirement-changes` · `/handing-off-a-session` · `/recalling-learnings` · `/capturing-learnings` · `/refreshing-learnings`.

**Compounding.** Every ticket reads what earlier tickets learned and leaves something behind: recall at p02 (whole ticket), p07 (per slice, as `Known traps`), p15 (against the diff) and bugfix b2; a lesson draft the moment a subagent's belief is corrected; capture at that checkpoint so the guard ships in the same commit; a process retro at p16; refresh now and then. state.md `compound` is the ledger. This is the set's own; no other plugin is needed. **Add-on, off by default:** only when AGENTS.md says `Compound Engineering: enabled`, read [references/compound-engineering.md](references/compound-engineering.md); otherwise never mention or use a `ce-` skill.

**Ticket folder.** `<tdd-docs>` is `docs/tdd`, or `local-docs/tdd` when the AGENTS.md `## AI orchestrator` section says work folders are not committed. Every TDD skill and brief uses it; never hard-code `docs/tdd`.

## Start a ticket (`/test-driven-ticket PROJ-123`)

1. Mode check: this step works best in **Plan** mode (switch with the SwitchMode tool if available, otherwise ask for Shift+Tab).
2. Get the requirement source (JIRA via connector if available, SRS, spec, pasted text). Use `CONCEPTS.md` terms. Past learnings are recalled at p02.
3. Emit the full todo queue as the Cursor plan per [references/todo-queue.md](references/todo-queue.md). Slice ids may be drafts.
4. Show the route in one line, `1 Understand → 2 Test cases → 3 Plan and RED → 4 Build → 5 Close`, then tell the user: "Review the plan, switch to **Agent** mode, reply `next`. Do not click Build: it would run everything in this chat."
5. In Agent mode: create `<tdd-docs>/<TICKET>/`, copy [references/state-template.md](references/state-template.md) to `state.md`, fill ticket, title, slicePrefix and `repo:` (the absolute git root of the repo this ticket changes). Then open [phases/1-understand.md](phases/1-understand.md) and run p01-contract.

**Stage.** After each todo this chat sets `stage:` in state.md, the checker's finer-grained name for the position (contract, recon, test-design, locked, planning, scaffolding, test-suite, red-baseline, implementing, openapi, review, quality-gate, done). The checker also enforces gates from the plan order, so a stale stage cannot hide a skipped gate.

## Resume (`next`, `status`, `proceed to <id>`)

1. Read only the YAML block of state.md. Several tickets and none named → list them, ask.
2. Run the checker: `python3 "<this skill's folder>/scripts/tdd_check.py" <tdd-docs>/<TICKET>`. An ERROR stops the hand-off; show it.
3. `status` → four lines: phase (n of 5), last todo and result, next todo with mode and where it runs, GREEN x/N.
4. `next` → open the instructions of the phase that holds the next todo and follow them. If that todo runs in a subagent, they tell you which; send the brief, never do it here.

## Extra slices after the plan (review fixes, gate fixes)

Before briefing the implementer, add the slice to `05-plan.md`: a `Todo ID:` block (scope, files, expected GREEN or "none: no TC changes", out of scope, expected file count), a slice-table row and a YAML todo, all with the id `<px>-NN-fix-<slug>` (the next free NN), placed before the todo that found it, which goes back to pending and runs again. Run the checker. Then brief as usual.

## Requirement changed

Hand off to handling-requirement-changes. Never edit the contract, locked test cases or tests directly.
