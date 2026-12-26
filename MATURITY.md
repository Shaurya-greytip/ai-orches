> **About version 1.** DevFlow 2.0.0 replaced the flows below with five commands. What has been tested in 2.0.0 is in [CHANGELOG.md](CHANGELOG.md); it has not been run in real Cursor yet, see [evals/](evals/CURSOR_PROMPT.md).

# Maturity report — ai-orchestrator 1.1.0 (renamed in 1.2.0 and 1.6.0)

> 1.2.0 (14 Dec 2026) renamed every skill to a descriptive name (see CHANGELOG); 1.6.0 (23 Dec 2026) made the names short, and the names below are those. 1.7.0 (23 Dec 2026): trigger evals 60/60 with two blind judges, and a first end-to-end eval of `/feature` phase 1 (`tests/evals/README.md`). The numbers after this line are from 1.2.0. Re-checked after the rename: 163 tests pass, consistency lint clean, install dry-run clean, trigger evals 46/46.

As of 13 Dec 2026. What was done to make the set safe to roll out, what it found, and what is still open.

## How it was tested

| Method | Scope | Result |
| --- | --- | --- |
| End-to-end dry runs | All six flows plus setup, on a real Gradle billing repo (planted bug, incident commit, flawed PR branch), skills followed literally, real builds, checkers at every step | all six flows finished; 11 gaps found and fixed (`examples/billing-dry-run/GAPS.md`) |
| Independent review | Fresh agent, every file of 1.0.0 | 48 findings (1 blocker, 17 major, 30 minor); 46 fixed, 1 rejected (`original/` does ship), 1 on the roadmap |
| Verification review | Fresh agent, the fixed set | 35 confirmed fixed, 11 partly; 1 major + 17 minor new — all addressed in 1.1.0 |
| Self-tests | `make test`, CI on every push | 161 tests: checkers, doctor, installer, learning validator, cross-file consistency, dry-run folders as fixtures |
| Trigger evals | 46 realistic first messages, blind selection from skill descriptions | 45/46 → description fixed → 46/46; all 8 "should load nothing" held |

## The most important things found

| Finding | Why it mattered | Fix |
| --- | --- | --- |
| The flow checker failed on every gate waiting for approval | the quickest way to clear it was to mark the gate approved — bypassing it | gates finish only when approved; bypass caught even when all rows are done |
| TDD gates were never recorded or checked | slices could start before the RED count was approved | `gates:` in state.md, enforced by stage and by plan order |
| PR builds ran someone else's code with the developer's credentials | supply-chain risk on every review | consent with author, fork and build-file changes shown; container option; outside authors default to CI only |
| PR text and logs reached the chat that can post | prompt injection could post or approve | only the read-only analyst reads author text; posting needs `approved: post` and uses the recorded verdict; the dry-run log's injected instruction was ignored |
| Incident reverts could be built from the default branch | a "revert" would ship undeployed commits | revert only from the recorded deployed sha, else stop and ask |
| `git log --merges` missed the incident's cause | squash-merge repos have no merge commits | `--first-parent` over the window, cross-checked with deploys |
| Reviews of your own work read only committed changes | uncommitted refactor steps or slices were invisible | base to the working tree plus untracked files |
| A plain "fix BUG-17" did not load the bug flow | the team's most common phrasing | description widened; eval 46/46 |

## Still open (roadmap)

- **Enforcement by hooks:** rules are written, not enforced. Cursor hooks that block `git push`, `gh api …/reviews`, `kubectl` etc. unless state.md shows the matching gate approved.
- **Approval integrity:** record the artifact hash with each approval so a later edit visibly re-opens the gate.
- **Isolation by default:** every writing flow in its own worktree; a lock so two chats cannot advance the same state.md.
- **Secret scan:** an automatic scan of work folders, evidence and review payloads before commit or post (today the agents redact).
- **Real-Cursor pilot:** the dry runs followed the skills by hand; a pilot with two engineers in Cursor will show how models actually follow them (mode switching, subagent fallback).
- **Observability reads in incidents** still run in the main chat (read-only verbs, user yes per tool).
