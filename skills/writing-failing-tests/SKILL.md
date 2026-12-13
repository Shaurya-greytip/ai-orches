---
name: writing-failing-tests
description: TDD stage 5 - preflight, scaffold todos, p09-test-suite, p10-tc-mapping, p11-red-baseline. Has subagents create structural scaffolding, write the complete test suite for every locked test case before any business code, map TCs to tests and record the RED baseline. Use when test-driven-ticket hands off any of these todos.
---

# TDD Stage 5: Write the test suite and record RED

**Mode: Agent.** Nothing is implemented in this chat: preflight and p11 run in **orch-verifier**; scaffold todos, p09 and p10 in **orch-implementer**. One todo per turn. Brief, result handling and commits: test-driven-ticket `references/subagents.md`.

Start every reply with `━━ TDD · <TICKET> · Stage 5/10 Test suite and RED · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** structural failures are 0, every locked TC maps to a test method, and the user confirmed the behavioral RED count.

| Todo | Subagent | Returns | Gate |
| --- | --- | --- | --- |
| `<px>-00-preflight` | orch-verifier | build and suite before any change; pre-existing failures | — |
| `<px>-01-…` scaffold todos | orch-implementer | structure only, names from the approved Names section | commit? |
| `p09-test-suite` (or one `<px>-NN-test-suite` per entity) | orch-implementer | tests for all locked TCs, each tagged with its TC ID, no business logic | commit? |
| `p10-tc-mapping` ★ | orch-implementer | `06-tc-mapping.md`, gaps listed | ★ review the mapping |
| `p11-red-baseline` ★ | orch-verifier | structural vs behavioral RED, per [references/red-baseline-report.md](references/red-baseline-report.md) | ★ confirm the RED count |

## p10 gate

Run the checker (it fails if any locked TC has no test method). On approval set `gates.p10: approved <date>`. Present the RESULT plus this checklist for the user to apply while skimming the tests: behavior not implementation · meaningful assertions · fails for the right reason · no needless mocks · no duplicate scenarios · negative tests check status, message and no side effect · realistic fixtures. STOP.

## p11 gate

Present the baseline. Structural failures must be 0 before any slice starts. Behaviorally GREEN TCs at baseline deserve a look: existing behavior (fine) or a test passing for the wrong reason (delegate a fix). Set `nextTodo` to the first behavior slice. STOP for the user to confirm the behavioral RED count with "approved"; then set `gates.p11: approved <date>`.
