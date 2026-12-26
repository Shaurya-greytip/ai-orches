# TDD State: <TICKET>

Every TDD-flow skill reads this file first and updates it before it stops.
Keep it short: one history line per finished todo.

```yaml
ticket: PROJ-123
flow: tdd
repo: <absolute repo root>   # every subagent brief carries it; the checker stops if it is not this ticket's git root
type: story                # story | bugfix (bugfix uses stages bug-repro | bug-root-cause | bug-fix | bug-close | done)
title: <short story title>
source: <JIRA link / SRS section / spec file>
slicePrefix: px            # short lowercase code used in slice ids, e.g. rot, wk, sl

stage: contract            # contract | recon | test-design | locked | planning | scaffolding
                           # | test-suite | red-baseline | implementing | openapi | review
                           # | quality-gate | done
currentTodo: p01-contract
nextTodo: p01-contract     # the step that runs on "next"; move it on only when that step is finished

lastRun:                   # set by the main chat when a subagent returns NEEDS_DECISION
  todo: none
  agent: none              # subagent type
  agentId: none            # pass back to resume it with the user's answer

batch: none                # none, or a user-granted range, e.g. "rot-07..rot-10 (no commits)"
                           # set only when the user explicitly asks; cleared when the range ends

gates:                     # ★ approvals: "approved <date>" only after the user said "approved"
  p05: pending             # test-case review
  p06: pending             # lock
  p08: pending             # plan
  p10: pending             # TC mapping
  p11: pending             # RED count
  p17: pending             # quality gate

tcLock:
  locked: false
  approvedTcCount: 0
  postLockChanges:
    total: 0
    SMALL: 0
    MEDIUM: 0
    LARGE: 0
    initiatorUSER: 0
    initiatorAGENT: 0
  entries: []              # e.g. [TC-CHG-001]

progress:
  baselineGreen: 0         # behaviorally GREEN at RED baseline
  green: 0                 # locked TCs GREEN now
  red: 0

compound:                  # this ticket's compounding ledger
  recalled: []             # learning paths recall surfaced (p02, p07, p15, b2)
  applied: []              # recalled learnings a RESULT says shaped a change
  lessons: []              # lesson drafts written at the moment of correction (lessons/NN-slug.md)
  captured: []             # what orch-curator wrote: checks, standards, concepts, learnings

openapi: pending           # pending | implemented | deferred
qualityGate: pending       # pending | pass | fail
commits: []                # e.g. ["a1b2c3d rot-07-validator"]
```

## Artifacts

| File | Written by | Status |
| --- | --- | --- |
| 01-contract.md | phase 1 | |
| 02-recon.md | phase 1 | |
| 03-test-cases.md | `test-cases` | |
| 04-lock-ledger.md | `requirement-changed` | |
| 05-plan.md | `slice-plan` | |
| 06-tc-mapping.md | `red-tests` | |

## History

<!-- one line per finished todo: date | todo id | result, under 100 characters | GREEN x/N (– before the lock) | commit -->
