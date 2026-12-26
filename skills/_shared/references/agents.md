# The four helpers, and which model runs them

| Helper | Does | Changes files? |
| --- | --- | --- |
| `devflow-planner` | reads code and history, traces causes | no |
| `devflow-builder` | writes one slice: tests and code | yes |
| `devflow-checker` | runs builds, tests, tools, the real service | no source files |
| `devflow-reviewer` | fresh eyes: its own list of cases, reviews of a diff | no |

The heavy reading and output stays with the helper, and a short result comes back. This chat keeps the plan and talks to the user. A lookup of one file or one command needs no helper.

## The brief

A helper knows nothing about this chat. Give it, in a few lines: the absolute repo path, the story folder, what to do, which cases or files, the commands from `AGENTS.md`, the absolute path of this skill set, and what to send back. Name files; do not paste them. Facts the user gave in the chat go in as written.

- `devflow-builder` and `devflow-checker` share the checkout: **one at a time**. The other two may run together.
- `devflow-reviewer` must stay independent: the story and the code, never your opinion or your list of cases.
- It asks a question → answer it from the story, or ask the user, then continue the same helper.
- Read the result critically. "Done" without a test count or an output is not done.

The type is not known to the Task tool → use `generalPurpose` and start the brief with "Read `~/.cursor/agents/<name>.md` first and follow it" (as a plugin: `<this skill set>/../agents/<name>.md`), and for the two read-only ones: "Do not create, change or delete any file." No Task tool at all → do the work here, one part at a time, and keep the same rules.

## Models: ask once

The choice is kept in `~/.cursor/devflow-models.md`. Missing → before the first story, ask one question:

> Use the same model as this chat for everything? Or name one for: understand and plan · write code · run checks · review.

"Same" is the default, and the answer when they do not care. Then write the file:

```text
# DevFlow models. Say "change models" to change this.
plan: same
write: same
check: same
review: same
```

`same` → pass no model to the Task tool. A name → pass it, only if it is one that the Task tool offers in this session; otherwise say so, use `same`, and leave the file alone. Never choose another model by yourself, also not for a hard or an easy step. When a story starts, show the choice in one line if any of them is not `same`. "Change models" → ask again and rewrite the file.
