---
name: using-ai-orchestrator
description: Help and orientation for the ai-orchestrator skill set. Says which flow fits your situation (TDD story or bug, refactor, spike, PR review, incident), where your open work stands, and the exact command to type next, without running anything. Use when you type /using-ai-orchestrator, ask which skill or flow to use, what comes next, or why a flow misbehaved.
disable-model-invocation: true
---

# Orchestrator: Help

Orient the user. Work out where they are, recommend the one command that moves them forward, and say why. Change no files and start no flow. You may read files and run read-only git commands.

If the message asks for work rather than advice ("start PROJ-123", or "yes, do it" after a recommendation), invoke the skill that fits and do the work.

## Output

```text
━━ Orchestrator · Help ━━
```

Then, in this order:

1. **Recommendation and why**, in one or two sentences tied to their situation.
2. **One ready-to-type command** in a code block, filled in with their details. If the choice is a preference, one block per option.
3. Only if they asked: the full map ([references/skill-map.md](references/skill-map.md)).

Keep it short. Leave out findings that do not change what they should do.

## Which flow

| Situation | Flow | Command |
| --- | --- | --- |
| New behavior from a story, SRS or spec | TDD story | `/test-driven-ticket PROJ-123` |
| Something works wrong, expected behavior is clear | TDD bug | `/fixing-bugs-test-first BUG-456` |
| Same behavior, better structure | Refactor | `/safe-refactoring <target> <goal>` |
| Not sure it can work, or which option is best | Spike | `/time-boxed-spike <question>` |
| Someone else's PR to review | PR review | `/reviewing-pull-requests <number>` |
| Production is broken or degraded now | Incident | `/incident-response <INC-id> <symptom>` |
| New repo, never used these skills | Setup | `/setting-up-a-repo` |

Borderline cases: behavior **and** structure must change → refactor first as its own ticket, then the story. A bug found during a refactor → note it, finish or pause the refactor, then `/fixing-bugs-test-first`. A production incident's code fix → `/incident-response` hands it to `/fixing-bugs-test-first` itself.

## Route the question

| The question is about | Use |
| --- | --- |
| Which skill does a job, or the difference between two | [references/skill-map.md](references/skill-map.md) |
| Where am I, what next | Read every `docs/*/*/state.md` (and `local-docs/*/*/state.md`): flow, stage, nextTodo, the key count. Several open → one line each, ask which. Then `git status`. |
| First-time setup or install | `/setting-up-a-repo`; the set's `INSTALL.md` for the one-time machine install |
| Something broke or behaved oddly | [references/troubleshooting.md](references/troubleshooting.md) |
| Nothing matches | Ask what they are doing right now: building a story, fixing a bug, restructuring code, exploring a question, reviewing a PR, handling an incident, or handing work over. |

## Continue or hand over

| Situation | Command |
| --- | --- |
| Continue any flow | `next` (or the flow's start command with the same ID in a new chat) |
| Stopping for today, or moving to a fresh chat | `/handing-off-a-session <ID>` |
| What do we already know about X? | `/recalling-learnings <topic>` |
