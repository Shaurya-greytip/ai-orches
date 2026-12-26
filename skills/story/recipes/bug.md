# Bug

Something that should work does not. **Test first, always:** a failing test is the proof that you found it.

1. **Understand.** What was expected, what happened, since when, for whom. Write story.md with `Kind: bug`. The story table holds the report; the rule is the behaviour that should have been. If nobody agrees on what is right, it is new behaviour, not a bug.
2. **Failing test.** `devflow-builder` writes the smallest test that shows the reported symptom, at the lowest level that shows it, named `<ID> C1 …`. It must fail with the **reported** wrong value or status. Cannot reproduce it → say what you tried and which facts you need. Do not guess a fix.
3. **Cause.** `devflow-planner` traces from input to symptom. Every step has a `file:line`; "somehow" is a gap. Which commit brought it in, and why did no test notice?
4. **Same mistake elsewhere?** Search for the same pattern. Each hit is a new case, or a follow-up.
5. **Neighbours.** Add cases just around the bug: the limit on both sides, null, the second call. The full grid is not needed.
6. **Fix** the cause with the smallest change. Not the symptom, and no clean-up on the way. The slice is done when the failing test passes and nothing else fails.
7. [Prove and hand over](../steps/4-hand-over.md). The deliberate break is simple here: undo the fix, and the new test must fail.

**Approval:** write `Contract approved: not needed: bug, the right behaviour is <known from …>` and carry on. If the fix changes what callers see, run `/impact`, and stop for approval as in [agree](../steps/2-agree.md).

Wrong data already saved by the bug? Say how many rows and how to repair them. The user decides and runs it.
