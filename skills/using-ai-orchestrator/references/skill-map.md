# Skill map

Skill names describe the practice, in plain words and with no prefix (the superpowers convention): flows start with what they are (`test-driven-ticket`, `safe-refactoring`), steps and shared skills with what they do (`designing-test-cases`, `capturing-learnings`). Each flow other than TDD is one skill. The four subagents keep the `orch-` prefix because Cursor lists every installed agent in one place.

## Flows

| Flow | Start | Todos (★ = gate) | Produces |
| --- | --- | --- | --- |
| TDD story | `/test-driven-ticket PROJ-123` | p01–p18, 6 ★ (see below) | locked test cases, full suite, code slice by slice, changelog |
| TDD bug | `/fixing-bugs-test-first BUG-456` | b1 repro, b2 root cause, b3 fix, b4 close | regression test, minimal fix |
| Refactor | `/safe-refactoring <target> <goal>` | r01 goal ★, r02 recon, r03 baseline, r04 safety net, r05 net ★, r06 plan ★, steps, r90 equivalence, r91 verify ★, r95, r99 | characterization tests, one commit per named refactoring, equivalence review |
| Spike | `/time-boxed-spike <question>` | s01 question ★, s02 prior art, s03 experiments ★, experiments, s90 findings ★, s95, s99 dispose | findings with evidence and a recommendation; code thrown away |
| PR review | `/reviewing-pull-requests <number>` | v01 context, v02 recon, v03 build, v04 review, v05 comments ★, v06 post ★, v95, v99 | labelled comments you approved, posted once |
| Incident | `/incident-response <INC-id>` | i01 triage, i02 evidence, i03 mitigate ★, i04 stabilized, i05 root cause, i06 fix (via fixing-bugs-test-first), i07 postmortem ★, i95, i99 | timeline, mitigation record, root cause, blameless postmortem with owned actions |

## TDD story, in order

| # | Skill | Todos | Runs in | You get |
| --- | --- | --- | --- | --- |
| — | `/test-driven-ticket PROJ-123` | start, `next`, `status` | this chat (Plan mode to build the queue) | the todo queue, then each step in turn |
| 1 | defining-the-contract | p01 | this chat | 01-contract.md (EXPLICIT / INFERRED / UNKNOWN) |
| 2 | scanning-the-codebase | p02 | orch-analyst | 02-recon.md |
| 3 | designing-test-cases | p03–p06 ★ | this chat + orch-implementer draft + orch-analyst review | 03-test-cases.md, locked |
| 4 | planning-slices | p07 (Plan), p08 ★ | this chat | 05-plan.md: every slice, Names, Cursor todos |
| 5 | writing-failing-tests | preflight, scaffold, p09, p10 ★, p11 ★ | orch-verifier / orch-implementer | full test suite, 06-tc-mapping.md, RED baseline |
| 6 | implementing-a-slice | one per slice | orch-implementer | code per slice, RESULT block |
| 7 | documenting-the-api | p12 | ask here, write in orch-implementer | Swagger docs or "deferred" |
| 8 | reviewing-ticket-changes | p13–p15 | orch-verifier / orch-analyst | regression, traceability, hostile review |
| 9 | capturing-learnings | every lesson checkpoint + p16 | orch-curator | tests, lint rules, standards, concepts, docs/solutions notes; process retro |
| 10 | verifying-and-closing | p17 ★, p18 | orch-verifier / this chat | gate results, changelog, final summary |

`/handling-requirement-changes PROJ-123 <what changed>`: a requirement changed after the lock, or a locked test case looks wrong.

## Shared, any time

| Goal | Skill |
| --- | --- |
| What is done, what is pending, what can I do now | `/what-to-do` (or `/what-to-do <ID>`) |
| Which flow fits my situation | `/using-ai-orchestrator` |
| Set up or re-check a repo | `/setting-up-a-repo` |
| Pause, hand over, or continue in a new chat | `/handing-off-a-session <ID>` |
| What do we already know about X? | `/recalling-learnings <topic or module>` |
| Capture a lesson now | `/capturing-learnings` |
| Refresh old learnings | `/refreshing-learnings` |

## The four subagents

| Subagent | Does | Can edit? |
| --- | --- | --- |
| orch-implementer | code and tests inside one todo's scope: TDD slices, characterization tests, refactoring steps, spike experiments, revert prep | yes, inside the scope |
| orch-verifier | builds, tests, gates, mutation, benchmarks, PR builds in a worktree | no source edits |
| orch-analyst | recon, reviews, equivalence checks, PR review passes, evidence and root cause | no (read-only) |
| orch-curator | recalls past lessons, captures new ones, refreshes the store | learnings, standards, concepts, checks; never product code |

The main chat never writes code or reads test output; it sends a short brief and shows a short RESULT.

## Skills that sound alike

- **what-to-do vs using-ai-orchestrator:** what-to-do lists where every work item stands and every command open to you, from the files alone; using-ai-orchestrator recommends one flow for a situation you describe.
- **using-ai-orchestrator vs a flow's start command:** help only advises; the start command moves the work.
- **fixing-bugs-test-first vs incident-response:** a bug with no live impact → fixing-bugs-test-first. Production hurting now → incident-response, which hands its fix to fixing-bugs-test-first once stable.
- **safe-refactoring vs a TDD story:** if any test's expected value must change, it is not a refactor.
- **time-boxed-spike vs a TDD story:** a spike answers a question and throws its code away; a story builds what is already decided.
- **reviewing-pull-requests vs reviewing-ticket-changes:** reviewing-pull-requests reviews someone else's PR and drafts comments; reviewing-ticket-changes reviews your own ticket's diff inside the TDD flow.
- **capturing-learnings vs CHANGELOG:** learnings stop a mistake repeating; the changelog says what shipped.

## What people type

| Type | Means |
| --- | --- |
| `next` | run the next todo |
| `approved` | pass the ★ gate you are at (nothing else counts as approval) |
| `proceed to <todo id>` | run that todo, if every earlier one is finished |
| `commit` | commit the last finished todo (named files, RESULT in the body) |
| `status` | where the work stands, in four lines, inside a flow |
| `/what-to-do` | the full list: done, pending, and what you can type now |
| `run <id> to <id>` | a batch of non-gate todos, one subagent call each; stops at the first problem |
