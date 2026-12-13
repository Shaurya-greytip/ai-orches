# Running todos in subagents (refactor, spike, review, incident)

TDD has its own version of this file in `test-driven-ticket/references/subagents.md`; the protocol is the same.

The main chat never writes product or test code, never reads source files and never reads full build or test output. That happens in a subagent with its own context window, and only a short RESULT block (about 15 lines) comes back.

## The four subagents

| Subagent | Does | Edits? |
| --- | --- | --- |
| **orch-implementer** | writes code and tests inside one todo's scope | yes, inside the scope |
| **orch-verifier** | runs builds, tests, gates, benchmarks; reports counts | no source edits |
| **orch-analyst** | reads code, diffs, logs; maps, reviews, traces causes | no, read-only |
| **orch-curator** | recalls, captures and refreshes learnings | learnings, standards, concepts, checks; never product code |

What each one does in a given todo is written in the flow's `references/roles.md`, one section per todo. The subagent reads only its section.

## The brief (the whole prompt you send)

```text
Run <flow> todo <todo id> for <ID>.
flow: <refactor | spike | review | incident>
repo: <absolute repo root, from state.md>
workDir: <absolute path of the work folder>
skillsDir: <absolute path of the ai-orchestrator skills folder>
roles: <skillsDir>/<flow skill>/references/roles.md
<only if needed: base: <sha> | scope: <paths or tests> | worktree: <path> | known: <learning paths> | previous: <earlier round's file> | answer: <the user's reply>>
Follow your instructions and return only the RESULT block.
```

**Curator briefs** use the curator's own fields, and always carry `repo:`:

```text
mode: recall | capture | refresh
engine: ce | own
repo: <absolute repo root>
workDir: <absolute path of the work folder>
skillsDir: <absolute path of the ai-orchestrator skills folder>
work: <recall: what is being done, modules, concepts, symptoms> | lesson: <capture: lesson draft path> | scope: <refresh>
write: normal | report-only      (report-only: return the proposal, write nothing; used by reviews)
```

Do not paste artifacts, code, diffs, logs or earlier results into the brief; the subagent reads the files itself. Exception: evidence the user pasted into the chat (a stack trace, a log excerpt) is saved to `<workDir>/evidence/` first, then named in `scope:`.

## How to call

Use the Task tool with `subagent_type` = `orch-implementer`, `orch-verifier`, `orch-analyst` or `orch-curator`.

**Type not available** (a known Cursor issue, or not installed): use the `generalPurpose` subagent and start the brief with `First read <agent file> and follow it exactly.`, giving the resolved path (`$CURSOR_HOME/agents/<name>.md`, normally `~/.cursor/agents/<name>.md`). That subagent has write tools, so for orch-analyst add `You must not create, edit or delete any file.` and run such calls one at a time, never in parallel. Tell the user once that `/setting-up-a-repo` checks the install.

**No Task tool at all** (Ask or Plan mode): do not do the work here. Say `This step runs in a subagent and needs Agent mode. Press Shift+Tab to switch to Agent, then reply "next".` and stop.

Writing subagents (orch-implementer, orch-verifier) run **one at a time, in the foreground**: they share the checkout. Read-only calls (orch-analyst, orch-curator recall) may run in parallel in one message.

## Handling the RESULT

| status | Do |
| --- | --- |
| DONE | Post the RESULT block between the header and the footer. Write what the flow skill says into the artifact. Run the checker. Record `applied:` paths in `compound.applied`. A `lesson:` → capture per AGENTS.md `Learning capture:` **before** asking "Commit this?". Stop. |
| NEEDS_DECISION | Show the question. Save the agent id in state.md `lastRun`. When the user answers, **resume that subagent** with `answer: <reply>` so it keeps its context. |
| BLOCKED or FAILED | Show it, suggest the next move, set the todo to `blocked`. Stop. |

Never open the files a subagent changed to double-check them here. The user reviews the diff in Source Control. If something looks wrong, delegate a check to orch-analyst.

**Read-only subagents cannot write.** When orch-analyst returns a `lesson:` or findings, this chat writes them: the lesson draft to `<workDir>/lessons/<NN-slug>.md` (template: `<skillsDir>/capturing-learnings/references/lesson-draft-template.md`), findings into the flow's artifact.

## Batches

`run <id> to <id>`: allowed only over non-gate todos. Record it in state.md `batch`, call the subagent for each todo in order, post each RESULT. Stop at the first status other than DONE, any `unexpected:` file, risk above LOW, or a ★ gate. Clear `batch` when it ends.
