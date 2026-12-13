# Changelog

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
