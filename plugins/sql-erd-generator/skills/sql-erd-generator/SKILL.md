---
name: sql-erd-generator
description: Generates an entity relationship diagram (ERD) from a set of PostgreSQL .sql files, including module-wise feature scripts (run when a feature is enabled) and service scripts (run when a feature changes). Replays the scripts in order and writes an interactive HTML page, Mermaid Markdown, SVG and PNG. Use it whenever someone attaches or points to .sql files, migrations, DDL or a schema dump and asks for an ERD, ER diagram, database or schema diagram, table relationships, or "how are these tables connected", even if they don't say "ERD". Also use it to redraw an ERD after new service scripts, or to draw one module only.
---

# SQL ERD generator

The final schema is not written in any one file. The feature script creates a module's tables, and later service scripts add, rename and drop things. So the diagram comes from **replaying** the scripts in run order, not from reading the CREATE TABLE statements. `scripts/sql_erd.py` does this the same way every time. Use it instead of reading the SQL and drawing by hand: on a large set, reading by eye misses a renamed column or a dropped key, and nobody notices.

It needs Python 3.8 or later and nothing else.

Paths below that start with `scripts/` or `tests/` are inside the folder of this SKILL.md. Your shell usually starts somewhere else (in Cursor, in the workspace root), so put that folder's full path in front. Use `python` or `py` where there is no `python3`.

## 1. Collect the scripts

Take what the person gives: files, a folder, a .zip, or SQL pasted in the chat (save each pasted script under the name they gave). In an editor such as Cursor, use the files and folders they mention with @, or that they have open; search the workspace for `*feature*.sql` and `*service*.sql` before you ask for a path. If there is nothing, ask for the feature and service scripts of the modules they want. Suggest adding the core module (employee, tenant, user, ...) too, because most modules point to it.

Work on the set as given. A partial set is normal: the script draws a table that is used but not created as a dashed box.

## 2. Check the order

```bash
python3 scripts/sql_erd.py <files, folders or zips> --plan
```

This prints the module, kind and sequence read from each file name, and the run order: feature scripts first, then service scripts by number, version or date (2 before 10). A script that uses a table comes after the script that creates it. Rollback scripts are left out.

Read the plan before drawing, because a wrong order gives a wrong diagram that looks right. If it prints "Confirm with the person", or something looks wrong to you, fix it:

| Problem | Fix |
| --- | --- |
| The names follow a rule that the script does not know | `--pattern '(?P<module>\w+)_(?P<kind>feat\|patch)_(?P<seq>\d+)'` |
| The names do not show the order | Ask for the order, then `--order order.txt`, one file name per line |
| One or two files are unclear | Read them. If their content settles it, use `--order` and say what you decided; if not, ask |

Ask only about what you can't settle, in one message.

If ticket numbers and version numbers disagree, the plan says so. The version is used, and this does not block drawing. Check whether the other order would fail (for example, a column is changed after it was dropped) and tell the person which one works.

## 3. Draw

```bash
python3 scripts/sql_erd.py <same inputs> --out <output folder> --title "Leave and Attendance ERD"
```

In a repository, use `docs/erd/` as the output folder unless the project has another place for diagrams, and leave committing to the person. If they ask for the diagram in the chat, paste the Mermaid block of the module from `erd.md`.

| File | For |
| --- | --- |
| `erd.html` | Main result. One offline page: search, zoom, hide modules, click a table for columns, links and history |
| `erd.md` | Mermaid diagrams (all modules, then one each), links, service-script changes, things to check |
| `erd.svg`, `erd.png` | Documents and slides |
| `schema.json` | The final schema as data, for questions about it: `tables[]` with `id`, `module`, `columns[]` (`name`, `type`, `required`, `keys`, `script`), `links[]` (`columns`, `to`, `declared`, `reason`) and `history[]` |

Useful options:

- `--modules leave,payroll`: only these modules, plus the tables they touch. Feed the full script set anyway, so that the neighbours are right.
- `--collapse tenant`: no lines to a table that nearly every table points to. The script gives a tip when this would help.
- `--no-guess`: declared foreign keys only.
- `--columns keys`: keys only in the SVG and PNG. This is automatic above 40 tables.

If `erd.png` could not be made, no browser or converter could be used (none installed, or the sandbox blocks it). Say so, and mention the page's Download PNG button.

## 4. Settle the undeclared links

Many scripts have `employee_id` with no FOREIGN KEY. The script links such a column when exactly one table fits by name and type, and draws the link **dashed**, with the label `ref` on the column in place of `FK`, so nobody takes it for a database constraint. It lists every link that it found this way. Go through that list and "To check":

- **A link looks wrong for the domain** → run again with `--unlink table.column`.
- **"could point to A or B", or "no table fits"** → look at the scripts for evidence (a comment, a join in a view or function, the same column elsewhere). If you find it, run again with `--link child.column=parent.column`. If not, leave it out and ask the person.
- **A link fits, but its meaning is open** (is `attachment.emp_id` the uploader or the requester?) → keep the link; mention it only if the answer changes the diagram.

Deliver the diagram first and put open questions in the same message; don't hold it back for an answer.

Never present a dashed link as a foreign key. People use ERDs to plan deletes and joins, and a constraint that does not exist leads them wrong.

When the person confirms links or an order, offer to keep the answers in a file for the next run: `--config erd.config.json`, with any of the keys `pattern`, `order`, `link`, `unlink`, `collapse`, `title` (`order`, `link`, `unlink` and `collapse` are lists).

## 5. Check and hand over

Open `erd.png` (or `erd.svg`) and look at it; if a browser tool is at hand, open `erd.html` too. For one module that has service scripts, compare its columns in `schema.json` with the last service script that changed them.

Give the person `erd.html` first, then the other files. In the message:

1. One line: how many tables, modules and scripts, and how many links are declared and how many were found from names.
2. What they must check, in order of importance. Findings that point to a bug in the scripts come first: a `CREATE TABLE IF NOT EXISTS` that does nothing because the table exists (its new columns never reach the database), a change to a column that does not exist, or a table created twice.
3. If a rollback script was left out, ask whether it was ever run, and say what would change in the diagram. If it was, run again with `--order` and include it.
4. The tables that are missing from the set, and which module's scripts would fill them in.

Say that the diagram shows what the scripts produce, not the live database, when they want the schema "as it is today".

When they ask what looks off, also read the service scripts themselves and put what you find with the bugs in point 2. The replay follows structure only, so it does not see a column that is dropped without moving its data, a SET NOT NULL with no fill for existing rows, or a later script that undoes an earlier one. When they only asked for the diagram, one line about such a risk is enough.

Keep it short. The full lists are already in the page and in `erd.md`.

## Adding scripts later

Run the same command again with **all** the scripts, old and new. A service script alone is only the difference, so drawing it alone loses the tables it changes.

## Limits

- PostgreSQL only. For MySQL, Oracle or SQL Server scripts, say that the result is not reliable before drawing anything.
- Table names built at run time, and tables made by calling a function, can't be read from the files. The script reports them; tell the person.
- Changes inside `IF ... THEN` in a DO block are drawn as applied. When the condition is not a simple "already exists" check, the script reports it.
- Service scripts of different modules are ordered by number together (all the 1s, then all the 2s). The names do not say more. This matters only when two modules change the same table.
- Unique rules over several columns are on the page and in `schema.json`, not in the pictures.
- Views, triggers, plain indexes, check constraints and data (INSERT, UPDATE) are not drawn.

After changing anything in `scripts/`, run `python3 tests/test_sql_erd.py`.
