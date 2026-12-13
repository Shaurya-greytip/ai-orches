---
name: safe-refactoring
description: Restructures code without changing what it does - agrees the goal and the invariants, pins current behavior with characterization tests, plans small named refactoring steps, runs each in a subagent with every test GREEN, then reviews the diff for equivalence. Use when you type /safe-refactoring, or ask to refactor, restructure, extract, split, rename across modules, untangle or clean up code while keeping its behavior.
---

# Refactor: change the structure, keep the behavior

This chat is the orchestrator: it follows [../_shared/references/flow-engine.md](../_shared/references/flow-engine.md) (queue, gates, reply format, resume, commits) and delegates per [../_shared/references/subagents.md](../_shared/references/subagents.md). The subagents' instructions for each todo: [references/roles.md](references/roles.md). Artifact formats: [references/artifacts.md](references/artifacts.md).

**Mode: Agent** for every step.

## The idea

A refactor is safe when three things hold: a test net that would notice any change in behavior exists **before** the first edit, every step is small enough to undo, and the net is GREEN after every step with no test changed. If any step needs a test's expected value to change, it is not a refactor: that change goes to `/test-driven-ticket` or `/fixing-bugs-test-first`, and this flow continues without it.

**Use another flow when:** the behavior must change too (a TDD story, with this refactor as a preparatory ticket), the code is not understood well enough to say what "same behavior" means (`/time-boxed-spike` first), or a bug is found on the way (note it, finish or pause the refactor, then `/fixing-bugs-test-first`).

## Start (`/safe-refactoring <target> [goal]`)

Already started (`docs/refactor/<ID>/state.md` exists, or the user says `next` or `status`)? Resume per the flow engine instead. Otherwise:

1. Agree an `<ID>` (the ticket, or a slug like `RF-billing-split`) and a `prefix` (e.g. `bil`).
2. Create the work folder `docs/refactor/<ID>/` (or `local-docs/refactor/<ID>/` when AGENTS.md keeps refactor local) and `state.md` from [../_shared/references/state-template.md](../_shared/references/state-template.md): `flow: refactor`, `repo:` the absolute git root, the Queue below, and these `flowData` fields:

   ```yaml
   flowData:
     target: <paths or modules>
     invariants: see 01-goal.md
     netTests: 0           # tests in the safety net (existing + characterization)
     netGreen: 0           # of those, GREEN now
     caught: 0/0           # sabotage check: pinned behaviors whose break the net caught
     steps: 0/0            # refactoring steps done / planned
     behaviorChanges: 0    # must stay 0
     baselineBenchmark: none
     base: none            # HEAD sha before the first edit, set at r03
     preexisting: none     # tests already failing at r03, outside the net
   ```

3. Fixed Queue (★ = gate). Refactoring steps are added at r06:

   | # | Todo | Gate | Runs in | Status |
   | --- | --- | --- | --- | --- |
   | 1 | r01-goal | ★ | this chat | pending |
   | 2 | r02-recon | | orch-analyst + orch-curator | pending |
   | 3 | r03-baseline | | orch-verifier | pending |
   | 4 | r04-safety-net | | orch-implementer | pending |
   | 5 | r05-net-gate | ★ | this chat | pending |
   | 6 | r06-plan | ★ | this chat | pending |
   | 7 | r90-equivalence | | orch-analyst | pending |
   | 8 | r91-verify | ★ | orch-verifier | pending |
   | 9 | r95-learnings | | orch-curator | pending |
   | 10 | r99-close | | this chat | pending |

   Stages (set `stage:` to the stage of `nextTodo`): r01 `goal` · r02 `recon` · r03–r05 `safety-net` · r06 `planning` · steps `refactoring` · r90–r91 `review` · r95, r99 `learnings` · all finished `done`.

4. Run r01.

## Todos

**r01-goal ★ (this chat).** First `git status --porcelain`: the working tree must be clean (commit or stash the user's work first, with their yes) and the refactor runs on its own branch (`refactor/<ID>`; create it). Every later undo depends on this. Then ask, and write `01-goal.md`: why (the pain, in one paragraph with an example), the target (files or modules), the end state in one sentence ("PricingService split into QuoteCalculator and DiscountPolicy; controllers untouched"), **invariants** (what must not change: public API and wire formats, persisted data, events and messages, error types and codes, log lines others parse, performance budget if any), non-goals, and done-when. Stop for "approved".

**r02-recon (orch-analyst + orch-curator recall, in parallel).** Brief the analyst with `todo: r02-recon`; brief the curator with `mode: recall` and `work:` the goal, target modules and the kind of refactoring. Write `02-recon.md` from both: the map (callers, dependencies, entry points, hidden couplings), current test coverage of the target, seams, risk hotspots, and relevant learnings (`compound.recalled`). Stop.

**r03-baseline (orch-verifier).** Record `flowData.base` (HEAD sha). Compile and run the suites that cover the target, plus coverage and a benchmark if AGENTS.md has them and an invariant needs them. Pre-existing failures go to `flowData.preexisting` and stay out of `netTests` and `netGreen`, so the net counts only tests that pass today. Write the Baseline section of `03-safety-net.md`. Stop. A RED suite that the user will not fix first → `blocked`: a refactor needs a GREEN start.

**r04-safety-net (orch-implementer).** Characterization tests for every behavior in the target that recon marked uncovered or weakly covered: they pin what the code **does today**, oddities included (a pinned bug is noted, not fixed). Then the sabotage check: break each pinned behavior temporarily and confirm a net test fails, then restore. Write the Net section of `03-safety-net.md` from the RESULT. Stop.

**r05-net-gate ★ (this chat).** Show the net: behaviors pinned, tests (existing and new), `caught x/y`, behaviors left unpinned and why. Unpinned behavior the invariants cover → set r04 back to `pending` and run it again with `answer:` naming the gaps. Stop for "approved". The net is now locked: no later step may change its expected values.

**r06-plan ★ (this chat).** Write `04-plan.md`: an ordered list of steps, each one named refactoring from the catalogue in [references/artifacts.md](references/artifacts.md) (Extract Function, Move Function, Introduce Parameter Object, Branch by Abstraction…), its files, expected file count, and how it keeps the build GREEN. Each step leaves the code compiling and the net GREEN, and is one commit. Large moves use expand → migrate → contract (old and new side by side, callers moved, old removed last), never a big-bang rewrite. Add one Queue row per step (`<prefix>-NN-<slug>`, runs in orch-implementer) between r06 and r90, set `flowData.steps: 0/N`. Stop for "approved".

**Steps `<prefix>-NN-<slug>` (orch-implementer, one per turn).** Brief with `todo:` the step id. It applies that refactoring only, runs the net and the scoped suites, and reports. On DONE: post the RESULT, update `netGreen` from it, ask `commit` / `next`. On `BLOCKED` with `behavior change:` or a RED net → the step is `blocked`: show it and offer **revert the step** (the implementer restores only that step's files to the last commit), **re-plan** (r06 again) or **split out** the behavior change to a TDD ticket. Never resume the implementer to "fix" it, and never "fix" the net. Every step is committed before the next one (`commit` is asked after each). Batches only as `run <id> to <id>, commit each`: each step is committed as it finishes.

**r90-equivalence (orch-analyst).** Brief with `base:` the `flowData.base` sha. It reads the whole diff against the invariants and returns anything that could change observable behavior. Write `05-review.md` "Equivalence". A real finding → a new step to undo or correct it, inserted before r90, and r90 set back to `pending` so it reviews again after the step; or a split-out ticket. Stop.

**r91-verify ★ (orch-verifier).** Full suite, quality gate, mutation and benchmark if configured; compare with the baseline. Write `05-review.md` "Verify". Stop for "approved".

**r95-learnings (orch-curator).** `/capturing-learnings` sweep of `compound.lessons`, plus a process retro: what made a step fail or need re-planning. Stop.

**r99-close (this chat).** Write `06-summary.md` (end state vs goal, steps and commits, net numbers, baseline vs after, compound ledger). Ask what happens to the characterization tests: **keep** (default: they stay as regression tests, renamed to say what they protect), **replace later** (a ticket to turn them into specification tests), or **delete** only the ones that pinned accidental behavior nobody relies on, with the user's yes per test: add a row `<prefix>-NN-drop-pins` (orch-implementer, roles.md) before r99 and run it. Set `stage: done`.
