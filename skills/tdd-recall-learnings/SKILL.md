---
name: tdd-recall-learnings
description: Finds what this repository already learned that applies to a piece of work - past defects, rejected approaches, conventions - by having the tdd-curator subagent search docs/solutions, CONCEPTS.md and CODING_STANDARDS.md and return at most 5 distilled findings. Use when you type /tdd-recall-learnings, or when a TDD stage (recon, plan, review, bug root cause) needs prior lessons.
---

# TDD: Recall what we already learned

**Mode: Agent** (the search runs in **tdd-curator**, read-only in this mode). Can run **in parallel** with tdd-analyst, because neither writes.

Start every reply with `━━ TDD · <TICKET or Recall> · Recall · <stage or "ad hoc"> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the findings (or "nothing relevant") are posted and recorded where the stage needs them.

## Brief

```text
mode: recall
skillsDir: <absolute path of the folder holding the tdd-* skills>
work: <what is being done, in 3–5 lines: activity, modules/classes, concepts, symptoms if a bug>
```

## Where the stages use it

| Stage | `work` describes | Findings go to |
| --- | --- | --- |
| p02 recon | the contract's goal, rules and modules | `02-recon.md` "Relevant learnings" |
| p07 plan | each slice's modules (only if p02 found nothing for them) | the slice's `Known traps:` field in 05-plan.md |
| p15 review | the diff summary: files and modules changed | the review's "Known patterns" |
| bugfix b2 | the symptoms and the module | bug.md "Root cause" context |
| ad hoc | whatever the user asks | the chat |

Record every learning path the curator returned in state.md `compound.recalled`. When a later RESULT says a learning was applied, add it to `compound.applied`. Learnings recalled but never applied over many tickets are refresh candidates.

Empty store or no hits is a real answer: say "nothing recorded yet for this area; worth capturing if something surprises us".
