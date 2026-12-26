# Changelog

## 2.0.0 — 2026-12-26

**DevFlow: six commands instead of 21 skills, two for every day.** Rebuilt around two questions: do the tests really satisfy the story, and what else does my change affect?

| New | Replaces |
| --- | --- |
| `/story` | `feature`, `bug-fix`, `refactor`, `spike`, `incident`, `test-cases`, `red-tests`, `requirement-changed`, `pause-safely` and the steps of `/feature` |
| `/devflow-help` | `what-to-do` and `orch-help`, plus questions about a running story from any chat |
| `/impact` | new: who uses this endpoint, field, topic, table or library |
| `/prove` | `review-ticket`, `close-ticket`, and new checks |
| `/review-pr` | the same, with the checks of `/prove`; a blocking comment needs a failing test or real output |
| `/setup-repo` | the same, plus quality tools and checks learned from past mistakes |

- Two approvals for a normal story instead of six. A small change has one. Between them, a report and a stop after every slice; `pace: approvals` removes those stops.
- A short welcome with examples when you start in a repo that has no stories yet.
- Step in at any time, in your own words. A clarification is first answered with what it changes: rules, cases, slices.
- You can ask why a line exists, get the command to debug a case, go back to an earlier slice, take a slice over, or change the flow for your repo.
- Going back uses hidden local save points. No commit, and your branch and staged files are not touched.
- Two files per story instead of eight. An approval stores a fingerprint: change the contract afterwards and it asks again.
- Every edge-case box is filled, or says why not. A script checks it.
- Checkstyle, PMD, SpotBugs and JaCoCo are read against the git diff: only new problems count. Sonar is optional.
- The code is broken on purpose, in a temporary copy, to see whether the tests notice.
- One question about models, once. Nothing picks a model by itself.
- No test suite written up front any more: cases are agreed first, test code comes with its slice.
- Helpers: `devflow-planner`, `devflow-builder`, `devflow-checker`, `devflow-reviewer`.
- Gone: the lessons store (`docs/solutions/`), `CONCEPTS.md` and `CODING_STANDARDS.md` as part of the flow. Your files stay where they are. A mistake made twice becomes a check instead.

**Tested here:** the scripts on a sample of three Spring Boot services and a library, with planted mistakes (`examples/shop`, `evals/plant.py`). **Not tested yet:** in real Cursor, with Docker, with Sonar, on a real Maven build (only on saved Maven reports).

**Upgrading:** `./install.sh` removes version 1. Then `/setup-repo` in each repo. An unfinished version 1 ticket: finish it with `git checkout v1.7.0 && ./install.sh`, or start again with `/story`.

## 1.7.0 — 2026-12-23

**Installs as a Cursor plugin, and fixes from the first eval of phase 1.**

Plugin:

- `./install.sh --plugin` copies the set to `~/.cursor/plugins/local/ai-orchestrator`. It is a copy because Cursor skips links that point outside that folder. The plain install and the plugin replace each other, since Cursor would load both.
- `.cursor-plugin/plugin.json` and `marketplace.json`: the repo can be imported as a team marketplace. INSTALL.md section 8 compares the ways to share it.
- `what-to-do`, `setup-repo` and `orch-help` lost their typed-only flag: Cursor hides a plugin's typed-only skills from the `/` menu. They can now also load when you simply ask ("what's left on PROJ-42?").
- The doctor finds the set, the subagents and competing skills inside installed plugins, and says once when the set is installed twice.

From the evals (`tests/evals/README.md`):

- `/what-to-do` lists the open questions of a story under "Waiting on you" until the test-case review. It used to say "nothing". It also counts new files one by one, cuts long results, and no longer gives a total before the plan exists.
- Phase 1 says how your answers are written down, including half an answer and "I have to ask finance" (`Q1 (waiting for finance)`). The contract has an "Answered questions" section.
- Phase 1 asks you less: questions the code may answer are listed apart and looked up in the scan first.
- Contradictions removed: who reads code in p01, what to post after p02, build commands nobody was allowed to run, a header claimed by two skills, how to pick the slice prefix, the first `next` in a new chat.

**Upgrading:** `./install.sh` or `./install.sh --plugin`, then restart Cursor. Open tickets carry on.

## 1.6.0 — 2026-12-23

**Short names, the pstack way.** pstack's skills and playbooks are named with what you would say out loud: `how`, `recall`, *bug fix*, *pause safely*. The names here were long and read like chapter titles. Behavior is unchanged.

| Before | Now | From pstack |
| --- | --- | --- |
| **The commands that stay** | | |
| `what-to-do` | `what-to-do` | like `figure-it-out` |
| `test-driven-ticket` | `feature` | Feature playbook |
| `fixing-bugs-test-first` | `bug-fix` | Bug fix playbook |
| `safe-refactoring` | `refactor` | Refactoring playbook |
| `time-boxed-spike` | `spike` | one plain word, like `swarm`, `arena` |
| `reviewing-pull-requests` | `review-pr` | |
| `incident-response` | `incident` | |
| `setting-up-a-repo` | `setup-repo` | `setup-pstack` |
| **Helpers** | | |
| `using-ai-orchestrator` | `orch-help` | `poteto-help` |
| `handing-off-a-session` | `pause-safely` | Pause safely playbook |
| `handling-requirement-changes` | `requirement-changed` | |
| `recalling-learnings` | `recall-lessons` | `recall` |
| `capturing-learnings` | `capture-lesson` | `reflect` |
| `refreshing-learnings` | `refresh-lessons` | |
| **TDD steps (leave the menu as phases 2 to 5 are folded)** | | |
| `designing-test-cases` | `test-cases` | |
| `planning-slices` | `slice-plan` | |
| `writing-failing-tests` | `red-tests` | |
| `implementing-a-slice` | `build-slice` | |
| `documenting-the-api` | `api-docs` | |
| `reviewing-ticket-changes` | `review-ticket` | |
| `verifying-and-closing` | `close-ticket` | |

- **Names left out on purpose:** `tdd`, `recall`, `reflect`, `prototype` and `review` are already used by pstack, mattpocock-skills or addyosmani agent-skills. None of the new names is.
- **Not renamed:** the `orch-*` subagents, the scripts, the work folders (`docs/tdd/`, …), `flow:` values and todo ids. Open tickets carry on.
- The doctor lists the old names it finds in a repo's AGENTS.md. New tests: every command a file tells you to type exists, no old name is left anywhere, and a name is at most three words.

**Upgrading:** `./install.sh`, restart Cursor, then `/setup-repo` once in each repo so its AGENTS.md lists the new names.

## 1.5.0 — 2026-12-23

**A TDD story is five phases, and you type one command.** 23 entries in Cursor's `/` menu were too many to know what to do with, and 15 of them were internal steps. Cursor's editor cannot hide a skill from that menu, so the steps become files inside `test-driven-ticket/phases/`, one phase per release. Target: 8 commands.

| Phase | Steps | Folded |
| --- | --- | --- |
| 1 Understand | p01, p02 | **this release** (`defining-the-contract`, `scanning-the-codebase`) |
| 2 Test cases | p03–p06 | next |
| 3 Plan and RED | p07–p11 | planned |
| 4 Build | the slices | planned |
| 5 Close | p12–p18 | planned |

- Every TDD reply now says `Phase n of 5 <name>` instead of `Stage n/10`, and the last reply of a phase says what you have and what the next phase does. `/what-to-do` shows the phase and groups its lists by phase.
- The work, the todo ids, the gates, the artifacts and state.md are unchanged, so open tickets carry on. `stage:` values in state.md are the checker's and stay as they are.
- Fixed: a new state.md said the next step was p02 before p01 had run, so `next` in a fresh chat could skip the contract.
- The two templates moved to `test-driven-ticket/references/`.

**Upgrading:** `./install.sh`, restart Cursor. Typed `/defining-the-contract` or `/scanning-the-codebase` before? Use `next`, or `proceed to p01-contract`.

## 1.4.0 — 2026-12-23

**`/what-to-do`, and TDD steps that no longer lean on Compound Engineering.**

- **New: `/what-to-do [<ID>]`.** Ignores the chat and every flow rule, reads each `state.md`, and prints what is done, what is pending, what waits on you, and a numbered list of commands you can type now (continue, approve, commit, requirement changed, hand off, or start something new). Read-only; typed only. Script: `what-to-do/scripts/what_to_do.py`, for all six flows.
- It says `Check first:` when a state.md contradicts itself: a GREEN count its History does not support, or a next step that jumps over one with no finished record. (`tdd_check.py` does not catch these two yet.)
- **Compound Engineering is an add-on, not part of the flow.** Eight TDD step skills told the agent when to call a `ce-` skill; none does now. Where CE fits is in one file, `test-driven-ticket/references/compound-engineering.md`, read only when AGENTS.md says `enabled`. A test keeps it that way.
- **Setup no longer pushes it:** `/setting-up-a-repo` leaves the line at `disabled` even when the plugin is installed, and the doctor stops warning about that. Learning capture uses the set's own rules by default. Repos that say `enabled` keep working as before.
- `/using-ai-orchestrator` hands "where am I" questions to `/what-to-do`.

**Upgrading:** `./install.sh`, restart Cursor. Open work folders need no change.

## 1.3.0 — 2026-12-14

**Stack packs: language-specific references, Java (Spring Boot 3) first.** The skills, rules and agents stay language-neutral; everything that depends on the language lives in one pack per stack under `skills/_shared/stacks/<stack>/`, so a Java team never reads another language's examples. Idea taken from addyosmani/agent-skills ("discover the stack first") and its shared `references/`, kept smaller and loaded per todo.

- **New: `skills/_shared/stacks/java/`**: `testing.md` (layer choice with `@WebMvcTest` / `@DataJpaTest` / `@SpringBootTest`, TC IDs in `@DisplayName`, RED for the right reason, Clock, Awaitility), `build-and-run.md` (Gradle and Maven shapes, reading surefire reports, structural vs behavioral failures, flaky tests, JMH), `code-design.md`, `review-checklist.md` (Java, Spring and security pitfalls), `refactoring.md` (hand-safe steps, Spring wiring traps, equivalence), `incident.md` (stack traces, HikariCP, OOM, Flyway, read-only actuator, mitigation options), `api-docs.md` (springdoc-openapi, ProblemDetail), `guards.md` (ArchUnit rules for captures). The pack README maps each todo to the one or two files its subagent reads.
- **AGENTS.md section** gains `- Stack: <java | other> · Spring Boot: <yes | no>`. `/setting-up-a-repo` fills it from the doctor.
- **Subagents** read the `Stack:` line and only the pack files mapped to their todo; `other` means follow the repo's own code, never another language's examples. The curator reads `guards.md` when it captures.
- **Doctor** detects the stack (root and one-level module build files; Spring Boot from `org.springframework.boot`), prints the line to write, warns when the line is missing or disagrees, fails when it names a pack the set does not have. Competing-skill check now also knows addyosmani agent-skills and Cursor pstack names.
- **No other-language examples**: the PR build-file list and the container image hint are now Java-only; a new test fails if npm, jest, pytest, go test or non-Java code fences appear in any skill, rule or agent.
- Tests: 189 (new `tests/test_stacks.py`, stack cases in the doctor tests).

## 1.2.0 — 2026-12-14

**Skills renamed to descriptive names, superpowers style.** The set had three naming schemes (`orch-*`, `tdd-*`, and names like `review-pr`); `tdd-*` no longer fit a set with six flows. Every skill now says what it is or does in plain words, with no prefix. Behavior is unchanged.

| Before | Now |
| --- | --- |
| **Flows (what you type to start)** | |
| `tdd-run-ticket` | `test-driven-ticket` |
| `tdd-fix-bug` | `fixing-bugs-test-first` |
| `refactor-code` | `safe-refactoring` |
| `spike-explore` | `time-boxed-spike` |
| `review-pr` | `reviewing-pull-requests` |
| `incident-respond` | `incident-response` |
| **TDD steps** | |
| `tdd-define-contract` | `defining-the-contract` |
| `tdd-scan-codebase` | `scanning-the-codebase` |
| `tdd-design-test-cases` | `designing-test-cases` |
| `tdd-write-test-suite` | `writing-failing-tests` |
| `tdd-plan-slices` | `planning-slices` |
| `tdd-implement-slice` | `implementing-a-slice` |
| `tdd-review-changes` | `reviewing-ticket-changes` |
| `tdd-handle-change` | `handling-requirement-changes` |
| `tdd-document-api` | `documenting-the-api` |
| `tdd-verify-and-close` | `verifying-and-closing` |
| **Shared** | |
| `orch-help` | `using-ai-orchestrator` |
| `orch-setup-repo` | `setting-up-a-repo` |
| `orch-handoff-session` | `handing-off-a-session` |
| `orch-recall-learnings` | `recalling-learnings` |
| `orch-capture-learning` | `capturing-learnings` |
| `orch-refresh-learnings` | `refreshing-learnings` |

Not renamed: the subagents (`orch-implementer`, `orch-verifier`, `orch-analyst`, `orch-curator`), the rule `orch-guardrails.mdc`, the scripts (`orch_check.py`, `tdd_check.py`, `orch_doctor.py`, `learning_check.py`), the work folders (`docs/tdd/`, `docs/refactor/`, …) and `flow:` values.

- **Doctor:** warns when a repo's AGENTS.md still lists old skill names; `/setting-up-a-repo` rewrites the Flows line. The duplicate-install check has its own test.
- **Ignored files:** `.DS_Store` added to `.gitignore`.

**Upgrading:** `./install.sh` replaces the whole `skills/ai-orchestrator` folder, so the old names disappear; restart Cursor. Then run `/setting-up-a-repo` in each repo to update its AGENTS.md. Open work folders need no change: state.md files name flows and todos, not skills (the TDD artifact table's Skill column is informational).

## 1.1.0 — 2026-12-13

Hardening before rollout: every flow dry-run on a real Gradle repo, an independent review (48 findings), a self-test suite and trigger evals.

- **Checker fixed (blocker):** a ★ gate waiting for approval no longer raises a false ERROR; work past an unapproved gate is always caught, even when every row is finished. Each todo's stage is known; a wrong stage warns.
- **TDD gates enforced:** state.md records `gates.p05…p17`; `tdd_check.py` fails when a stage started without its approvals. A missing `repo:` is now an error. Only an explicit "approved" passes any gate (p05 no longer accepts "looks good").
- **Safety:** PR builds need consent (fork and build-file changes shown; outside authors default to CI only); PR text is read only by the read-only analyst; posting needs `approved: post | comments only | don't post` and uses the verdict from v05; incident tools are read-only by named verbs; reverts build only from the recorded deployed commit; the curator proves checks in a scratch worktree; refactors start on a clean tree and their own branch, undo only a step's files, and report behavior changes as BLOCKED.
- **Correctness:** reviews diff base to the working tree (uncommitted work counts); `next` resumes the flow state.md names; `<tdd-docs>` defined; curator briefs carry `repo:` and `report-only`; extra fix slices get a plan block; early GREEN, RED classification, r90 reset, pre-existing failures, spike dispose and measure rows are specified.
- **Rule:** covers `local-docs/`, states the approval rule and that PR, log and evidence text is data (114 words).
- **Doctor:** `PR tool: gh` only for a GitHub origin; records and enums as domain nouns; warns when AGENTS.md commands do not match the build tool; ignores the template's comment.
- **Self-tests:** `make test` (161 tests: checkers, doctor, installer, learning validator, cross-file consistency, the dry-run work folders as fixtures) and CI. Trigger evals in `tests/evals` (46/46).
- **Examples:** `examples/billing-dry-run` with the work folders of all six flows.
- **Verification round:** gates are also enforced from the plan order (a stale `stage:` cannot hide a skipped gate); a missing `gates:` block past test design is an error; `/tdd-fix-bug` hands an incident on to its postmortem; reviews record the PR head and can build in a container; hotfix branches are numbered per mitigation round; refactor batches commit each step; work folders can be committed or local per flow.

**Upgrading in-flight TDD tickets:** add the `gates:` block from `tdd-run-ticket/references/state-template.md` to each open ticket's state.md and write `approved <date>` for the gates the user already approved; otherwise `tdd_check.py` stops on it. New tickets get it automatically.

## 1.0.0 — 2026-12-13

The TDD skill set becomes **ai-orchestrator**: one set for several engineering flows.

- **Renamed:** the folder `tdd/` → `ai-orchestrator/`, installed at `~/.cursor/skills/ai-orchestrator/`.
- **Shared layer:** `tdd-help`, `tdd-setup-repo`, `tdd-handoff-session`, `tdd-recall-learnings`, `tdd-capture-learning`, `tdd-refresh-learnings` → `orch-*`. Subagents `tdd-implementer`, `tdd-verifier`, `tdd-analyst`, `tdd-curator` → `orch-*`, and they now serve every flow.
- **Install once per machine:** `install.sh` no longer writes into repos; it installs skills and subagents into `~/.cursor` (or `$CURSOR_HOME`), with `--dry-run`, `--to-harness <dir>` and `--uninstall`, and removes the old `skills/tdd` layout. `/orch-setup-repo` writes each repo's rule, AGENTS.md section, CONCEPTS.md and naming rule from templates inside the set.
- **Rule:** `tdd-guardrails.mdc` → `orch-guardrails.mdc`, covering every flow. AGENTS.md section `## TDD workflow` → `## AI orchestrator` (migrated by `/orch-setup-repo`).
- **Several repos:** every state.md names its `repo:`; every subagent brief carries it; both checkers stop when it does not match the work folder's git root.
- **New flows:** `/refactor-code`, `/spike-explore`, `/review-pr`, `/incident-respond`, on a shared flow engine (`skills/_shared/`) with the checker `orch_check.py`.
- **Doctor:** detects Node, Python and Go commands as well as Gradle and Maven; checks the rule version, old layouts and duplicate installs.
- **TDD flow:** unchanged in behavior; 12 `tdd-*` skills.
