# Flow engine (refactor, spike, review, incident)

Every flow other than TDD runs on these rules. TDD keeps its own, richer engine in `feature`. A flow skill says only what is specific to it: its todos, its gates, its artifacts and the role instructions its subagents read.

## The main chat is the orchestrator

It talks to the user, keeps `state.md`, runs the checker and the gates, and hands every heavy step to a subagent: code and tests to **orch-implementer**, build and test runs to **orch-verifier**, reading and reviewing to **orch-analyst**, learnings to **orch-curator**. It never writes product or test code, never reads source files or full logs, and never opens the files a subagent changed. How to delegate: [subagents.md](subagents.md).

**Mode: Agent** for every step (subagents only start in Agent mode). If you have no edit or Task tool, say `This step needs Agent mode. Press Shift+Tab, then reply "next".` and stop. A flow may offer **Debug** mode for one step; it says so.

## Work folder

`docs/<flow>/<ID>/` (or `local-docs/<flow>/<ID>/` when AGENTS.md says the artifacts stay local), with `state.md` copied from [state-template.md](state-template.md), the flow's numbered artifacts, `lessons/` for lesson drafts, and `handoff-*.md` files. `<ID>` is the ticket, PR number, incident id, or a short slug the user agrees to.

## The queue

state.md holds the queue as a table, one row per todo, in order. It is the only queue: no Cursor plan is needed, so never offer **Build**.

| Status | Means |
| --- | --- |
| `pending` | not started |
| `blocked` | waiting for the user or something outside the flow |
| `done` | finished; for a ★ gate it means "written, waiting for approval": `nextTodo` stays on the gate |
| `approved <date>` | a ★ gate the user explicitly approved |
| `skipped: <reason>` | the user agreed to skip it |

**One todo per turn.** Run the todo in `nextTodo`, update state.md, then stop and wait (the one exception: an incident at SEV1/SEV2 runs triage and evidence back to back). `next` runs the next one; `proceed to <id>` runs that one if every todo before it is finished; `status` gives four lines (stage, last todo and result, next todo and where it runs, the flow's key count). `run <id> to <id>` grants a batch of non-gate todos: see subagents.md.

**★ Gates** stop for an explicit "approved" (or "yes, approved"). Anything else ("looks good", "go ahead", "ok next", a question) is not approval: answer it and ask again. A gate whose artifact changed after approval goes back to `done` and needs approving again. The checker fails if any later todo is finished while a gate before it is not approved.

**Stage.** After each todo, this chat sets `stage:` to the stage the flow skill lists for the next todo (the checker warns when they disagree).

**`next` in a fresh chat.** A bare `next` carries no flow. Read `flow:` from the open state.md (several open → ask which) and load that flow's skill; never assume TDD.

Variable todos (refactor steps, spike experiments, extra fix steps) have ids `<prefix>-NN-<slug>` and are added at the gate that plans them, or where a flow skill says so (refactor r90 findings and r99 drop-pins, incident revert prep), and nowhere else.

## Every reply

Start with:

```text
━━ <Flow> · <ID> · <stage> · <todo id> ━━
This step: <one line>
You get:   <one line>
```

End with:

```text
━━ Result ━━
Done:    <one-line outcome>
Files:   <what changed>
Checker: <0 errors | N errors | not run: reason>
Next:    <todo id> · runs in: <this chat | subagent name> — reply "next"<, or "approved" at a ★ gate>
```

## Resume (`next`, `status`, new chat)

1. Read only the YAML block and the Queue table of state.md. Several open items and none named → list them in one line each and ask.
2. Run the checker: `python3 "<skillsDir>/_shared/scripts/orch_check.py" <workDir>`. An ERROR stops the hand-off; show it.
3. Load the flow's skill and run `nextTodo` as it says.

`<skillsDir>` is the folder that holds this `_shared` folder (`~/.cursor/skills/ai-orchestrator`, or the `skills/` folder of the installed plugin).

## Compounding (all flows)

- **Recall** before the work: orch-curator `mode: recall` with the flow's `work:` description; findings go into the flow's recon or context artifact and their paths into `compound.recalled`.
- **Lesson drafts** the moment a belief is corrected, written by the subagent that saw it (or by this chat for a read-only subagent's `lesson:` line).
- **Capture** per AGENTS.md `Learning capture:` at the checkpoint, before the commit, and a sweep in the flow's learnings todo: `/capture-lesson`.
- **Proof:** the close todo reports `compound` (recalled · applied · lessons · captured).

## Commits

Only when the user says `commit`. Feature branch first if on the default branch. Stage exactly the files in the RESULT `files:` line, never `git add -A`. Message in the AGENTS.md format with the RESULT block as the body. Record the hash in `commits`. Each flow adds its own limits: a refactor commits every step (so a step can be undone alone); a spike commits only on `spike/<ID>` with `git -C <worktree>`; a review never commits.

## Diffs for reviews

A review of your own change (refactor r90, TDD p15) reads `git diff <base>` (base to the working tree, so uncommitted steps count) plus `git status --porcelain` for untracked files, never only `<base>...HEAD`. A review of someone else's PR reads the PR worktree with `git diff <base>...HEAD`.

## Handoff

When the chat grows long, or before stopping mid-flow: `/pause-safely <ID>`.
