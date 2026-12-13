# TDD State: <TICKET>

Every TDD-flow skill reads this file first and updates it before it stops.
Keep it short: one history line per finished todo.

```yaml
ticket: PROJ-42
flow: tdd
repo: /home/claude/sandbox/billing   # every subagent brief carries it; the checker stops if it is not this ticket's git root
type: story                # story | bugfix (bugfix uses stages bug-repro | bug-root-cause | bug-fix | bug-close | done)
title: Late fee for overdue invoices
source: chat (pasted story)
slicePrefix: lf            # short lowercase code used in slice ids, e.g. rot, wk, sl

stage: done           # contract | recon | test-design | locked | planning | scaffolding
                           # | test-suite | red-baseline | implementing | openapi | review
                           # | quality-gate | done
currentTodo: p18-changelog
nextTodo: none

lastRun:                   # set by the main chat when a subagent returns NEEDS_DECISION
  todo: none
  agent: none              # subagent type
  agentId: none            # pass back to resume it with the user's answer

batch: none                # none, or a user-granted range, e.g. "rot-07..rot-10 (no commits)"
                           # set only when the user explicitly asks; cleared when the range ends

gates:
  p05: approved 2026-12-13
  p06: approved 2026-12-13
  p08: approved 2026-12-13
  p10: approved 2026-12-13
  p11: approved 2026-12-13
  p17: approved 2026-12-13

tcLock:
  locked: true
  approvedTcCount: 9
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
  green: 9                 # locked TCs GREEN now
  red: 0

compound:                  # this ticket's compounding ledger
  recalled: []             # learning paths recall surfaced (p02, p07, p15, b2)
  applied: []              # recalled learnings a RESULT says shaped a change
  lessons: []              # lesson drafts written at the moment of correction (lessons/NN-slug.md)
  captured: []             # what orch-curator wrote: checks, standards, concepts, learnings

openapi: deferred          # pending | implemented | deferred
qualityGate: pass          # pending | pass | fail
commits: []                # e.g. ["a1b2c3d rot-07-validator"]
```

## Artifacts

| File | Written by | Status |
| --- | --- | --- |
| 01-contract.md | defining-the-contract | |
| 02-recon.md | scanning-the-codebase | |
| 03-test-cases.md | designing-test-cases | |
| 04-lock-ledger.md | handling-requirement-changes | |
| 05-plan.md | planning-slices | |
| 06-tc-mapping.md | writing-failing-tests | |

## History

<!-- one line per finished todo: date | todo id | result | GREEN x/N | commit -->
2026-12-13 | p01-contract | 6 rules, 1 assumption, 2 open questions | – |
2026-12-13 | p02-recon | reuse Invoice; create LateFeeCalculator; 0 learnings | – |
2026-12-13 | p03-test-strategy | unit only | – |
2026-12-13 | p04-test-cases | 9 TCs, 0 uncovered | – |
2026-12-13 | p05-tc-review-gate | approved; lenses: 0 findings | – |
2026-12-13 | p06-tc-lock | LOCKED v1, 9 TCs | 0/9 |
2026-12-13 | p07-impl-plan | 3 behavior slices | 0/9 |
2026-12-13 | p08-plan-review-gate | approved | 0/9 |
2026-12-13 | lf-00-preflight | 4 tests green, 0 pre-existing failures | 0/9 |
2026-12-13 | lf-01-calculator-shell | DONE 2 files | 0/9 |
2026-12-13 | p09-test-suite | 9 tests | 0/9 |
2026-12-13 | p10-tc-mapping | 9/9 mapped | 0/9 |
2026-12-13 | p11-red-baseline | behavioral RED 9, structural 0 | 0/9 |
2026-12-13 | lf-02-validation | DONE +2 | 2/9 |
2026-12-13 | lf-03-fee-periods | DONE expected +5, got +6 (TC-LF-C-007 early) | 8/9 |
2026-12-13 | lf-04-gold-exemption | DONE +1 | 9/9 |
2026-12-13 | p12-openapi | deferred (no API) | 9/9 |
2026-12-13 | p13-regression | 13 passed | 9/9 |
2026-12-13 | p14-traceability | 0 uncovered | 9/9 |
2026-12-13 | p15-adversarial | 1 LOW (null invoice → NPE), accepted | 9/9 |
2026-12-13 | p16-learnings | 1 process lesson, 0 code lessons | 9/9 |
2026-12-13 | p17-quality-gate | pass | 9/9 |
2026-12-13 | p18-changelog | done | 9/9 |
