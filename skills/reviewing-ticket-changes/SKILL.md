---
name: reviewing-ticket-changes
description: TDD stage 8 (p13-regression, p14-traceability, p15-adversarial). Has subagents run regression, check requirement-to-test-to-code traceability, and do a four-pass hostile review from a fresh, read-only context. Use when test-driven-ticket hands off any of these todos.
---

# TDD Stage 8: Review the changes

**Mode: Agent.** p13 runs in **orch-verifier**; p14 and p15 in **orch-analyst**, which is read-only and starts with no knowledge of how the code was written, so it cannot quietly fix anything. One todo per turn.

Start every reply with `━━ TDD · <TICKET> · Stage 8/10 Review · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** all three results are posted and the user decided what to do with each finding.

## p13-regression (orch-verifier)

Brief for `p13-regression`. It runs new tests, affected existing tests, related integration tests and the full suite, and returns counts per group and anything broken outside the ticket. Post it. STOP.

## p14-traceability (orch-analyst)

Brief for `p14-traceability`. It returns one line per business rule (`BR → TCs → class ✓/✗`), uncovered rules and orphan tests. Append that to `06-tc-mapping.md` under "Traceability". Post the uncovered and orphan lines only. STOP.

## p15-adversarial (orch-analyst)

First a orch-curator recall (recalling-learnings) with `work:` the files and modules the diff changed; add the paths to `compound.recalled`. Then the brief for `p15-adversarial` with `base: <base branch>` and `known: <recalled paths>`. It returns Pass 1 spec compliance, Pass 2 code quality (checklist: [references/adversarial-checklist.md](references/adversarial-checklist.md)), written-rule findings (CODING_STANDARDS.md and the naming rule, changed lines only), known patterns the diff repeats, and simplification proposals, each finding on one line with severity and whether it needs the change process.

Post the findings. A finding that exposed a real defect is a lesson: write the analyst's `lesson:` draft to `<ticketDir>/lessons/` (it cannot write) and capture it per policy. A known pattern the diff repeated means that learning did not stop the repeat: say so, so the capture escalates it. Ask which findings to fix. Each accepted fix becomes an extra orch-implementer slice (`<px>-NN-fix-<slug>`, added to 05-plan.md first: test-driven-ticket "Extra slices"); a fix that changes behavior goes through handling-requirement-changes first.

With Compound Engineering enabled, `/ce-code-review` (report-only) can add a second opinion on Pass 2 and `/ce-simplify-code` on the simplifications. Locked tests and safety checks are never simplified away. STOP.
