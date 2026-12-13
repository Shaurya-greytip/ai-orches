---
name: verifying-and-closing
description: TDD stage 10 (p17-quality-gate, p18-changelog). Has the orch-verifier subagent run the tests, the quality gate (the AGENTS.md quality-gate command, e.g. ./gradlew qualityGate when defined) and optional mutation testing, stops for review and commit, then updates the changelog and posts the final summary. Use when test-driven-ticket hands off p17 or p18.
---

# TDD Stage 10: Verify and close

**Mode: Agent.** p17 runs in **orch-verifier**; p18 in this chat.

Start every reply with `━━ TDD · <TICKET> · Stage 10/10 Verify and close · <todo id> ━━`, then `This step:` and `You get:` lines. End with the Result footer (Done, Files, Checker, Next with mode and where it runs).

**Done when:** the gate passed, the user approved the commits, and state.md says `done`. Behaviorally complete (all locked TCs GREEN) is not merge-ready until then.

## p17-quality-gate ★ (orch-verifier)

1. Brief for `p17-quality-gate`. It runs the tests, then `qualityGate` (or `build` + `check` when there is none; never substituted when it exists), then mutation testing if AGENTS.md has a command.
2. Post its results table. Surviving mutants are test gaps: adding tests for them after the lock is a MEDIUM change through handling-requirement-changes. Block on the mutation score only if AGENTS.md sets a threshold.
3. Failures: fix only with user direction, as extra orch-implementer slices; then rerun p17.
4. STOP. Do not claim done, open a PR, or commit in the same turn as the first gate run. Ask the user to review; on "approved" set `gates.p17: approved <date>`, then ask whether to commit.

## p18-changelog (this chat, always last)

1. Update CHANGELOG per project practice.
2. Run the merge-ready checklist and post the final summary from [references/final-summary.md](references/final-summary.md); report unchecked items, never hide them.
3. state.md: `stage: done`.
4. STOP — ask "Commit the changelog?". A PR only on request: the final summary is its body (with Compound Engineering enabled, `/ce-commit-push-pr` can open it).
