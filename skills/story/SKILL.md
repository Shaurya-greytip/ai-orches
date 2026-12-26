---
name: story
description: Takes any piece of Spring Boot or API work from start to proof - a story, new endpoint, bug, refactor, question about the code, experiment or production problem. Agrees on a one-page contract and every edge case with you, builds it slice by slice with tests, then proves it. Use when you type /story, give a ticket number or a user story, ask to add, change, fix, refactor or investigate something in a service, or ask where a story stands and what to do next.
---

# Story: from a request to a proof

Motto: **spec the edge, test the behaviour, let tools guard the shape, run it to prove it.**

**Mode: Agent.** In Ask or Plan mode, say: "Switch to Agent mode (Shift+Tab), then send this again", and stop.

## Start

- **`/story` with nothing after it, "where was I", "what is next":** run `python3 "<this skill>/scripts/story_check.py" status <repo>`, show the table, and offer to continue the unfinished one.
- **`/story <ID>` and its `story.md` exists:** read it, say in one line where it stands, and carry on from `Next`. The file is the memory; a new chat loses nothing.
- **"The requirement changed":** update the story table first, then rules, cases and slices. Show old → new, and ask for approval again.
- **Anything else is new work.** First time on this machine → ask about models once ([../_shared/references/agents.md](../_shared/references/agents.md)). No `## DevFlow` section in `AGENTS.md` → find the commands yourself this time and suggest `/setup-repo`.

## The route

| Step | Read | You stop when |
| --- | --- | --- |
| 1 Understand | [steps/1-understand.md](steps/1-understand.md), then the recipe | the story is too big, or only the user can answer |
| 2 Agree | [steps/2-agree.md](steps/2-agree.md) | **always, for a normal story: contract and edge cases** |
| 3 Build | [steps/3-build.md](steps/3-build.md) | a decision is needed that was not agreed |
| 4 Prove, 5 Hand over | [steps/4-hand-over.md](steps/4-hand-over.md) | **always: the proof** |

| Kind | Recipe | Different from the full route |
| --- | --- | --- |
| New behaviour | [recipes/new-behaviour.md](recipes/new-behaviour.md) | the full route |
| Bug | [recipes/bug.md](recipes/bug.md) | failing test before anything else; no first stop |
| Refactor | [recipes/refactor.md](recipes/refactor.md) | pin today's behaviour first |
| Question | [recipes/question.md](recipes/question.md) | an answer or an experiment, no build |
| Production problem | [recipes/incident.md](recipes/incident.md) | stop the harm first |

Read a step's file when you reach it, not before. Between the stops, keep going: do not ask for permission to do the next step.

## Rules

- **Two files per story**, `story.md` and `proof.md`. No others.
- **This chat plans and talks. Subagents do the heavy reading, writing and running** ([../_shared/references/agents.md](../_shared/references/agents.md)).
- **Only a clear yes approves**, and only what was shown. Never run `story_check.py approve` without it.
- **Never commit, push, open a pull request or post anything** unless the user asks for it.
- **Never weaken a test, a check or a gate** to get to green.
- **Say what is true:** "not run" when it was not run, "I assumed" when you did.
- **Plain words.** Short sentences, the result first, no internal step names. The user should know in ten seconds what happened and what you need from them.
