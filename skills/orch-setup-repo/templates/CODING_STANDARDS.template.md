# Coding Standards

Review criteria for every change in this repository. The flows' reviews (TDD p15, refactor r90, PR review v04) and Compound Engineering's standards reviewer grade **changed lines** against these written rules only. A `CODING_STANDARDS.md` in a subfolder adds rules for that subtree; the nearer file wins on conflict.

## How a rule gets here

A defect class enters this file only when it appeared in a review finding the author fixed, a fix commit, a cleanup that removed it, or a `docs/solutions/` learning, **and** no test or lint rule can catch it. State it as a condition that stays true without naming volatile numbers or symbols. When a check starts covering a rule, the rule is removed (a refresh does this).

## What counts as a finding

- It is on a line the change introduced or modified.
- The rule covers that kind of file by its own stated scope.
- The change does not record it as a deliberate trade-off.

## Rules

<!-- Grouped by area. Start empty; orch-capture-learning and orch-refresh-learnings add and prune rules here. Example:

## Persistence

- A repository query for a soft-deletable entity filters out deleted rows, unless the method name says it includes them.
-->
