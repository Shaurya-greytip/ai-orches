# Changelog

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
