# Skill map

Every skill name is a verb phrase: it says what the skill does. `orch-*` skills are shared by every flow; `tdd-*` skills belong to the TDD flow; each other flow is one skill.

## Flows

| Flow | Start | Todos (★ = gate) | Produces |
| --- | --- | --- | --- |
| TDD story | `/tdd-run-ticket PROJ-123` | p01–p18, 6 ★ (see below) | locked test cases, full suite, code slice by slice, changelog |
| TDD bug | `/tdd-fix-bug BUG-456` | b1 repro, b2 root cause, b3 fix, b4 close | regression test, minimal fix |
| Refactor | `/refactor-code <target> <goal>` | r01 goal ★, r02 recon, r03 baseline, r04 safety net, r05 net ★, r06 plan ★, steps, r90 equivalence, r91 verify ★, r95, r99 | characterization tests, one commit per named refactoring, equivalence review |
| Spike | `/spike-explore <question>` | s01 question ★, s02 prior art, s03 experiments ★, experiments, s90 findings ★, s95, s99 dispose | findings with evidence and a recommendation; code thrown away |
| PR review | `/review-pr <number>` | v01 context, v02 recon, v03 build, v04 review, v05 comments ★, v06 post ★, v95, v99 | labelled comments you approved, posted once |
| Incident | `/incident-respond <INC-id>` | i01 triage, i02 evidence, i03 mitigate ★, i04 stabilized, i05 root cause, i06 fix (via tdd-fix-bug), i07 postmortem ★, i95, i99 | timeline, mitigation record, root cause, blameless postmortem with owned actions |

## TDD story, in order

| # | Skill | Todos | Runs in | You get |
| --- | --- | --- | --- | --- |
| — | `/tdd-run-ticket PROJ-123` | start, `next`, `status` | this chat (Plan mode to build the queue) | the todo queue, then each step in turn |
| 1 | tdd-define-contract | p01 | this chat | 01-contract.md (EXPLICIT / INFERRED / UNKNOWN) |
| 2 | tdd-scan-codebase | p02 | orch-analyst | 02-recon.md |
| 3 | tdd-design-test-cases | p03–p06 ★ | this chat + orch-implementer draft + orch-analyst review | 03-test-cases.md, locked |
| 4 | tdd-plan-slices | p07 (Plan), p08 ★ | this chat | 05-plan.md: every slice, Names, Cursor todos |
| 5 | tdd-write-test-suite | preflight, scaffold, p09, p10 ★, p11 ★ | orch-verifier / orch-implementer | full test suite, 06-tc-mapping.md, RED baseline |
| 6 | tdd-implement-slice | one per slice | orch-implementer | code per slice, RESULT block |
| 7 | tdd-document-api | p12 | ask here, write in orch-implementer | Swagger docs or "deferred" |
| 8 | tdd-review-changes | p13–p15 | orch-verifier / orch-analyst | regression, traceability, hostile review |
| 9 | orch-capture-learning | every lesson checkpoint + p16 | orch-curator | tests, lint rules, standards, concepts, docs/solutions notes; process retro |
| 10 | tdd-verify-and-close | p17 ★, p18 | orch-verifier / this chat | gate results, changelog, final summary |

`/tdd-handle-change PROJ-123 <what changed>`: a requirement changed after the lock, or a locked test case looks wrong.

## Shared, any time

| Goal | Skill |
| --- | --- |
| Which flow, where am I, what next | `/orch-help` |
| Set up or re-check a repo | `/orch-setup-repo` |
| Pause, hand over, or continue in a new chat | `/orch-handoff-session <ID>` |
| What do we already know about X? | `/orch-recall-learnings <topic or module>` |
| Capture a lesson now | `/orch-capture-learning` |
| Refresh old learnings | `/orch-refresh-learnings` |

## The four subagents

| Subagent | Does | Can edit? |
| --- | --- | --- |
| orch-implementer | code and tests inside one todo's scope: TDD slices, characterization tests, refactoring steps, spike experiments, revert prep | yes, inside the scope |
| orch-verifier | builds, tests, gates, mutation, benchmarks, PR builds in a worktree | no source edits |
| orch-analyst | recon, reviews, equivalence checks, PR review passes, evidence and root cause | no (read-only) |
| orch-curator | recalls past lessons, captures new ones, refreshes the store | learnings, standards, concepts, checks; never product code |

The main chat never writes code or reads test output; it sends a short brief and shows a short RESULT.

## Skills that sound alike

- **orch-help vs a flow's start command:** help only advises; the start command moves the work.
- **tdd-fix-bug vs incident-respond:** a bug with no live impact → tdd-fix-bug. Production hurting now → incident-respond, which hands its fix to tdd-fix-bug once stable.
- **refactor-code vs a TDD story:** if any test's expected value must change, it is not a refactor.
- **spike-explore vs a TDD story:** a spike answers a question and throws its code away; a story builds what is already decided.
- **review-pr vs tdd-review-changes:** review-pr reviews someone else's PR and drafts comments; tdd-review-changes reviews your own ticket's diff inside the TDD flow.
- **orch-capture-learning vs CHANGELOG:** learnings stop a mistake repeating; the changelog says what shipped.

## What people type

| Type | Means |
| --- | --- |
| `next` | run the next todo |
| `approved` | pass the ★ gate you are at (nothing else counts as approval) |
| `proceed to <todo id>` | run that todo, if every earlier one is finished |
| `commit` | commit the last finished todo (named files, RESULT in the body) |
| `status` | where the work stands |
| `run <id> to <id>` | a batch of non-gate todos, one subagent call each; stops at the first problem |
