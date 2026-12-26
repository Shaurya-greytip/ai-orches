# Step 3: build, one slice at a time

Goal: working code, slice by slice, with a test for every behaviour. **Test the behaviour, let tools guard the shape.**

Before the first slice: `Status: build`, and `story_check.py check docs/stories/<ID> --for build` passes. Work on a branch; if the user is on the default branch, ask before you create one.

`S` is `python3 "<this skill>/scripts/slices.py"`, `D` the story folder.

**Start** each slice with `S start D <slice>`. It marks what is being worked on, lists changes made by hand and notes from another chat. Deal with those first ([../references/stepping-in.md](../references/stepping-in.md)). Then brief `devflow-builder` with the story folder, the slice, and its cases:

1. **Test first** where a mistake would be a wrong answer: rules, validation, calculations, state changes, and every bug. Write the slice's tests, run them, and see them fail **for the right reason**: a wrong value or status, not a compile error.
2. **No test first** for records, mappers, wiring and configuration. The compiler and the slice's own tests cover them.
3. **Write the least code** that makes them pass. Follow the code next to it.
4. **Fast checks**: compile, this slice's tests, Checkstyle and PMD if the build has them, then
   `python3 "<prove skill>/scripts/quality_check.py" . --base <base>`. Fix what this change added. Leave old problems alone.
5. **Save** with `S save D <slice>`. It refuses while a case has no passing test. It makes a save point to go back to (no commit) and prints the facts.

## The report, after every slice

Show what `save` printed, shortened to what matters, and add what only you know:

```text
Slice 2 of 4 is done: a manager can approve a waiting order.
Changed:  OrderService.java (+14), OrderController.java (+9), 1 new test class
Cases:    C4, C5, C6 passed. C5 failed first with 200 instead of 409.
Look at:  OrderService.java:52, the state check. This is the risky line.
Assumed:  nothing (or: … say if that is wrong)
Next:     slice 3, two managers at the same time
```

`Assumed` and `Look at` are never left out: this is where the user finds a mistake early. Then, at pace `slice`, stop and end with: `next · or just write: a question, something to clarify, or what is wrong`. The last slice does not stop: it goes on to the proof. At pace `approvals`, show the report and go on. At pace `step`, also stop when the tests are written and failing, and show each failure.

**Whole suite first** (asked for, or in "Our way"): `S start D tests`, all tests of all slices with empty methods, all failing for their own reason, `S save D tests`, show the count, stop. Then the slices as usual, without changing a test.

Each test names its case, so it can be found later: `@DisplayName("<ID> C3 exactly 10,000 is confirmed")`, or for many inputs `@ParameterizedTest(name = "<ID> C3 {0}")`. How to write them: [../../_shared/stacks/java/testing.md](../../_shared/stacks/java/testing.md).

## Stop only for a real decision

- A case turns out to be wrong, or the contract cannot be built as approved. Never bend a test to fit the code. Change the page, show what changed, and ask again: the check notices the change by itself.
- The change needs a new library, a breaking change nobody agreed to, or work outside the story.
- **Stuck:** the same problem after three tries. Stop and report it as in [../references/stepping-in.md](../references/stepping-in.md).

Something new and unrelated: write one line in `## Decisions` as a follow-up. Do not build it.

**The user corrects you:** [../references/stepping-in.md](../references/stepping-in.md), before you change anything.
