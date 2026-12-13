---
name: planning-slices
description: TDD stages p07-impl-plan and p08-plan-review-gate. After the test lock, writes the dependency-ordered slice plan up front (every slice, its files, its expected GREEN tests), the Names section, and the Cursor plan todos, then runs the plan approval gate. Use when test-driven-ticket hands off p07 or p08.
---

# TDD Stage: Implementation Plan (p07, p08)

**Mode: Plan** for p07 (refine the Cursor plan, then save it as 05-plan.md), **Agent** for p08. This chat; nothing is implemented here.

Start every reply with `━━ TDD · <TICKET> · Stage 4/10 Slice plan · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the checker passes (table equals todos, every locked TC in exactly one slice) and the user approved the plan.
**With Compound Engineering (optional):** at p08, `/ce-doc-review` on 05-plan.md. Never `ce-plan`.

Goal: decide the whole route up front. The locked tests define **what** must become GREEN; this plan defines **the order and the slices** that get there. It is a separate artifact with its own review gate.

## Inputs

- `state.md` (expects `tcLock.locked: true`)
- `02-recon.md`, `03-test-cases.md` (locked), `04-lock-ledger.md`

Output: `05-plan.md`, and the refined Cursor plan todos.

---

## p07-impl-plan

1. **Slices.** Write a dependency-aware sequence of small slices. Never a single "implement feature" step. The order follows the repository's architecture; a typical shape is:

   ```text
   00 preflight → 01 constants/enums → model → DTOs → repository interface
   → repository implementation → [p09 test suite → p10 TC mapping → p11 RED]
   → validator → core calculation → service create → service update
   → service delete → controller mappings → security → integration → regression
   ```

   Scaffold slices (structure only, before RED) and behavior slices (after RED) are separate todos.

2. **Each slice** uses the fields in [references/slice-todo-format.md](references/slice-todo-format.md): scope, files, purpose, dependencies, expected GREEN, intentionally still RED, out of scope, risk.

3. **Known traps.** Give each slice a `Known traps:` line: the paths from 02-recon "Relevant learnings" that apply to its modules (or `none`). For a slice touching a module p02 did not cover, write `Known traps: recall pending`; Plan mode cannot start subagents, so p08 runs that recall (recalling-learnings) in Agent mode and fills the line before presenting. The implementer reads exactly these files and nothing else from the store.

4. **Every locked TC** appears in the "Expected GREEN" list of exactly one behavior slice. List any TC that has no slice and fix it before presenting.

5. **Names.** Write the Names section (format in the reference): every new class, DTO, record, enum, method, endpoint and exception the scaffolding will create, checked against recon's naming conventions and `CONCEPTS.md`. Scaffolding uses exactly these names, so they are effectively fixed once p08 is approved.

6. **Cursor todos.** Refine the YAML todo queue so it matches the slice table exactly: same ids, same order. Follow the rules in the test-driven-ticket skill's `references/todo-queue.md` (one stop per todo, at least ~15 todos, every `content` ends with `STOP — ask approval before <next-id>`). Run its self-check.

7. In **Plan** mode you can only edit the plan itself. Save the refined plan to the repo as `<tdd-docs>/<TICKET>/05-plan.md` (Cursor's save-plan-to-workspace option), with the YAML `todos:` block included. If you are in Agent mode instead, write 05-plan.md directly.
8. State.md is updated at p08 (Agent mode): `stage: planning`, `nextTodo: p08-plan-review-gate`.

STOP — tell the user: "Review the plan, then switch to **Agent** mode (Shift+Tab) and reply `next` for p08-plan-review-gate. Do not click Build to run all todos."

---

## p08-plan-review-gate

Mode: **Agent**. First record p07 in state.md if it was done in Plan mode, run any `recall pending` recalls and fill those `Known traps:` lines, then run the checker; fix any ERROR before presenting.

Before presenting, review the plan through four lenses and list what you find:
**coherence** (order and dependencies make sense) · **feasibility** (each slice fits one turn, files exist or are in the Names section) · **coverage** (every locked TC in exactly one slice) · **scope** (nothing outside the contract). If Compound Engineering is enabled, `/ce-doc-review <tdd-docs>/<TICKET>/05-plan.md` can add reviewers; present its findings here, apply nothing without approval.

Present the complete plan for review:

- architecture and slice order
- file scope per slice
- dependencies
- expected test progression (cumulative GREEN after each behavior slice, out of N)
- the Names section
- risky decisions and scope boundaries

STOP. Wait for explicit approval. Do not start scaffolding or tests until the plan is approved.

If the user changes names or slices, update `05-plan.md` and the YAML todos together, present again, STOP.

On approval: update state.md (`gates.p08: approved <date>`, `nextTodo: <px>-00-preflight`, `stage: scaffolding`) and hand off to writing-failing-tests.
