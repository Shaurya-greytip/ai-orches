---
name: where-am-i
description: Shows where a DevFlow story stands - what is being built right now, what is done, what is left, what waits for you, and a numbered list of what you can say next. Read-only, works from any chat, also while another chat is building. Use when you type /where-am-i, or ask where you are, what is done, what is pending, what is happening in the background, or what you can do now.
---

# Where am I?

Changes nothing and starts nothing. The files answer, not this chat's memory.

1. Run, from the repo of the service (`<story skill>` is the `story` folder beside this skill):

   ```bash
   python3 "<story skill>/scripts/slices.py" where <repo> [ID]
   ```

2. Show the output as printed, in one `text` block. Add nothing to it, except when it is plainly at odds with what you see (for example "working since" is hours old: the building chat probably stopped; say so).
3. End with: `Reply with a number, or say it in your own words.`

**When the user picks a number:** in the chat that builds the story, it counts as saying that line, and the [story skill](../story/SKILL.md) goes on. In any other chat, give the line to paste into the building chat, so that two chats never build at once. If no chat is building, ask, and then continue here.

- `approved` must be typed as a word: a number never approves.
- A line with `<…>` needs the missing part first.

No terminal here (Ask mode)? Read the newest `docs/stories/*/story.md` that is not done (or `local-docs/stories/`), and answer the same five things: doing now, done, left, waiting for you, what you can say. What the file does not say is "not recorded".
