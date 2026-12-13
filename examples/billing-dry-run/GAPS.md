# Dry-run gap log

| # | Flow · step | Gap | Fix |
| --- | --- | --- | --- |
| 1 | setup · doctor | `gh` found but origin is not GitHub; setup step 6 would write `PR tool: gh`, reviewing-pull-requests would then fail on `gh pr view` | doctor checks origin URL; setup writes `gh` only for a GitHub origin with `gh auth status` OK |
| 2 | setup · doctor | entity detection only sees JPA `@Entity`; records/enums-based domains get no CONCEPTS seed | also list records and enums in the main package as candidate nouns |
| 3 | tdd · start | `<tdd-docs>` is used by test-driven-ticket, define-contract, fix-bug and the brief, but nothing defines it any more (the old AGENTS.md line was replaced) | define it in test-driven-ticket: `docs/tdd`, or `local-docs/tdd` when AGENTS.md says work folders are not committed |
| 4 | tdd · p05 | gate accepts `Looks good`, `Go ahead`, `Proceed`; every other doc (flow-engine, skill-map, team guide) says only an explicit "approved" passes | one rule for every gate: "approved" (or "yes, approved"); anything else is answered and asked again |
| 5 | all · rule | guardrails rule only matches `docs/<flow>/<ID>/state.md`; with local work folders (`local-docs/`) it never applies | rule says `docs/` or `local-docs/` |
| 6 | tdd · p11 | red-baseline-report does not say how a scaffold shell's `UnsupportedOperationException` counts; verifiers can call it structural and block the gate | state it: thrown by a scaffold shell → behavioral RED (not implemented yet); structural = does not compile, load or set up |
| 7 | tdd · slice | RESULT shows "expected +5, got +6" (a later slice's TC went GREEN early) and no skill says what that means or what to do | implement-slice: name the extra TCs; if they belong to a later slice, note it in that slice's block (its expected count shrinks) and go on; a TC no slice should have touched → orch-analyst checks it passes for the right reason |
| 8 | refactor · r90 | a finding adds a step "before r90" while r90 is done → checker error (confirmed in the run; also review #25) | r90 goes back to `pending` and reviews again after the step |
| 9 | incident · i01 | `git log --merges` found nothing in a squash/linear repo; the real suspect (BILL-88) only shows without it (confirmed; review #30) | `git fetch` first, `git log --first-parent <default>` over the window, cross-check the deploy list |
| 10 | review · v03 | the PR's own build and tests ran on the reviewer's machine with no consent step (confirmed; review #2) | before v03: show author, fork or not, and ask to run PR code; default quick for external authors |
| 11 | spike · s99 | experiment code is usually uncommitted: `git worktree remove` refuses without `--force`, and "archive" as written would tag a branch tip without the code | archive: commit the worktree's files on spike/<ID> first, then tag; delete: show `git -C <worktree> status`, and `--force` only after the user confirms the code can go |
