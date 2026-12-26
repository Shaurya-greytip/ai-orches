# Running todos in subagents

The main chat is the **orchestrator**. It holds state.md, the gates and the conversation with the user. It never writes production or test code, never reads source files, and never reads full test output. All of that happens in a subagent with its own context window, and only a short RESULT block (about 15 lines) comes back. This keeps the main chat small however big the plan gets.

## Who runs what

| Todo | Runs in | Why |
| --- | --- | --- |
| p01 contract, p03 strategy, p06 lock, p07–p08 plan, p16 sweep and retro, p18 changelog | main chat | need dialogue and approvals; small files |
| p04 test-case draft | **orch-implementer** | writes 03-test-cases.md |
| p05 test-case review | **orch-analyst** (read-only) | four lenses, fresh context |
| p02 recon | **orch-analyst** (read-only) + **orch-curator** recall, in parallel | reads lots of code and past learnings; main writes 02-recon.md from both RESULTs |
| `<px>-00-preflight` | **orch-verifier** | runs the suite |
| scaffold todos, p09 test suite (or per-entity suite todos), p10 TC mapping | **orch-implementer** | writes code and tests |
| p11 RED baseline | **orch-verifier** | runs and classifies; structural fixes only |
| every behavior slice | **orch-implementer** | writes code, runs scoped tests |
| p12 OpenAPI (after the user said yes) | **orch-implementer** | writes annotations |
| p13 regression | **orch-verifier** | big test output |
| p14 traceability | **orch-analyst** (read-only) | |
| p15 hostile review | **orch-curator** recall first, then **orch-analyst** with `known:` the recalled paths | fresh context, cannot "quietly fix"; checks the diff against recorded mistakes and written rules |
| every lesson checkpoint, p16 | **orch-curator** capture, one lesson per call | turns a corrected belief into a check, standard, concept or learning |
| `/refresh-lessons` | **orch-curator** refresh | keeps the store accurate and worth reading |
| p17 quality gate | **orch-verifier** | big output |
| bugfix b1 repro, b3 fix | **orch-implementer** | |
| bugfix b2 root cause | **orch-curator** recall (symptoms), then **orch-analyst** (or the main chat in Debug mode for hard, intermittent bugs) | |
| bugfix b4 close | **orch-verifier** | |

Run writing subagents **one at a time, in the foreground**: they share the checkout, and two at once can overwrite each other's edits. Read-only calls (orch-analyst, orch-curator recall) may run in parallel in one message.

## The brief (the whole prompt you send)

Subagents start with no chat history, so the brief names everything, and nothing more:

```text
Run TDD todo <todo id> for ticket <TICKET>.
flow: tdd
repo: <absolute repo root, from state.md>
ticketDir: <absolute path of tdd-docs>/<TICKET>
skillsDir: <absolute path of the ai-orchestrator skills folder>
<only if needed: base: <sha> | scope: <tests> | known: <learning paths> | answer: <the user's reply to your question>>
Follow your instructions and return only the RESULT block.
```

Do not paste plan text, test cases, code or earlier results into the brief; the subagent reads the files itself.

## How to call

Use the Task tool with `subagent_type` = `orch-implementer`, `orch-verifier`, `orch-analyst` or `orch-curator` (curator briefs: `recall-lessons`, `capture-lesson`, `refresh-lessons`).

**If that type is not available** (a known Cursor issue, or the agents were not installed): use the `generalPurpose` subagent and start the brief with `First read <agent file> and follow it exactly.`, giving the resolved path (`~/.cursor/agents/<name>.md`; installed as a plugin: `<skillsDir>/../agents/<name>.md`). Keep the `flow: tdd` line. For orch-analyst add `You must not create, edit or delete any file.` and never run it in parallel with another call. Tell the user once that `/setup-repo` can fix the install.

**If the Task tool is not available at all** (Ask or Plan mode): do not do the work here. Say `This step runs in a subagent and needs Agent mode. Press Shift+Tab to switch to Agent, then reply "next".` and stop.

## Handling the RESULT

| status | Do |
| --- | --- |
| DONE | Post the RESULT block between the header and the footer (p02: post what the phase file lists instead). Run the checker. Record `applied:` paths in state.md `compound.applied`. If there is a `lesson:`, capture it per AGENTS.md `Learning capture:` (`capture-lesson`) **before** asking "Commit this?", so the guard ships with the change. Stop. |
| NEEDS_DECISION | Show the question to the user. Save the subagent's agent id in state.md `lastRun`. When the user answers, **resume that subagent** with the id and `answer: <reply>` so it keeps its context. |
| BLOCKED or FAILED | Show it. Suggest the next move (fix slice, `requirement-changed`, environment fix). Stop. |

Do not open the files the subagent changed to "double-check" them in the main chat; that defeats the point. The user reviews the diff in Cursor's Source Control or Review panel. If something looks wrong, delegate a check to orch-analyst.

## Lessons from read-only subagents

orch-analyst cannot write files. When its RESULT has a `lesson:`, write that compact draft to `<ticketDir>/lessons/<NN-slug>.md` (template: `capture-lesson` `references/lesson-draft-template.md`), add it to `compound.lessons`, then capture it like any other.

## Commits (main chat, only when the user says commit)

Feature branch first if on the default branch. Stage exactly the files in the RESULT `files:` line (and state.md if `<tdd-docs>` is committed). Never `git add -A`. Message in the AGENTS.md format with the RESULT block as the body. Add the hash to state.md `commits`.

## Batches

When the user says `run <id> to <id>` (optionally "commit each"), record it in state.md `batch`, then call the subagent for each todo in order, posting each RESULT. Stop the batch at the first status other than DONE, any `unexpected:` file, or risk above LOW. Clear `batch` when it ends.

## When the main chat grows long anyway

After about 10 slices, or when replies slow down, run `/pause-safely <TICKET>` and continue in a new chat with the resume command.
