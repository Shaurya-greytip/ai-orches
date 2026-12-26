# <ID>: <title>

- Kind: <new behaviour | bug | refactor | question | incident>
- Size: <small | normal>
- Status: understand
- Contract approved: no
- Proof approved: no
- Branch: <branch> from <base>
- Pace: slice
- Working:
- Next: <the one next step>

## Goal

<Two or three plain sentences: who needs this and what is different afterwards.>

## Story

<!-- Every sentence of the story, in its own words. "Becomes": R numbers, a Q number, or "not testable: reason". -->

| S | The story says | Becomes |
| --- | --- | --- |
| S1 | <sentence> | R1 |

## Rules

<!-- "From": the S numbers, or "assumed: why", and later "assumed: why, confirmed <date>". -->

| Rule | What must be true | From |
| --- | --- | --- |
| R1 | <rule> | S1 |

## Contract

<!-- Only what callers see: path, fields with types, status codes, error body, who may call it, events. No class names. -->

## Edge cases

<!-- One column per endpoint, listener or job. Every box: C numbers, a Q number, or "n/a: reason". -->

| Kind | <POST /path> |
| --- | --- |
| Input | |
| Limits | |
| Not found | |
| Duplicate | |
| Access | |
| Wrong state | |
| Two at once | |
| Lists | |
| Dates | |
| Money | |
| Other service | |
| Events | |
| Old data | |

## Cases

<!-- "Then" is an exact value, status or row, never "works". Test: unit, web, database, full or run. -->

| Case | Rule | When | Then | Test |
| --- | --- | --- | --- | --- |
| C1 | R1 | <input and state> | <exact result> | <unit> |

## Second list

<!-- What the other agent found that this list did not have, and what was done with it. "Nothing new" is an answer. -->

## Impact

<!-- From /impact: affected services, unresolved calls. Or why no other service can notice. -->

## Questions

| Q | Question | Answer | Blocking |
| --- | --- | --- | --- |

## Slices

| Slice | What it adds | Cases | Status |
| --- | --- | --- | --- |

## Decisions

<!-- One line each, newest last: date, what was decided, why. -->

## Log

<!-- Written by slices.py. -->
