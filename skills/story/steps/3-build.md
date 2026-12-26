# Step 3: build, one slice at a time

Goal: working code, slice by slice, with a test for every behaviour. **Test the behaviour, let tools guard the shape.**

Before the first slice: `Status: build`, and `story_check.py check docs/stories/<ID> --for build` passes. Work on a branch; if the user is on the default branch, ask before you create one.

For each slice, brief `devflow-builder` with the story folder, the slice, and its cases:

1. **Test first** where a mistake would be a wrong answer: rules, validation, calculations, state changes, and every bug. Write the slice's tests, run them, and see them fail **for the right reason**: a wrong value or status, not a compile error.
2. **No test first** for records, mappers, wiring and configuration. The compiler and the slice's own tests cover them.
3. **Write the least code** that makes them pass. Follow the code next to it.
4. **Fast checks**: compile, this slice's tests, Checkstyle and PMD if the build has them, then
   `python3 "<prove skill>/scripts/quality_check.py" . --base <base>`. Fix what this change added. Leave old problems alone.
5. Mark the slice `done` in `story.md`, update `Next`, tell the user in one or two lines, and **go on to the next slice**.

Each test names its case, so it can be found later: `@DisplayName("<ID> C3 exactly 10,000 is confirmed")`, or for many inputs `@ParameterizedTest(name = "<ID> C3 {0}")`. How to write them: [../../_shared/stacks/java/testing.md](../../_shared/stacks/java/testing.md).

## Stop only for a real decision

- A case turns out to be wrong, or the contract cannot be built as approved. Never bend a test to fit the code. Change the page, show what changed, and ask again: the check notices the change by itself.
- The change needs a new library, a breaking change nobody agreed to, or work outside the story.
- The same slice failed three times. Say what you tried and what you think is wrong.

Something new and unrelated: write one line in `## Decisions` as a follow-up. Do not build it.

**The user corrects you.** Fix it, and note it in `## Decisions`. The second time for the same kind of mistake, follow [../../_shared/references/lesson-to-check.md](../../_shared/references/lesson-to-check.md).
