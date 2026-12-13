# Refactor artifacts

All in `docs/refactor/<ID>/`. Keep each short: point to files and tests instead of copying them.

## 01-goal.md

```markdown
# <ID>: <end state in a few words>

## Why
<the pain, one paragraph, with one concrete example: "adding a discount type means editing 4 classes">

## Target
<files or modules>

## End state
<one sentence>

## Invariants (must not change)
- Public API: <which endpoints, methods, signatures>
- Data: <tables, columns, serialized formats>
- Messages and events: <topics, payloads>
- Errors: <types and codes callers rely on>
- Performance: <budget, e.g. p95 of quote() within +5% of baseline> | none

## Non-goals
- <what this refactor will not touch>

## Done when
- <checkable statements>
```

## 03-safety-net.md

```markdown
# Safety net: <ID>

## Baseline (r03)
Commands and counts · pre-existing failures · coverage · benchmark (command, median, spread, runs)

## Net (r04)
| Behavior | Test | New? | Caught when sabotaged |
| --- | --- | --- | --- |

Unpinned, with why: …
Suspected bugs pinned as-is: … (not fixed here; ticket: …)

## Gate (r05)
Approved <date> · net tests N · caught x/y
```

## 04-plan.md

One block per step, in order:

```markdown
### <prefix>-NN-<slug>
Refactoring: <catalogue name>
What:        <one sentence: what moves where>
Files:       <list> (expected count: N)
Keeps GREEN because: <one line>
Commit:      <one line message>
```

## 05-review.md

`## Equivalence` (the analyst's findings and what was done about each) and `## Verify` (gate table and the before/after comparison).

## 06-summary.md

End state vs goal · steps done and commits · net numbers · baseline vs after · characterization tests decision · compound ledger (recalled, applied, lessons, captured) · follow-ups (bugs found, behavior changes split out).

## Refactoring catalogue (names to use in plans)

Use the standard names so a step says exactly what it does:

| Small | Larger (several steps) |
| --- | --- |
| Rename Variable / Function / Field / Class | Extract Class, Inline Class |
| Extract Function, Inline Function | Move Function / Field between classes or modules |
| Extract Variable, Inline Variable | Split Phase (parse → compute → render) |
| Introduce Parameter Object | Replace Conditional with Polymorphism |
| Combine Functions into Class | Replace Type Code with Subclasses or Strategy |
| Encapsulate Variable / Collection | Branch by Abstraction (introduce interface, migrate callers, remove old) |
| Replace Magic Literal with Constant | Parallel Change: expand → migrate → contract |
| Slide Statements, Split Loop | Strangler Fig for a module (route by route) |
| Remove Dead Code (with proof nothing calls it) | Separate Query from Modifier |

Larger refactorings are planned as several steps, each keeping the build GREEN, never as one.
