# TDD skill set for Cursor

18 skills, 4 subagents and one small rule that take a JIRA story from requirement to merge-ready code, test-first, with a human approval at every gate, and that make every ticket leave the next one smarter. Every skill name is a verb phrase that says what it does. The original single skill is kept in `original/`.

**Up-front by design.** All test cases (reviewed and locked), the whole slice plan, the complete test suite and a RED baseline exist before any business code. Then each slice turns its already-written tests GREEN.

**The main chat stays small.** It talks to you, keeps state.md and runs the gates. Code, test runs, code reading and learning work run in subagents, and only a short RESULT comes back.

**It compounds.** Lessons are recalled before work, drafted the moment a belief is corrected, captured into the strongest guard that stops them repeating, enforced at review, and refreshed. See [Compounding](#compounding).

**Install:** [INSTALL-CURSOR.md](INSTALL-CURSOR.md). Short version: `./install.sh <project>`, restart Cursor, run `/tdd-setup-repo`.

## Start here

| You want to | Type | Mode |
| --- | --- | --- |
| Know where you are / which skill | `/tdd-help` | Ask or Agent |
| Set up or re-check a repo | `/tdd-setup-repo` | Agent |
| Start a story | `/tdd-run-ticket PROJ-123` | Plan, then Agent |
| Continue | `next` | Agent |
| Fix a bug test-first | `/tdd-fix-bug BUG-456` | Agent |
| Change a requirement after the lock | `/tdd-handle-change PROJ-123 …` | Agent |
| Pause or continue in a new chat | `/tdd-handoff-session PROJ-123` | Agent |
| What do we already know about X? | `/tdd-recall-learnings <topic>` | Agent |
| Capture a lesson now | `/tdd-capture-learning` | Agent |
| Tidy the learning store | `/tdd-refresh-learnings` | Agent |

## The flow

| # | Skill | Todos | Runs in |
| --- | --- | --- | --- |
| 1 | tdd-define-contract | p01 | main chat |
| 2 | tdd-scan-codebase | p02 | tdd-analyst + tdd-curator recall, in parallel |
| 3 | tdd-design-test-cases | p03, p04 (draft in tdd-implementer), p05 ★ (review by tdd-analyst), p06 ★ lock | main chat |
| 4 | tdd-plan-slices | p07 in Plan mode (Known traps per slice), p08 ★ | main chat |
| 5 | tdd-write-test-suite | preflight, scaffold, p09, p10 ★, p11 ★ | tdd-verifier / tdd-implementer |
| 6 | tdd-implement-slice | one per slice; capture at the checkpoint | tdd-implementer (+ tdd-curator) |
| 7 | tdd-document-api | p12 | asked in main, written in tdd-implementer |
| 8 | tdd-review-changes | p13, p14, p15 (recall, then review) | tdd-verifier / tdd-curator / tdd-analyst |
| 9 | tdd-capture-learning | p16 sweep + process retro | tdd-curator |
| 10 | tdd-verify-and-close | p17 ★, p18 | tdd-verifier / main chat |

★ = hard gate: the checker runs first and the chat stops for an explicit approval.

## The four subagents (`.cursor/agents/`)

| Subagent | Does | Edits? |
| --- | --- | --- |
| `tdd-implementer` | test-case draft, scaffolding, tests, TC mapping, slice code, OpenAPI, bug repro and fix, approved changes; writes a lesson draft the moment a belief is corrected | yes, inside the todo's scope |
| `tdd-verifier` | preflight, RED baseline, regression, quality gate, mutation | no source edits (structural fixes only at p11) |
| `tdd-analyst` | codebase scan, test-case lens review, traceability, hostile review (incl. written rules and known patterns), bug root cause | no, read-only |
| `tdd-curator` | recall, capture (via `ce-compound` when CE is enabled), refresh | learnings, standards, concepts, checks; never product code |

Writing subagents run one at a time (they share the checkout); read-only calls may run in parallel. Each file carries its own rules, because Cursor subagents may not receive project rules.

## Compounding

| Part | Where | What happens |
| --- | --- | --- |
| Recall | p02, p07, p15, bugfix b2 | tdd-curator searches `docs/solutions/` frontmatter, `CONCEPTS.md`, `CODING_STANDARDS.md`; at most 5 findings; p07 turns them into each slice's `Known traps`, which the implementer reads |
| Lesson draft | inside any subagent, at once | when a belief is corrected: `docs/tdd/<T>/lessons/NN-slug.md` with what didn't work (gone once the subagent returns) |
| Capture | right after that slice, before the commit (policy: offer / auto / end-of-ticket) | strongest form first: report a two-ways problem · a test or lint rule proven to pass and fail · a `CODING_STANDARDS.md` rule · a `CONCEPTS.md` term · a `docs/solutions/` learning |
| Escalate | capture and p15 | a lesson that came back (high overlap, or the review saw the diff repeat it) moves up to a test or standard |
| Enforce | p15 | changed lines graded against `CODING_STANDARDS.md` and the naming rule |
| Process retro | p16 | ticket friction (repeat NEEDS_DECISION, failed attempts, unexpected files) → up to 3 environment fixes |
| Refresh | `/tdd-refresh-learnings`, about monthly | keep, update, consolidate, replace or delete each learning; prune standards a check covers; mark stale |
| Proof | state.md `compound` → final summary | recalled · applied · lessons · captured, per ticket |

**Compared with running CE's `ce-compound` / `ce-compound refresh` alone:** those write and tidy the store, and they are the stronger capture engine, so the curator uses them when CE is enabled. But CE reads lessons back only inside `ce-plan`, `ce-ideate` and `ce-code-review`, and `ce-plan` is banned on TDD tickets. Without tdd-recall-learnings nothing would read the store during a ticket, and no slice would start with its known traps. The store format is CE-compatible, so both tools share it.

`tdd-capture-learning/scripts/tdd_learning_check.py` validates every learning: schema and enums, track fields, stale markers, cited paths and line numbers that really exist, leftover placeholders, duplicate titles.

## Context budget

| Always in every chat | Size |
| --- | --- |
| `.cursor/rules/tdd-guardrails.mdc` | about 90 words |
| TDD section of `AGENTS.md` | about 130 words |

Everything else loads only when used.

## Folder map

```text
tdd/
├── README.md, INSTALL-CURSOR.md, install.sh
├── AGENTS.tdd.md                → appended to the project's AGENTS.md
├── CONCEPTS.template.md         → CONCEPTS.md (repo root)
├── CODING_STANDARDS.template.md → offered by /tdd-setup-repo (optional)
├── agents/                      → .cursor/agents/
│   └── tdd-implementer.md  tdd-verifier.md  tdd-analyst.md  tdd-curator.md
├── rules/
│   ├── tdd-guardrails.mdc       always applied, 4 lines
│   └── naming-conventions.mdc   only for src/**/*.java
├── skills/                      → .cursor/skills/tdd/
│   ├── tdd-help/  tdd-setup-repo/  tdd-run-ticket/
│   ├── tdd-define-contract/  tdd-scan-codebase/  tdd-design-test-cases/
│   ├── tdd-plan-slices/  tdd-write-test-suite/  tdd-implement-slice/
│   ├── tdd-document-api/  tdd-review-changes/  tdd-capture-learning/
│   ├── tdd-verify-and-close/
│   ├── tdd-recall-learnings/  tdd-refresh-learnings/
│   └── tdd-handle-change/  tdd-fix-bug/  tdd-handoff-session/
└── original/                    your original single skill
```

## Scripts (all read-only)

| Script | Run by | Checks |
| --- | --- | --- |
| `tdd-run-ticket/scripts/tdd_check.py <ticket-dir>` | every resume and ★ gate | state vs artifacts, TC IDs, lock vs ledger, slice coverage, TC-to-test mapping, plan table = Cursor todos, STOP lines, bug stages |
| `tdd-setup-repo/scripts/tdd_doctor.py <project>` | `/tdd-setup-repo` | commands, qualityGate / pitest, test style, naming stats, entities, AGENTS.md, CONCEPTS.md, standards, 18 skills and 4 subagents, learning-store health, competing skills |
| `tdd-capture-learning/scripts/tdd_learning_check.py <file or dir>` | every capture and refresh | learning schema, cited paths and lines, leftovers, duplicates |

## Changing the workflow later

| Change | Edit |
| --- | --- |
| What a subagent does or returns | `agents/<name>.md` |
| Who runs which todo, briefs, batches | `skills/tdd-run-ticket/references/subagents.md` |
| How compounding works with CE | `skills/tdd-run-ticket/references/compound-engineering.md` |
| Learning format | `skills/tdd-capture-learning/references/learning-schema.md` (and the validator) |
| Which mode a step uses | `skills/tdd-run-ticket/references/cursor-modes.md` |
| Test case format | `skills/tdd-design-test-cases/references/test-case-format.md` |
| Commands, capture policy | the project's `AGENTS.md` |

Re-run `./install.sh <project>` after editing.
