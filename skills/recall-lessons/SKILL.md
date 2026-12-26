---
name: recall-lessons
description: Finds what this repository already learned that applies to a piece of work - past defects, rejected approaches, conventions - by having the orch-curator subagent search docs/solutions, CONCEPTS.md and CODING_STANDARDS.md and return at most 5 distilled findings. Use when you type /recall-lessons, or when any flow (TDD, refactor, spike, PR review, incident) needs prior lessons before its recon, plan, review or root cause.
---

# Orchestrator: Recall what we already learned

**Mode: Agent** (the search runs in **orch-curator**, read-only in this mode). Can run **in parallel** with orch-analyst, because neither writes.

Called by a flow step: keep that step's header and footer. On its own, start every reply with `━━ <Flow or Recall> · <ID or "ad hoc"> · Recall · <todo id or "ad hoc"> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the findings (or "nothing relevant") are posted and recorded where the stage needs them.

## Brief

```text
mode: recall
repo: <absolute repo root>
skillsDir: <absolute path of the ai-orchestrator skills folder>
work: <what is being done, in 3–5 lines: activity, modules/classes, concepts, symptoms if a bug>
```

## Where the flows use it

| Flow step | `work` describes | Findings go to |
| --- | --- | --- |
| TDD p02 recon | the contract's goal, rules and modules | `02-recon.md` "Relevant learnings" |
| TDD p07 plan | each slice's modules (only if p02 found nothing for them) | the slice's `Known traps:` field in 05-plan.md |
| TDD p15 review | the diff summary: files and modules changed | the review's "Known patterns" |
| TDD bugfix b2 | the symptoms and the module | bug.md "Root cause" context |
| refactor r02 | the goal, target modules, kind of refactoring | `02-recon.md` |
| spike s02 | the question, options and modules | `02-prior-art.md` |
| review v02, v04 | the PR's changed modules and intent | `02-recon.md`; paths passed as `known:` to v04 |
| incident i02, i05 | the symptoms and modules | `02-evidence.md`; paths passed as `known:` to i05 |
| ad hoc | whatever the user asks | the chat |

Record every learning path the curator returned in state.md `compound.recalled`. When a later RESULT says a learning was applied, add it to `compound.applied`. Learnings recalled but never applied over many tickets are refresh candidates.

Empty store or no hits is a real answer: say "nothing recorded yet for this area; worth capturing if something surprises us".
