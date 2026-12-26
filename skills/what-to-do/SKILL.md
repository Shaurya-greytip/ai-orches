---
name: what-to-do
description: Shows what is done, what is pending and what you can do now, read straight from each work item's state.md, as a short list of commands to pick from. Changes nothing and starts nothing. Use when you type /what-to-do, or ask what is done, what is left, where a ticket stands, what is waiting on you, or what you can do next.
---

# What to do

Answer three questions from the files, then stop: **what is done, what is pending, what can I do now.**

**Ignore everything else.** Not this chat's history, not the plan in the sidebar, not learnings, not Compound Engineering, not any flow's rules about headers and footers. Start no flow, pass no gate, call no subagent, run no build or test, edit nothing. Works in Ask or Agent mode.

## Steps

1. From the repo root, run:

   ```bash
   python3 "<this skill's folder>/scripts/what_to_do.py" "<repo root>" [<ID>]
   ```

   Several repos open and none named → run it once per repo.

2. Show the output in one `text` block, exactly as printed. Do not summarise, reorder or add options.
3. Below it, one line: `Reply with a number or type the command.` Nothing after that.

## When the user picks

A number means that line's command, and typing it counts as the user typing the command. Load the skill that owns it and carry on under that skill's rules. Four limits:

- A line that says `approved` is a ★ gate: ask the user to type the word `approved`. A number never passes a gate.
- A command with `<…>` in it: ask for the missing part first.
- `Q<n>: <your answer>`, or the user simply answers one: record it as "Answers" in the `feature` skill's `phases/1-understand.md` says, then stop.
- `Check first:` lines in the output: say which file disagrees before running anything, and let the user decide.

## If the script cannot run

No terminal (Ask mode) or no python3: read every `docs/*/*/state.md` and `local-docs/*/*/state.md` yourself and print the same layout.

- **Done:** a todo with a finished History line (TDD) or a finished Queue row (other flows). A ★ gate is done only when it is recorded as approved.
- **Waiting on you:** a gate that is written but not approved, and every question under "Open questions" in `01-contract.md` until p05 is approved.
- **Pending:** every other todo, in order, from `05-plan.md` (TDD) or the Queue table. No plan yet → say the slices are not planned.
- Never fill a gap from memory. If a file does not say it, write "not recorded".
