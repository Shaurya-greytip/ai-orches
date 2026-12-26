# Guide: which command, how to steer, what went wrong

## Which command?

| You want to | Type |
| --- | --- |
| do any work: story, bug, refactor, experiment, production problem | `/story <in your own words>` |
| only the list of cases, to discuss with someone | `/story only the cases: <story>` |
| write one rule or class strictly test-first, without a story file | `/story test-first: <rule>` |
| know what a change breaks elsewhere | `/impact <change>` |
| check code that is already written | `/prove` |
| review someone's pull request | `/review-pr <number>` |
| see where you are, what is done and what is left | `/devflow-help` |
| ask something, from any chat | `/devflow-help <question>` |
| set up a repo, or change how DevFlow works in it | `/setup-repo` |

Not sure? `/story`. It finds the kind of work by itself, and asks before anything large.

## Stepping in, in the middle of a story

Just write, in your own words. There is no command to learn. It first says how it understood you:

| You write | It |
| --- | --- |
| a **question**: "why 409 here?" | answers, changes nothing, goes on where it was |
| a **clarification**: "by customer I mean the company" | says which rules, cases and slices that changes, and waits for your yes |
| a **correction**: "this is wrong, it must be 409" | finds out what is wrong, shows it with a failing test, fixes it |
| a **new wish**: "can it also send an e-mail?" | asks: in this story, or its own? |
| **wait** | stops, and says what is half done |

**When?** At any stop, simply answer. While it is working, you can write at once, or leave a note from a second chat with `/devflow-help`: it is dealt with as soon as the slice ends.

## Other things you can say

| Say | It does |
| --- | --- |
| `pace: step` / `slice` / `approvals` | stops after the failing tests and after the code / after every slice / only at the two approvals |
| `why did you …` | answers with the case and rule, or admits that there is none |
| `go back to slice 2` | shows what would be undone, asks, undoes, and keeps a copy |
| `I'll do this slice myself` | waits, and checks your code like its own |
| `the requirement changed: …` | changes the page first, asks for approval again, then the code |
| `skip <check> for this story` | skips it, and says so in the proof |
| `whole suite first` | writes all tests before any code, and stops there |
| `stop` / `next` | stops at a safe place / goes on |

You may edit the code yourself at any time between slices. It notices, reads your change, and keeps it.

**Closing the laptop or the chat is safe.** Everything is in `story.md`. In a new chat: `/story <ID>`.

## Questions while it works

Open a second chat and use `/devflow-help`. It only reads. Do not run `/story` for the same story in two chats, and do not start a build in the same folder while a slice is running: they overwrite each other's results. Want to try something meanwhile? Use a second copy: `git worktree add ../<repo>-try HEAD`.

## Changing the flow

| For | How |
| --- | --- |
| this story | say it; it is written under `Decisions` |
| this repo, everyone | a line in `AGENTS.md` under `### Our way`. `/setup-repo` helps to word it |
| all repos | change DevFlow itself in its own repo, run `make test`, then `./install.sh`. Never edit the installed copy: the next install replaces it |

Lines that work in "Our way": `Pace: approvals` · `Whole test suite first` · `No SpotBugs` · `Every endpoint also needs a contract test` · `Second list for small stories too` · `Read-only questions in German`.

**Three things cannot be switched off:** only your clear yes approves · "not run" is never called a pass · nothing runs against production. Everything else that is skipped appears under `Not proven`.

## Something went wrong

| What you see | Do |
| --- | --- |
| It says "stuck" | read its four lines: what is wrong, the evidence, what it tried, your choices. Choose one, or say `I'll do this slice myself` |
| It built the wrong thing | `this is wrong: …`. If the page was wrong too, it corrects the page first |
| A test passes, but the behaviour is wrong | give the request and the answer you got. That becomes a new case with a failing test |
| It changed too much | `why did you change <File>?`, then `go back to slice …` |
| Nothing seems to happen | `/devflow-help` in another chat: "working since", and which files changed so far. In Cursor, open the running helper to see its steps |
| "Already working on slice …", but nobody is | the chat was closed in the middle. Say `continue slice …` |
| "The contract changed after the approval" | the page was edited. Look at what changed, then say `approved`, or correct it |
| "not run: the report is older" | say `run the tests again` |
| Gradle says "up to date" and does not run your test | nothing changed since it passed: add `--rerun` |
| It forgot the rules halfway | long chats lose detail. Open a new one: `/story <ID>` |
| The same mistake again | say so: `this is the second time`. It suggests a check that stops it for good |
| DevFlow itself is unclear or wrong | write down what you typed and what happened, without company code, and report it in the DevFlow repo |

## What it costs

Most tokens go to reading code and running builds, not to these files. To spend less: small stories, a fresh chat for each story, `/story test-first` or `/prove` when a whole story is too much, and "same" for all models unless you have a reason.
