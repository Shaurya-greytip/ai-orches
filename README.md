# ai-orchestrator for Cursor

One skill set, six engineering flows, four shared subagents. The main chat is an orchestrator: it talks to you, keeps a `state.md`, stops at gates for your approval, and hands every heavy step to a subagent that returns a short RESULT. Every flow reads what earlier work learned before it starts, and leaves a stronger guard behind when something surprised it.

**Install once per machine** ([INSTALL.md](INSTALL.md)): `./install.sh`, or `./install.sh --plugin` to get it as a Cursor plugin; restart Cursor, then `/setup-repo` in each repo.

## Pick a flow

| Situation | Type | What you get |
| --- | --- | --- |
| New behavior from a story or spec | `/feature PROJ-123` | five phases (Understand → Test cases → Plan and RED → Build → Close): locked test cases, the whole suite RED first, then code slice by slice to GREEN |
| A bug with clear expected behavior | `/bug-fix BUG-456` | failing regression test, proven root cause, minimal fix |
| Same behavior, better structure | `/refactor <target> <goal>` | characterization tests, small named refactoring steps, every test GREEN after each, an equivalence review |
| Not sure it works, or which option wins | `/spike <question>` | time-boxed experiments in a throwaway worktree, findings with evidence, a recommendation |
| Someone else's PR | `/review-pr <number>` | the PR built in a worktree, a five-pass review, labelled comments you edit and approve before anything is posted |
| Production is hurting | `/incident <INC-id> <symptom>` | triage, mitigation options for a human to run, root cause, a fix via `bug-fix`, a blameless postmortem |
| Where am I? | `/what-to-do` | what is done, what is pending, and a numbered list of what you can do now |
| Which flow fits? | `/orch-help` | the one command to type next |

## How every flow runs

- **One todo per turn.** Each reply opens with where you are and closes with exactly what to type next (`next`, or `approved` at a ★ gate).
- **The main chat never writes code.** Code, test runs, code reading and learning work happen in a subagent with its own context; only a ~15-line RESULT comes back, so long flows stay fast.
- **★ Gates need the word.** Only an explicit "approved" passes a gate. A checker script runs on every resume and before each gate.
- **Nothing leaves without you.** No commit, push, PR comment or merge unless asked. Refactors never change behavior, spike code is never merged, reviews never touch the author's branch, and no agent runs commands against production.
- **It compounds.** Recall before the work, a lesson draft the moment a belief is corrected, capture into the strongest form (a test or lint rule, a coding standard, a concept, a `docs/solutions/` note), refresh about monthly.

## The four subagents

| Subagent | Does | Edits? |
| --- | --- | --- |
| `orch-implementer` | code and tests inside one todo's scope | yes, inside the scope |
| `orch-verifier` | builds, tests, gates, mutation, benchmarks | no source edits |
| `orch-analyst` | recon, reviews, equivalence, evidence, root cause | no, read-only |
| `orch-curator` | recall, capture, refresh of learnings | learnings, standards, concepts, checks |

Writing subagents run one at a time (they share the checkout); read-only ones may run in parallel. Each agent file carries its own rules, because Cursor subagents may not receive project rules.

**Stack packs.** The skills and agents carry no code examples. Language-specific guidance (test layers, build output, framework pitfalls, incident evidence) lives in `skills/_shared/stacks/<stack>/`; the AGENTS.md `Stack:` line picks the pack and each subagent reads only the files mapped to its todo. Shipped: `java` (Java 17+, Gradle or Maven, JUnit 5, Spring Boot 3). See [skills/_shared/stacks/README.md](skills/_shared/stacks/README.md).

## What lives where

| Piece | Where | Written by |
| --- | --- | --- |
| 21 skills | `~/.cursor/skills/ai-orchestrator/` | `install.sh`, once per machine; replaced on re-run |
| 4 subagents | `~/.cursor/agents/orch-*.md` | `install.sh`; only these four are replaced |
| Guardrails rule (always on, ~115 words) | `.cursor/rules/orch-guardrails.mdc` | `/setup-repo`; updated when the set changes |
| Naming rule | `.cursor/rules/naming-conventions.mdc` | `/setup-repo` once, then yours |
| `## AI orchestrator` section (commands, policies) | `AGENTS.md` | `/setup-repo`; you own it |
| Shared vocabulary | `CONCEPTS.md` | `/setup-repo`, then captures |
| Written review rules (optional) | `CODING_STANDARDS.md` | captures, after real findings |
| Learning store | `docs/solutions/` | orch-curator |
| Work folders | `docs/<flow>/<ID>/` (tdd, refactor, spike, review, incident) | each flow |

## Folder map

```text
ai-orchestrator/
├── README.md  INSTALL.md  CHANGELOG.md  VERSION  install.sh
├── .cursor-plugin/              plugin.json, marketplace.json: the same set as a Cursor plugin
├── agents/                      → ~/.cursor/agents/
│   └── orch-implementer.md  orch-verifier.md  orch-analyst.md  orch-curator.md
├── skills/                      → ~/.cursor/skills/ai-orchestrator/
│   ├── _shared/                 flow engine, subagent protocol, state template, orch_check.py
│   │   └── stacks/java/         stack pack: Java + Spring Boot examples the subagents read per todo
│   ├── what-to-do/  orch-help/  setup-repo/ (doctor, repo templates)  pause-safely/
│   ├── recall-lessons/  capture-lesson/  refresh-lessons/
│   ├── feature/                 phases/ (1-understand), references, tdd_check.py
│   ├── test-cases/  slice-plan/  red-tests/  build-slice/  api-docs/
│   ├── review-ticket/  close-ticket/  requirement-changed/  bug-fix/
│   └── refactor/  spike/  review-pr/  incident/
├── original/                    the original single TDD skill
├── tests/                       self-tests (make test) and trigger evals (tests/evals)
└── examples/billing-dry-run/    a sample repo with the work folders of all six flows
```

## Scripts (all read-only)

| Script | Run by | Checks |
| --- | --- | --- |
| `setup-repo/scripts/orch_doctor.py <repo>` | `/setup-repo` | install, old layout, duplicates, commands (Gradle, Maven, Node, Python, Go), rule version, AGENTS.md section, concepts, standards, learning store, competing skills, gh |
| `_shared/scripts/orch_check.py <work-dir>` | every resume and gate of refactor, spike, review, incident | repo, queue order, gate approvals, artifacts, history, flow invariants (net GREEN, no behavior change, spike never merged, nothing posted unapproved, severity and owners set) |
| `feature/scripts/tdd_check.py <ticket-dir>` | every TDD resume and gate | state vs artifacts, repo, TC IDs, lock, slice coverage, mapping, plan vs todos, STOP lines, bug stages |
| `what-to-do/scripts/what_to_do.py <repo> [<ID>]` | `/what-to-do` | nothing to pass or fail: prints done, pending and the possible commands from every state.md, and says when a state.md contradicts its own history |
| `capture-lesson/scripts/learning_check.py <file or dir>` | every capture and refresh | learning schema, cited paths and lines, leftovers, duplicates |

## Changing the set

| Change | Edit |
| --- | --- |
| How every non-TDD flow runs (queue, gates, replies) | `skills/_shared/references/flow-engine.md` |
| What a subagent does in a flow's todo | `skills/<flow>/references/roles.md` |
| A subagent's own rules or RESULT format | `agents/<name>.md` |
| A flow's steps | `skills/<flow>/SKILL.md` (and the `FLOWS` table in `orch_check.py`) |
| What `/setup-repo` writes | `skills/setup-repo/templates/` |
| TDD details | `skills/feature/references/` |
| A new flow | a skill folder with `SKILL.md`, `references/roles.md`, `references/artifacts.md`; add it to `FLOWS`, the guardrails rule, `orch-help` and this README |

Run `make test` (and the trigger evals in `tests/evals` when a description changes), bump `VERSION` and `.cursor-plugin/plugin.json`, add a `CHANGELOG.md` line, re-run `./install.sh` (or `./install.sh --plugin`), then `/setup-repo` in each repo to pick up a changed rule.
