---
name: designing-test-cases
description: TDD stage 3 (p03 to p06). Decides where behavior is tested, drafts every Given/When/Then test case up front, runs the approval gate and locks the approved set. Use when test-driven-ticket hands off p03-test-strategy, p04-test-cases, p05-tc-review-gate or p06-tc-lock.
---

# TDD Stage 3: Design and lock the test cases

**Mode: Agent.** p03, p05 and p06 run in this chat; p04 drafting runs in **orch-implementer**, the p05 lens review in **orch-analyst** (briefs: test-driven-ticket `references/subagents.md`). No production or test code in this stage.

Start every reply with `━━ TDD · <TICKET> · Stage 3/10 Test cases · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the user explicitly approved the complete list, every contract rule is covered or the gap is accepted, and the set is locked.

## p03-test-strategy (this chat)

Write the "Test strategy" section of `03-test-cases.md`, following the test patterns in 02-recon.md:

```text
Unit:        pure business calculation, validation
Integration: persistence, transaction behavior
API:         request validation, response contract, HTTP status
Regression:  existing workflows affected by the change
```

Also what will **not** be tested: framework behavior, generated getters/setters, the same behavior at layers that add nothing, implementation details. Meaningful coverage, not maximum count. Update state.md (`stage: test-design`, `nextTodo: p04-test-cases`). STOP.

## p04-test-cases (orch-implementer)

Send the brief for `p04-test-cases`. The subagent drafts every test case into `03-test-cases.md` using [references/test-case-format.md](references/test-case-format.md): entities first, then per entity Happy path · Validation · Boundary · Business rule · Error · Security · Data integrity · Regression; each TC mapped to contract IDs; the API/JSON contract; a coverage table listing uncovered rules.

Post its RESULT (counts per entity and group, uncovered rules). Do not load the whole file here; tell the user to open `03-test-cases.md` to read it. STOP.

## p05-tc-review-gate ★ (this chat + orch-analyst)

1. Run the checker.
2. Send orch-analyst the brief for `p05-tc-review-gate`. It reviews 03-test-cases.md against the contract through four lenses: **coherence** (no contradictions), **testability** (every Then observable), **coverage** (every rule has a TC), **scope** (nothing the contract excludes). With Compound Engineering enabled, `/ce-doc-review` on the file can add reviewers.
3. Present: open questions (all answered or explicitly deferred), the lens findings, totals by entity, important risks, and "full list: 03-test-cases.md".
4. STOP for an explicit "approved". Anything else ("looks good", "go ahead", a question) is answered, and approval asked again. Record it in state.md `gates.p05`.

Changes requested → delegate the edit to orch-implementer (brief with `answer: <the requested changes>`), present the new totals and findings, ask again.

## p06-tc-lock ★ (this chat)

On approval:

1. Set the status line of `03-test-cases.md` to `LOCKED v1 (approvedTcCount = N)`.
2. Create `04-lock-ledger.md` from the handling-requirement-changes skill's `references/change-ledger.md`: header and empty ledger. The locked list itself stays in 03-test-cases.md (not copied).
3. state.md: `tcLock.locked: true`, `approvedTcCount: N`, `gates.p06: approved <date>`, `stage: locked`, `nextTodo: p07-impl-plan`.
4. Run the checker; print the lock stats.

After the lock, nobody adds, deletes, splits, merges, renumbers or changes a test case without handling-requirement-changes. STOP — next is p07 in **Plan** mode.
