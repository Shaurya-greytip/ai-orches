---
name: story
description: Takes any piece of Spring Boot or API work from start to proof - a story, new endpoint, bug, refactor, question about the code, experiment or production problem. Agrees on a one-page contract and every edge case with you, builds it slice by slice with tests, then proves it. Use when you type /story, give a ticket number or a user story, ask for TDD or test-first, ask to add, change, fix, refactor or investigate something in a service, or ask where a story stands and what to do next.
---

# Story: from a request to a proof

Motto: **spec the edge, test the behaviour, let tools guard the shape, run it to prove it.**

**Mode: Agent.** In Ask or Plan mode, say: "Switch to Agent mode (Shift+Tab), then send this again", and stop.

## Start

- **`/story` with nothing after it, "where was I", "what is next":** run `python3 "<this skill>/scripts/slices.py" where <repo>`, show it as printed, and offer to continue. In a repo without stories it prints a welcome: show that, start nothing, and wait for the user's request. A number the user picks counts as saying that line, but never as an approval.
- **`/story <ID>` and its `story.md` exists:** read it, say in one line where it stands, and carry on from `Next`. The file is the memory; a new chat loses nothing.
- **"The requirement changed":** update the story table first, then rules, cases and slices. Show old → new, and ask for approval again.
- **"Test-first: <rule or class>"**, or "with TDD" for one small piece: [recipes/test-first.md](recipes/test-first.md).
- **"Only the cases":** steps 1 and 2 up to the case list and the edge cases, then stop. Nothing is built.
- **Read `### Our way`** in `AGENTS.md`: the team's changes to this flow win over these files, except for the three fixed rules below.
- **Anything else is new work.** First time on this machine → ask about models once ([../_shared/references/agents.md](../_shared/references/agents.md)). No `## DevFlow` section in `AGENTS.md` → find the commands yourself this time and suggest `/setup-repo`.

## The route

| Step | Read | You stop when |
| --- | --- | --- |
| 1 Understand | [steps/1-understand.md](steps/1-understand.md), then the recipe | the story is too big, or only the user can answer |
| 2 Agree | [steps/2-agree.md](steps/2-agree.md) | **always, for a normal story: contract and edge cases** |
| 3 Build | [steps/3-build.md](steps/3-build.md) | **after every slice, with a report** (the pace can be changed), or a decision is needed |
| 4 Prove, 5 Hand over | [steps/4-hand-over.md](steps/4-hand-over.md) | **always: the proof** |

| Kind | Recipe | Different from the full route |
| --- | --- | --- |
| New behaviour | [recipes/new-behaviour.md](recipes/new-behaviour.md) | the full route |
| Bug | [recipes/bug.md](recipes/bug.md) | failing test before anything else; no first stop |
| Refactor | [recipes/refactor.md](recipes/refactor.md) | pin today's behaviour first |
| Question | [recipes/question.md](recipes/question.md) | an answer or an experiment, no build |
| Production problem | [recipes/incident.md](recipes/incident.md) | stop the harm first |

Read a step's file when you reach it, not before. Between the stops, keep going: do not ask for permission to do the next step.

**Pace**, in `story.md`: `slice` (default) · `approvals` (only the two approvals) · `step` (also when the failing tests are written). The user may change it at any time.

## The user steps in

The user may write anything at any moment, in their own words. **A message in the middle of a story is never "just continue".** First read it, and tell which it is: a question, a clarification, a correction, or a new wish. Then [references/stepping-in.md](references/stepping-in.md): it also covers "go back", "I'll do it myself", and being stuck. At the end always say where the work goes on.

## Rules

- **Two files per story**, `story.md` and `proof.md`. (`notes.md` is a message from another chat: deal with it, then delete it.)
- **This chat plans and talks. Subagents do the heavy reading, writing and running** ([../_shared/references/agents.md](../_shared/references/agents.md)).
- **Fixed, nobody can switch these off:** only a clear yes approves, "not run" is never a pass, nothing runs against production.
- **Approve** only what was shown. Never run `story_check.py approve` without it.
- **Never commit, push, open a pull request or post anything** unless the user asks for it.
- **Never weaken a test, a check or a gate** to get to green.
- **Say what is true:** "not run" when it was not run, "I assumed" when you did.
- **Before a helper starts,** say in one line what it does now and roughly what comes back, so nobody wonders what is happening.
- **Plain words.** Short sentences, the result first, no internal step names. The user should know in ten seconds what happened and what you need from them.
