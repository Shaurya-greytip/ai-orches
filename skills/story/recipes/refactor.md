# Refactor

Same behaviour, better structure. What callers see does not change at all; if it must, it is new behaviour.

1. **Goal.** What is hard today, and how will we see that it is better? "Cleaner" is not a goal; "a new payment type needs one new class instead of four edits" is.
2. **Pin today's behaviour.** Run the tests that exist. Where the code you will move is not covered, add tests of what it does **now**, odd results included. A rule per behaviour, cases as usual, no grid. Break the code on purpose once per rule, to know the tests hold.
3. **Plan small steps**, each a slice, each with every test passing at the end. Extract, move, rename: one at a time ([../../_shared/stacks/java/refactoring.md](../../_shared/stacks/java/refactoring.md) has the Spring traps).
4. **Approval:** show the goal, the target shape and the steps, and stop once. Then `story_check.py approve … contract`.
5. **Build** as in [build](../steps/3-build.md). Never change a test and the code it covers in the same step. A bug found on the way is pinned as it is and written down as a follow-up.
6. [Prove and hand over](../steps/4-hand-over.md). `/impact --diff` must show no changed endpoint, field, topic or table. The live answers before and after are the same.
