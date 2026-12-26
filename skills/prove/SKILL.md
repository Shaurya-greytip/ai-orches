---
name: prove
description: Proves that the code on this branch really works, including code you wrote by hand. Runs the full tests, Checkstyle, PMD, SpotBugs and JaCoCo and judges only what this change added, sends real requests to the running Spring Boot service, breaks the code on purpose to see whether the tests notice, and checks who else is affected. Use when you type /prove, or ask whether a change is ready, whether the tests cover the story or the edge cases, or to check your work before a commit or pull request.
---

# Prove: evidence, not opinions

**Mode: Agent.** `P` is this skill's folder. Commands and the default branch come from `## DevFlow` in `AGENTS.md`; without it, read the build file. `devflow-checker` runs everything here; this chat reads the results.

**What is proved?** With a story (`docs/stories/<ID>/story.md` for this branch): that story. Without one: ask for the story or goal in one line. The user has none → prove the diff only, and say that nobody can tell whether it is what was asked for.

## 1. All the checks

1. Run the full test suite and every quality tool the build has, with XML reports ([../_shared/stacks/java/quality.md](../_shared/stacks/java/quality.md)). Keep going after a failure, so all results are seen at once.
2. `python3 "$P/scripts/quality_check.py" . --base <base>`

Fix what this change added. List old problems by count only. A new suppression, a disabled test or a loosened gate is the **user's** decision: show it with the reason it was added. "Not run" is not a pass: run it, or say why it cannot run.

## 2. Do the tests satisfy the story?

```bash
python3 "$P/scripts/coverage_check.py" . --base <base> --story docs/stories/<ID>
```

- **A case without a passing test** → write the test, or the case was wrong: ask.
- **A changed line no test runs** → a missing case, or code nobody asked for. Decide which, and add the case or remove the code. Plain wiring may stay: say so.
- **A condition tested in only some directions** → usually the missing edge case.

Without a story: leave out `--story`. Then list the rules you can read from the diff, go through [the edge-case grid](../story/references/edge-cases-api.md), and show the boxes no test covers.

## 3. Would the tests notice a mistake?

For each rule, choose one small and realistic mistake: `>` for `>=`, a check removed, two values swapped, a wrong status code, a missing save. For a limit, always the one that moves it by one. Write them to a temporary JSON file outside the repo and run:

```bash
python3 "$P/scripts/break_check.py" . --breaks <file.json> --test "<command for the tests of this change>"
```

It works in a temporary copy, never in the checkout. **Not caught** → the test is worth nothing for that rule: make it stricter, then try again. "Not a fair test" → the broken code did not build: choose another mistake. Cannot be broken in a useful way → `not possible: reason`.

## 4. Run the real thing

Start the service and call it as a client would: [../_shared/stacks/java/live-api.md](../_shared/stacks/java/live-api.md). At least the main path, one refusal, and each risky case that the tests replaced with a mock. Look at the answer **and** at what was saved or sent.

It cannot start here → try the closest thing that does (one test with the whole application and a real database engine), and put the gap in `Not proven`.

## 5. Who else?

`/impact` with `--diff` ([../impact/SKILL.md](../impact/SKILL.md)). Every breaking row needs a plan or the user's yes. If `oasdiff` is installed and the service has an API document for both versions, run `oasdiff breaking <old> <new>` as well. Do not install it.

## 6. A fresh pair of eyes

`devflow-reviewer` reads the diff, the story and the results, without this chat's opinion. A finding counts as a problem when a failing test or a real output shows it. Otherwise it is a question.

## 7. The proof

With a story: copy [../story/templates/proof.md](../story/templates/proof.md) to the story folder, fill it from the results above, and then write the first table with `coverage_check.py … --story docs/stories/<ID> --write`. Without one: show the same parts in the chat, and write no file.

Answer in this order:

1. **Ready, or not ready** and the one reason that matters most.
2. The table: story → rule → cases → test → deliberate break.
3. The checks, each with its word. Problems this change added.
4. What the real run showed, with the actual answer.
5. **Not proven:** everything skipped, mocked or assumed. No proof covers every case: say what is left.

Fixing something changes the code, and every earlier result is then old: run the affected parts again before you say ready.
