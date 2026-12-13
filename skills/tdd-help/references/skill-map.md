# Skill map

Every skill name is a verb phrase: it says what the skill does.

## A story, in order

| # | Skill | Todos | Runs in | You get |
| --- | --- | --- | --- | --- |
| 0 | `/tdd-setup-repo` | once per repo | this chat | commands, CONCEPTS.md, naming rule, capture policy, subagents and learning-store check |
| — | `/tdd-run-ticket PROJ-123` | start, `next`, `status` | this chat (Plan mode to build the queue) | the todo queue, then each step in turn |
| 1 | tdd-define-contract | p01 | this chat | 01-contract.md (EXPLICIT / INFERRED / UNKNOWN) |
| 2 | tdd-scan-codebase | p02 | tdd-analyst | 02-recon.md |
| 3 | tdd-design-test-cases | p03–p06 ★ | this chat + tdd-implementer draft + tdd-analyst review | 03-test-cases.md, locked |
| 4 | tdd-plan-slices | p07 (Plan), p08 ★ | this chat | 05-plan.md: every slice, Names, Cursor todos |
| 5 | tdd-write-test-suite | preflight, scaffold, p09, p10 ★, p11 ★ | tdd-verifier / tdd-implementer | full test suite, 06-tc-mapping.md, RED baseline |
| 6 | tdd-implement-slice | one per slice | tdd-implementer | code per slice, RESULT block |
| 7 | tdd-document-api | p12 | ask here, write in tdd-implementer | Swagger docs or "deferred" |
| 8 | tdd-review-changes | p13–p15 | tdd-verifier / tdd-analyst | regression, traceability, hostile review |
| 9 | tdd-capture-learning | every lesson checkpoint + p16 | tdd-curator | tests, lint rules, standards, concepts, docs/solutions notes; process retro |
| 10 | tdd-verify-and-close | p17 ★, p18 | tdd-verifier / this chat | gate results, changelog, final summary |

★ = hard gate: the checker runs first and the chat stops for an explicit approval.

## Any time

| Goal | Skill |
| --- | --- |
| Where am I, which skill, what next | `/tdd-help` |
| Set up or re-check a repo | `/tdd-setup-repo` |
| Fix a bug test-first | `/tdd-fix-bug BUG-456` |
| A requirement changed, or a locked test case looks wrong | `/tdd-handle-change PROJ-123 <what changed>` |
| Pause, hand over, or continue in a new chat | `/tdd-handoff-session PROJ-123` |
| What do we already know about X? | `/tdd-recall-learnings <topic or module>` |
| Capture a lesson now | `/tdd-capture-learning` |
| Refresh old learnings | `/tdd-refresh-learnings` |

## The four subagents

| Subagent | Does | Can edit? |
| --- | --- | --- |
| tdd-implementer | writes test cases (draft), scaffolding, tests, slice code, OpenAPI, bug fixes, approved changes | yes |
| tdd-verifier | runs preflight, RED baseline, regression, quality gate, mutation | build output only (structural fixes at p11) |
| tdd-analyst | scans code, reviews test cases, traceability, hostile review, bug root cause | no (read-only) |
| tdd-curator | recalls past lessons, captures new ones (via `ce-compound` when CE is enabled), refreshes the store | learnings, standards, concepts, checks; never product code |

The main chat never writes code or reads test output; it sends a short brief and shows a short RESULT.

## Skills that sound alike

- **tdd-run-ticket vs tdd-help:** run-ticket moves the ticket forward; help only advises.
- **tdd-run-ticket vs tdd-handoff-session:** run-ticket resumes from state.md; handoff also saves decisions made in chat.
- **tdd-fix-bug vs a story:** clear expected behavior and a small fix is a bug; new behavior or a contract change is a story.
- **tdd-handle-change vs a test-code fix:** changing what a locked test asserts needs handle-change; a rename that keeps Given/When/Then does not.
- **tdd-review-changes vs tdd-verify-and-close:** review is judgement; verify is build tooling.
- **tdd-capture-learning vs CHANGELOG:** learnings stop a mistake repeating; the changelog says what shipped.
- **tdd-refresh-learnings vs `/ce-compound refresh`:** the same job on the same store; ours calls CE's when CE is enabled.
- **Our compounding vs CE alone:** CE alone captures and tidies; inside a TDD ticket nothing would read lessons back (`ce-plan` is banned). tdd-recall-learnings puts them in front of each stage and slice.

## What people type

| Type | Means |
| --- | --- |
| `next` | run the next todo |
| `proceed to <todo id>` | run that todo |
| `commit` | commit the last finished todo (named files, RESULT in the body) |
| `status` | where the ticket stands |
| `run <id> to <id>` | a batch of slices, one subagent call each; stops at the first problem |
| `change requirement: …` | starts tdd-handle-change |
