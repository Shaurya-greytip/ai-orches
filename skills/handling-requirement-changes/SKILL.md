---
name: handling-requirement-changes
description: Handles any change to a TDD ticket's locked behavior - a requirement change from the user, or a locked test case that looks wrong - with impact analysis, size classification, approval, and a ledger entry. Use when the user types /handling-requirement-changes, says a requirement changed, or a subagent reports a locked test case as wrong.
---

# TDD: Handle a change to locked behavior

**Mode: Agent**, this chat. Test-code edits are delegated to **orch-implementer**.

Start every reply with `━━ TDD · <TICKET> · Change · <TC-CHG id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the change is approved, the contract, test cases and tests match it, the ledger entry is written, and the checker passes.

The lock stops **silent** drift. It does not block real requirement changes; they go through these steps. The agent never decides on its own that approved behavior is wrong.

## Steps

1. **Impact.** List the affected requirement IDs, TC IDs, test classes, and slices (done and still to do). Read only the TCs concerned, not the whole file.
2. **Classify** each change by category and size, per [references/change-ledger.md](references/change-ledger.md). The highest size wins.
3. **Present** before → after per TC with the classification. STOP for explicit approval.
4. **Apply** on approval: update `01-contract.md` and the affected TCs in `03-test-cases.md` (status → `LOCKED v2`, and so on). Delegate the test-code changes to orch-implementer (brief: `todo: change-<TC-CHG id>`, `answer: <the approved change>`).
5. **Record:** append the ledger entry to `04-lock-ledger.md`; update state.md `tcLock` stats (and `approvedTcCount` if TCs were added or removed). If slices are affected, set `nextTodo: p07-impl-plan` or name the slices to re-scope.
6. Run the checker and print the running lock stats.

## Not a change

A test-**code** fix that keeps the locked Given/When/Then exactly (a renamed class, a moved signature, a broken fixture) is noted in the slice RESULT as "test-code fix", not here. Unsure whether it changes behavior → treat it as a change.

Target: `postLockChanges.total = 0`, `initiatorAGENT = 0`.
