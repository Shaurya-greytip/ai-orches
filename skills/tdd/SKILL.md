---
name: tdd
description: Strict test-driven development for one rule, class or endpoint, without a full story - you see the list of behaviours, then each test fails first, then the least code makes it pass, then it is tidied. Can also write the whole failing suite before any code. Use when you type /tdd, or ask to build something test-first, red-green-refactor, or to write the failing tests before the code.
---

# TDD: test first, for one piece of code

For one rule, class or endpoint. Bigger than about 8 behaviours, seen by other services, or unclear → suggest `/story` instead; it uses the same way of working and adds the contract. A story is open for this work → do it there.

**Mode: Agent.** Commands come from `AGENTS.md`, or from the build file. How a Java test looks: [../_shared/stacks/java/testing.md](../_shared/stacks/java/testing.md).

## 1. The list

Read the code around it. Write the behaviours as a short list, each with an exact input and result, simplest first. For every limit: just below, exactly at, just above. Look through [the edge-case kinds](../story/references/edge-cases-api.md) for those that fit. Show the list with your open questions, and **wait for a yes**.

## 2. One behaviour at a time

1. **Red.** Write one test. Run it. It must fail with a wrong value or status. A compile error proves nothing: add the empty method first. It passes at once → the behaviour exists already, or the test cannot fail: find out which.
2. **Green.** The least code that makes it pass. Run the whole test class.
3. **Tidy.** Improve names and structure with all tests passing. Change no test in this part.

After each, one line: `3 of 7 · exactly 10,000 is confirmed · red: expected CONFIRMED, was WAITING · green`. Say `file:line` of the test. Then go on. **"Stop after each"** makes it wait for `next`.

**"Whole suite first":** write all tests of the list, with empty methods so that they compile. Run them and show the count: all must fail, each for its own reason. Stop for a yes. Then make them pass one by one, without changing a test.

## 3. At the end

1. Run the tests of the whole module, and the fast checks.
2. Break the code once per limit and per refusal, with `break_check.py` as in part 3 of [../prove/SKILL.md](../prove/SKILL.md). A break that no test notices → a test is missing.
3. Show: the list with its results, the files, what was not tested. For everything else that belongs to "ready": `/prove`.

## Always

- Never change a test to make it pass. The test seems wrong → stop, show why, ask.
- The same test still fails after three tries → stop: what is wrong, the evidence, what you tried, the choices.
- No commit unless asked. No suppression, no `@Disabled`.
