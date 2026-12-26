---
name: devflow-help
description: Shows where a story stands, and answers questions without disturbing the work - also from another chat while a story is being built. What is done, left and waiting for you, why is this line here, how do I run or debug this case, what did slice 2 change, how does this code work, which DevFlow command fits, how do I change the flow, what to do when a run went wrong. Never edits code and never starts work. Use when you type /devflow-help, or ask where you are, what is happening in the background, or how to use, debug, steer or change DevFlow, or about a story that is in progress elsewhere.
---

# Help: ask anything, disturb nothing

**This chat only reads.** Another chat may be building in the same folder right now. So: no edit, no build, no test run, no checkout, no story step. Works in Ask mode too, by reading the files.

Give the answer first, in plain words, then where it comes from (file and line). Do not start work, also not when the answer is "that is a bug".

`<story skill>` is the `story` folder beside this skill; `D` is `docs/stories/<ID>` (or `local-docs/stories/<ID>`).

**`/devflow-help` with nothing after it:** run `slices.py where <repo>` and show the output as printed. If "working since" is hours old, say that the building chat probably stopped. A line the user picks is for the building chat: give it to them to paste. No terminal (Ask mode) → read the newest unfinished `story.md` and answer the same: doing now, done, left, waiting for you. No story there → say in one line what DevFlow does, and give one example each of `/story`, `/impact` and `/devflow-help`.

| The question | Get the answer from |
| --- | --- |
| Where are we, what is it doing? | `slices.py where <repo>` |
| **Why is this line here?** | `slices.py why D File.java:42`. It names the slice, case, rule and story sentence. Then read the code and say whether that case really needs the line |
| **How do I run or debug this?** | `slices.py debug D C3`: the test, the command, places for a breakpoint. Explain what to look at there |
| What did a slice change? | `slices.py show D 2` (with `--diff` for the code) |
| What happens if I go back? | `slices.py back D 2`, without `--yes`: it only shows |
| What would change if I clarify this? | `slices.py touches D "C3 R1"` |
| Why was it decided like this? | `Decisions` and `Log` in `story.md`, then `git log` |
| How does this code work? | read it; for other services, [the impact skill](../impact/SKILL.md) |
| Is this correct? | compare the code with the case and the rule, and say what you see. Not sure → name the test that would show it |
| Which command do I use, how do I change the flow, something went wrong | [references/guide.md](references/guide.md) |

The scripts are in `<story skill>/scripts/`. Only the commands above; `start`, `save`, `back --yes` and `clean` belong to the building chat.

## When the answer means something must change

Do not change it here. Offer both, and let the user choose:

1. **Now:** a sentence to paste into the building chat, ready to send. Example: `this is wrong: C3 must be 409, not 400, because the order exists already`.
2. **At its next stop, without interrupting:** after a yes, leave a note. The building chat is shown it when the slice ends, and must deal with it first:

   ```bash
   python3 "<story skill>/scripts/slices.py" note D "C3 must be 409, not 400: the order exists already"
   ```

No story is being built and the user wants work done → name the command to type, with their words filled in.
