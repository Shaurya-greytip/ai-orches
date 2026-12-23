# sql-erd-generator

A Cursor plugin with one skill: it draws an ERD from a set of PostgreSQL scripts. It replays the **feature scripts** (run when a module is enabled), then the **service scripts** (run when the module changes), and draws the schema that results.

It needs Python 3.8 or later and no packages. It is separate from the ai-orchestrator set in this repo: install either one without the other.

## Install

```bash
./install.sh               # as a local Cursor plugin: ~/.cursor/plugins/local/sql-erd-generator
./install.sh --uninstall   # remove it
```

Then restart Cursor. Some company accounts must allow local plugins first; in that case copy `skills/sql-erd-generator` to `~/.cursor/skills/`, or to `.cursor/skills/` in one repo.

## Use

In an Agent chat, mention the scripts and ask in plain words, or type `/` and choose `sql-erd-generator`:

> @db/scripts draw the ERD of the leave and payroll modules

Or run it without an agent:

```bash
python3 skills/sql-erd-generator/scripts/sql_erd.py path/to/scripts --plan        # how the names are read, and the run order
python3 skills/sql-erd-generator/scripts/sql_erd.py path/to/scripts --out docs/erd
```

| Output | For |
| --- | --- |
| `erd.html` | Search, zoom, hide modules, click a table for its columns, links and history. One file, works offline |
| `erd.md` | Mermaid diagrams, the list of links, what each service script changed, things to check |
| `erd.svg`, `erd.png` | Documents and slides |
| `schema.json` | The final schema as data |

Module, kind and order come from the file names, such as `leave_feature.sql` and `leave_service_02_half_day.sql`. For another naming rule, use `--pattern` or `--order`; `--help` lists every option.

A solid line is a foreign key declared in the scripts. A dashed line marked `ref` was found from the column name, and the database does not enforce it.

## Tests and evals

- `python3 skills/sql-erd-generator/tests/test_sql_erd.py`: also run by `make test` and CI.
- [Evals](skills/sql-erd-generator/evals/README.md): two agent cases with their results.
