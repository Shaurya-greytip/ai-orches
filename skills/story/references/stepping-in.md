# When the user steps in, or you are stuck

`S` is `python3 "<this skill>/scripts/slices.py"`, `D` the story folder.

## Someone writes in the middle of the work

Say in one line how you understood it, before you do anything. Two readings are possible → ask one short question; do not choose silently.

| It is | Example | Do |
| --- | --- | --- |
| **a question** | "why 409 here?" | answer it with evidence. Change nothing. Then: "Going on with slice 2, case C5." |
| **a clarification** | "by customer I mean the company, not the person" | below |
| **a correction** | "that's wrong, it must be 409" | "This is wrong", below |
| **a new wish** | "can it also send an e-mail?" | not part of what was agreed. Offer: into this story (new cases, approval), or a story of its own (my suggestion, if it is useful alone) |
| **stop** | "wait", "hold on" | stop at once. Say what is half done and whether the code compiles. Do nothing until they say so |

If a helper is running, let it finish its current action or stop it, and look at what it left before you go on. Never throw away a message because work was going on.

## A clarification

1. **Which part of the page is it about?** Find the case, rule, sentence or question, then see what it reaches:
   `S touches D "R2 C4"`. Look also at what the words themselves change: a term used in several rules reaches all of them.
2. **Say it back, with its effect, before you change anything:**

   ```text
   Understood: "customer" is the company, not the person who orders.
   That changes:  R2, and case C4 (limit per company, was per person)
   Built already: slice 1 must be opened again. Slice 2 is not reached.
   The page:      R2 old → new: … 
   Go on like this?
   ```

3. **It only explains, and changes no rule, case or contract** → write one line under `## Decisions`, say "nothing built changes", and go on. No approval needed.
4. **It changes the page** → after the yes, change rule, cases and grid, confirm the assumption it settles, and run `story_check.py approve D contract`: the yes was given for exactly this old → new.
5. **Then the work:** a slice that was built is opened again with `S start D <slice>`: test first with the new expectation, see it fail, then the code. A slice not built yet is simply built the new way.
6. Say where the work goes on.

Unclear while **you** build? The same way round: do not guess. Ask one question, with the two readings, an example value for each, and your suggestion. The rest of the slice that does not depend on it may go on.

## Stuck

Three tries failed, a case contradicts the code, or something is missing that you cannot get. Stop. Write `- Stuck: <one line>` at the top of `story.md`, and say exactly this:

```text
Stuck in slice 2, case C4.
What is wrong:  the order is saved although payment-service answers 503
Evidence:       OrderServiceTest.java:88, expected 0 rows, was 1
What I tried:   1) … 2) … 3) …
You can choose: a) … (my suggestion, because …)  b) …  c) you do this slice yourself
```

Leave the code as it is, so it can be looked at, and give the command from `S debug D C4`. Remove the `Stuck` line when it is solved. **Never** hide it: no weaker test, no "mostly works", no quiet change of the case.

## "This is wrong"

Do not patch at once. Find out **what** is wrong:

| Wrong is | You can see it because | Then |
| --- | --- | --- |
| **the code** | the case says what the user expects, the code does something else | why did the test not notice? Make a failing test first, then fix |
| **the case or rule** | code and case agree, the user expects something else | correct the page, show old → new, get the approval again, then the test, then the code |
| **something nobody wrote down** | no case mentions it | a new case (and rule, marked with the user's words), approval, then as a new slice |
| **the user's expectation** | the story or an approved answer says otherwise | show the sentence, politely, and ask which one counts |

Then look around: which other case or slice used the same wrong idea? Run every case of the changed files again, not only the new one. Write one line in `## Decisions`: what was wrong, why it was not noticed. The second time for the same kind of mistake: [../../_shared/references/lesson-to-check.md](../../_shared/references/lesson-to-check.md).

## "Why did you do this?"

`S why D File.java:42`. Read the line and the case, and answer with the case and the rule. No case needs it → say "nobody asked for it" and offer to remove it. Never invent a reason afterwards.

## "Go back"

`S back D <slice>` shows what would be undone, edits by hand included. Show it, ask, and only after a yes add `--yes`. The undone work is kept; say where. Commits stay: if slices were committed, say so, and let the user decide about them.

## "I'll do it myself"

`S start D <slice>` if it is not started. Write `yours` as its status, and `Next: your code for slice 2`. Tell the user the cases, where the code belongs, and the names the tests need (`<ID> C4 …`). Then wait, and touch nothing.

"It's ready" → read their change, run the slice's cases and the fast checks, and say what you found as you would in a review: findings with evidence, no rewriting. Then `S save D <slice>`.

## Changes by hand

`S start` lists files that changed since the last save point. Read them before you write. They are the user's: build on them. They break a case → show it and ask. Never put your version back.

## A second chat is on the same story

`S start` says "already working". Ask the user whether another chat is building. It was closed in the middle → look at what is there, `S start` the **same** slice again, and finish it. Otherwise stop here; this chat may only answer questions, as in `/devflow-help`.

## "Do it differently"

For this story: do it, and write it under `## Decisions`. For this repo: offer a line under `### Our way` in `AGENTS.md`. Three things stay: only a clear yes approves, "not run" is never a pass, nothing runs against production. What is skipped goes to `Not proven`.
