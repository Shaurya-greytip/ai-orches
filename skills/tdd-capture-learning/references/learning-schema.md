# Learning schema (docs/solutions)

Compatible with Compound Engineering's `docs/solutions/` store, so its `ce-compound`, refresh and learnings researcher read the same notes.

Path: `docs/solutions/<category>/<slug>.md`. No date in the filename. Before choosing `category`, `component` or `root_cause`, look at what the existing store already uses for this area and reuse it; fall back to the lists below only for a new area.

## Frontmatter

```yaml
---
title: "<one-line lesson>"
date: YYYY-MM-DD
module: "<module, package or area>"
problem_type: <one value from the tracks below>
component: <open vocabulary, e.g. service_layer, api_layer, data_model, database, authentication, testing_framework>
severity: critical | high | medium | low
tags: ["<keyword>", "<keyword>"]
category: <directory name>
ticket: <TICKET>
# bug track only (required):
symptoms: ["<observable symptom>"]          # 1–5
root_cause: <open vocabulary, e.g. missing_validation, wrong_api, concurrency, config_error, logic_error, test_isolation>
resolution_type: code_fix | migration | config_change | test_fix | dependency_update | environment_setup | workflow_improvement | documentation_update | tooling_addition
# knowledge track (recommended):
applies_when: ["<situation where a future agent should read this>"]
# optional:
retire_when: "<external change that would make this obsolete, and how to check it>"
last_updated: YYYY-MM-DD
status: stale            # only set by a refresh that could not confirm it still holds
stale_reason: "<why>"
stale_date: YYYY-MM-DD
---
```

## Tracks

| Track | problem_type values | Default category |
| --- | --- | --- |
| Bug | build_error, test_failure, runtime_error, performance_issue, database_issue, security_issue, ui_bug, integration_issue, logic_error | `build-errors/`, `test-failures/`, `runtime-errors/`, `performance-issues/`, `database-issues/`, `security-issues/`, `ui-bugs/`, `integration-issues/`, `logic-errors/` |
| Knowledge | architecture_pattern, design_pattern, tooling_decision, convention, workflow_issue, developer_experience, documentation_gap, best_practice (fallback) | `architecture-patterns/`, `design-patterns/`, `tooling-decisions/`, `conventions/`, `workflow-issues/`, `developer-experience/`, `documentation-gaps/`, `best-practices/` |

## Body sections

**Bug track:** Problem · Symptoms · What Didn't Work · Solution · Why This Works · Prevention
**Knowledge track:** Context · Guidance · Why This Matters · When to Apply · Examples

## Rules

- Code-behavior claims cite the file and the function, class or config key that defines them, read from the current code. A line number only when nothing else names the spot.
- "Fixed in" claims cite the PR, not a commit hash (hashes change on squash or rebase).
- Point at tests, files and PRs; do not paste them.
- If a check or a `CODING_STANDARDS.md` rule now holds the lesson, say so in one line and keep only what it cannot hold.
- No ticket-temporary details as guidance (slice ids, branch names).
