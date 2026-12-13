# Failure analysis

When a test fails, classify it **before** changing anything.

| Class | Cause | What to do |
| --- | --- | --- |
| A | Implementation defect | Fix the implementation. |
| B | Test-code defect | Fix the test code while keeping the locked Given/When/Then exactly. Record as "test-code fix (no behavior change)" in the slice report. |
| C | Existing code defect | Document it and handle it per project practice. Do not silently fix unrelated code; ask. |
| D | Environment / setup issue | Fix the setup, or report the limitation honestly. |
| E | Requirement ambiguity | STOP and ask the user. |
| F | Requirement changed | Stop; the main chat runs handling-requirement-changes. |

Rules:

- Never weaken a test because the implementation is hard.
- If fixing a "B" would change what the test asserts, it is not B. It is E or F.
- One fix attempt per failure before reporting it, unless the cause is obvious and inside this slice's scope.
