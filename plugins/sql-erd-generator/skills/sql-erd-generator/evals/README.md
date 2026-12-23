# Evals

Two requests, written the way a person would type them, with invented scripts. Each case folder has the prompt (`prompt.md`), the expected outcome (`case.yaml`), one check per file (`graders/`) and the scripts (`files/`).

| Case | What it tests |
| --- | --- |
| `hr-suite-full-erd` | 4 modules, 13 scripts: renames, dropped columns, DDL inside `DO $$` and `EXECUTE`, partitions, service script 10 after 2, a rollback script, foreign keys declared in some scripts only |
| `leave-partial-set` | One module without its core tables: `${schema}` placeholders, a `CREATE TABLE IF NOT EXISTS` that does nothing, ticket numbers that disagree with version numbers |

## Run them

- **The generator alone:** `python3 tests/test_sql_erd.py` checks the schema facts of both cases. This is what CI runs.
- **An agent, in Cursor:** open a new Agent chat in a copy of the case's `files/` folder, paste the text under the settings block of `prompt.md`, then go through `graders/`.
- **An agent, with the Claude Code command line:** `claude plugin eval . --allow-tools Write,Edit,Bash --scaffold`, from the skill folder. These are billed model runs.

## Results

2026-12-23, Claude Opus 5.6 as the agent, one run per cell, 6 checks per case:

| Case | With the skill, round 1 | With the skill, round 2 | Without the skill |
| --- | --- | --- | --- |
| `hr-suite-full-erd` | 6/6 | 6/6 | 6/6 |
| `leave-partial-set` | 6/6 | 6/6 | 6/6 |

The checks do not separate the two on sets of this size: a careful agent also gets the schema right without the skill. What the skill adds here is the interactive page, the list of service-script changes and the same result every time.

Round 1 led to these changes: undeclared links are marked `ref` in place of `FK`, have their own colour and no longer share a line with real foreign keys; the plan warns when ticket and version order disagree; `created_by` columns are reported.

The columns, types, keys and declared foreign keys of both cases also match a real PostgreSQL engine (PGlite) that ran the same scripts.

Limits: one run per cell, the scripts were invented by the author of the skill, the last wording changes in SKILL.md came after round 2, and no run was made in Cursor itself.
