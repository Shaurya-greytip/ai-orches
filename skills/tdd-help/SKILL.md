---
name: tdd-help
description: Help and orientation for the TDD skill set. Says where your work stands, which tdd skill fits, and the exact command to type next, without running anything. Use when you type /tdd-help, ask which TDD skill to use, what comes next, or why a TDD skill misbehaved.
disable-model-invocation: true
---

# TDD Help

Orient the user. Work out where they are, recommend the one command that moves them forward, and say why. Change no files and start no workflow. You may read files and run read-only git commands.

If the message asks for work rather than advice ("start PROJ-123", or "yes, do it" after a recommendation), invoke the skill that fits and do the work.

## Output

Start with this header, then answer:

```text
━━ TDD · Help ━━
```

Then, in this order:

1. **Recommendation and why**, in one or two sentences tied to their situation.
2. **One ready-to-type command** in a code block, filled in with their details (ticket id, todo id). If the choice is a preference, one block per option.
3. Only if they asked: the full map ([references/skill-map.md](references/skill-map.md)).

Keep it short. Leave out findings that do not change what they should do.

## Route the question

| The question is about | Use |
| --- | --- |
| Which skill does a job, or the difference between two skills | [references/skill-map.md](references/skill-map.md) |
| Where am I, what next | Read every `docs/tdd/*/state.md` (stage, nextTodo, GREEN x/N) and `git status`. If several tickets are open, list them in one line each and ask which. |
| First-time setup, install, Cursor setup | Recommend `/tdd-setup-repo`; point to the set's `INSTALL-CURSOR.md` |
| Something broke or behaved oddly | [references/troubleshooting.md](references/troubleshooting.md) |
| Nothing matches | Ask what they are trying to do right now: start a story, continue one, fix a bug, change a requirement, set up a repo, or hand work to someone else. |

## Where a piece of work enters

| Situation | Start with |
| --- | --- |
| New repo, never used these skills | `/tdd-setup-repo` |
| New JIRA story / SRS / spec | `/tdd-run-ticket PROJ-123` |
| Continue a story | `next` (or `/tdd-run-ticket PROJ-123` in a new chat) |
| A bug, not a story | `/tdd-fix-bug BUG-456` |
| Requirement changed after the lock | `/tdd-handle-change PROJ-123 <what changed>` |
| Stopping for today, or moving to a fresh chat | `/tdd-handoff-session PROJ-123` |
