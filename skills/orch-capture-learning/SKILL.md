---
name: orch-capture-learning
description: Turns one corrected belief (a failed approach, a real defect a review caught, a wrong assumption) into the strongest form that stops it repeating - a test or lint rule, a coding standard, a CONCEPTS.md term, or a docs/solutions note - via the orch-curator subagent, right after the work that proved it. Use when a RESULT carries a lesson, at p16-learnings, or when you type /orch-capture-learning.
---

# Orchestrator: Capture a learning (every checkpoint and each flow's learnings todo)

**Mode: Agent.** The capture runs in **orch-curator**, one lesson per call. This chat only decides **that** there may be a lesson; the curator decides **whether** it qualifies and **what** holds it. Never pre-judge "the code shows it, no doc needed": that is how lessons that belong in a test get lost.

Start every reply with `━━ <Flow> · <ID> · Learnings · <lesson id or the flow's learnings todo> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** every lesson draft for the work item is captured, skipped with a reason, or reported, and the user decided about the commit.

## Where lessons come from

Subagents write a **lesson draft** the moment a belief is corrected, while the evidence is fresh, and return its path in their RESULT (`lesson:`). The draft format: [references/lesson-draft-template.md](references/lesson-draft-template.md). Drafts live in `<work folder>/lessons/` and are listed in state.md `compound.lessons`.

What counts: a test that failed for a reason nobody expected, a fix that took more than one attempt, a NEEDS_DECISION that showed the plan or contract was wrong, a review finding that exposed a real defect, a post-lock change caused by a wrong assumption. A rename, style or preference change does not count. Work that went as planned has no lesson, and that is fine.

## At the checkpoint (preferred)

When a RESULT carries `lesson:`, capture **before** the commit, so the guard ships with the change that taught it. AGENTS.md `Learning capture:` decides how:

- `offer` (default): the footer offers `capture` next to `commit`.
- `auto`: send the capture brief right away, then ask about the commit.
- `end-of-ticket`: keep the draft; the flow's learnings todo captures it (TDD p16, refactor r95, spike s95, review v95, incident i95).

## Engine

The capture always runs in **orch-curator**, so this chat stays small. Which engine it uses:

- **Compound Engineering enabled** (AGENTS.md): `engine: ce`. The curator runs the `ce-compound` skill with `mode:non-interactive` on the lesson draft. CE's engine is the stronger one: overlap finder, session-history probe, grounding validator, packs. If the skill is not available inside the subagent, the curator says so and captures with its own rules.
- **Not enabled:** `engine: own`, the curator's own condensed version of the same method.

Both write the same `docs/solutions/` schema, so you can switch any time.

## Brief (one per lesson)

```text
mode: capture
engine: ce | own
repo: <absolute repo root>
skillsDir: <absolute path of the ai-orchestrator skills folder>
lesson: <work folder>/lessons/<NN-slug>.md
```

In a review (flow: review) every capture brief carries `write: report-only`: a review never writes to the reviewer's checkout.

Post the curator's RESULT. Add the written paths to state.md `compound.captured`. A check it wrote is code: include it in the next commit and the quality gate.

## The learnings todo (sweep: TDD p16, r95, s95, v95, i95)

1. Capture every draft still in `compound.lessons` without a result, one curator call each, in order.
2. **Process lessons** (what made this work slow or error-prone for the agents, not the code): read state.md history for repeated NEEDS_DECISION, failed fix attempts, unexpected files, checker errors, post-lock changes, gate failures. Propose at most 3 changes to the environment that would have prevented them: an AGENTS.md command, a naming rule line, a CODING_STANDARDS.md condition, or an improvement to the ai-orchestrator set itself (that one goes to whoever maintains the set). Apply only what the user approves.
3. Post: drafts captured / skipped / reported, forms written (check, standard, concept, learning), process changes proposed.

STOP — ask "Commit the learnings?" (in TDD before p17, so new checks pass the gate too). A review never commits: proposed standards and checks go to the team as a ticket or a separate PR.

The schema every learning follows: [references/learning-schema.md](references/learning-schema.md). Validator: `scripts/learning_check.py`.
