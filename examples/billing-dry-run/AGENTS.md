# Agents

## AI orchestrator

<!-- Read by the ai-orchestrator skills and orch-* subagents. Keep it short: AGENTS.md is in every chat. /orch-setup-repo fills the <TODO> lines. -->

- Flows: TDD story or bug (`/tdd-run-ticket`, `/tdd-fix-bug`), refactor (`/refactor-code`), spike (`/spike-explore`), PR review (`/review-pr`), incident (`/incident-respond`). Lost: `/orch-help`.
- Work folders: `docs/<flow>/<ID>/` (tdd, refactor, spike, review, incident), each with a `state.md` · Committed: yes
- Before changing an area, check what we already learned: `docs/solutions/` (frontmatter: module, tags, problem_type), `CONCEPTS.md`, `CODING_STANDARDS.md`.
- Learning capture: offer · Compound Engineering: disabled
- Default branch: main · PR tool: none

| Purpose | Command |
| --- | --- |
| Compile | `gradle --offline compileJava compileTestJava` |
| Scoped tests | `gradle --offline test --tests '<fully.qualified.TestClass>'` |
| All tests | `gradle --offline test --continue` |
| Quality gate | `gradle --offline qualityGate` |

Commit format: `<ID>: <todo id> — <outcome>`
