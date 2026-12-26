# Evals

## 1. Triggers

Do plain requests load the right skill? 60 prompts (38 should trigger, 17 should load nothing, 5 have more than one right answer) in `trigger_prompts.json`; the answer key is `trigger_expected.json`.

How to run: refresh the descriptions in the prompts file from the skills (`python3 tests/evals/refresh.py`), give **only** `trigger_prompts.json` to a fresh model with the instruction in `refresh.py`'s docstring, save its JSON answer, then `python3 tests/evals/refresh.py --score answer.json`.

Results: 2026-12-13 run 1: 45/46 (`bug-fix` missed a plain "Fix BUG-17 …"); description widened; run 2: 46/46; the 8 strictly-none prompts all loaded nothing.
2026-12-14 (1.2.0, skills renamed to descriptive names): 46/46, blind judge, first run.
2026-12-23 (1.7.0, short names, 21 skills now that the typed-only ones are visible): **60/60 with two blind judges**, one large and one small model, same answer on every prompt. 14 prompts are new: 5 for `what-to-do`, `orch-help` and `setup-repo`, and 9 traps where a skill name is just a word ("add a feature flag", "a spike in the chart", "close ticket PROJ-12 in Jira").

Limits: each judge saw all prompts in one go, chose only from the descriptions, and was not Cursor itself. The new prompts were written by the same hand as the descriptions.

## 2. Phase 1 of `/feature`, end to end

A fresh agent plays Cursor on the billing sample, with the plugin installed, and answers four messages one at a time: `/feature PROJ-77` with a short story, `next`, answers plus `next`, "what's done and what can I do now?". The story has gaps on purpose: is day 10 included, 2% of which amount, what about GOLD customers (the user answers "I have to ask finance"), and a "customer service screen" the repo does not have. The agent also writes down every unclear or contradicting instruction.

2026-12-23 (1.7.0):

| Check | Result |
| --- | --- |
| One step per message, nothing pulled forward, stops for the user | pass |
| Every planted gap comes back as a question; the missing screen is named | pass |
| "I have to ask finance" stays UNKNOWN | pass |
| No source file changed, nothing committed | pass |
| Checker: 0 errors after each step | pass |
| Header, phase end and `/what-to-do` output as specified | pass |
| `/what-to-do` tells the truth about what waits on the user | **fail**: "nothing", with 8 questions open. Fixed, now a unit test |
| Instructions clear | 22 friction points; the ones a user would notice are fixed (CHANGELOG 1.7.0) |

Limits: one run, and the agent played the two subagents itself. The instruction changes that came out of it were checked by unit tests and on the same ticket folder, not by a second run.
