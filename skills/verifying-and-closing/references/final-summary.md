# Merge-ready checklist

```text
[ ] All locked behavioral tests pass
[ ] Relevant existing tests pass
[ ] Regression tests pass (p13)
[ ] No unexplained failures
[ ] No unexpected scope
[ ] Implementation matches the locked contract
[ ] Architecture and names follow project conventions and the approved Names section
[ ] No leftover scaffolding or unnecessary code
[ ] Traceability checked, no uncovered requirements (p14)
[ ] Adversarial review done from a fresh context, findings resolved or accepted (p15)
[ ] Every lesson draft captured, skipped with a reason, or reported (p16)
[ ] Process retro done; approved environment changes applied
[ ] Post-lock changes recorded in the ledger
[ ] OpenAPI asked: implemented or deferred (p12)
[ ] Quality gate executed and reported (p17), mutation results reported if configured
[ ] User reviewed the gate results
[ ] User-approved commits for gate fixes and docs
```

Never claim success for tests that were not executed.

# Final summary (post in chat)

## Requirement
Short summary.

## Contract
Key business rules and assumptions.

## Test cases
```text
Approved: N
Passing:  N
```
Grouped by entity.

## Lock stats
```text
tcLock:
  locked: true
  approvedTcCount: N
  postLockChanges:
    total: T
    SMALL: s
    MEDIUM: m
    LARGE: l
    initiatorUSER: u
    initiatorAGENT: a
```

## Implementation
One line per slice.

## RED → GREEN progress
```text
Baseline:           0 / N
After <slice>:     10 / N
After <slice>:     24 / N
Final:              N / N
```

## OpenAPI
Implemented / deferred.

## Review
Regression result, traceability result, adversarial findings (or "No findings").

## Compounding
```text
Recalled:  N learnings (p02, p07, p15)   Applied: M   (list the ones that changed a decision)
Lessons:   K drafts written during the ticket
Captured:  checks a · standards b · concepts c · learnings d · reported e · skipped f
Escalated: <a lesson that came back and moved to a test or standard, or none>
Process:   <environment changes approved at p16, or none>
```
A ticket that recalled nothing and captured nothing in a well-used area is a signal: the store or its `applies_when` lines need a refresh.

## Quality gate
```text
test --continue: pass / fail
qualityGate:     pass / fail   (or build / check if no qualityGate task)
mutation:        <score> / not configured
```

## Commits
Hash + todo id per commit; note any uncommitted work.

## Files changed
Important files only.

## Risks / follow-ups
Remaining concerns.
