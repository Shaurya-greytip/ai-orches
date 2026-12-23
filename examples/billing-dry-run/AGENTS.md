# Agents

## AI orchestrator

<!-- Read by the ai-orchestrator skills and orch-* subagents. Keep it short: AGENTS.md is in every chat. /setting-up-a-repo fills the <TODO> lines. -->

- Flows: TDD story or bug (`/test-driven-ticket`, `/fixing-bugs-test-first`), refactor (`/safe-refactoring`), spike (`/time-boxed-spike`), PR review (`/reviewing-pull-requests`), incident (`/incident-response`). Lost: `/using-ai-orchestrator`.
- Work folders: `docs/<flow>/<ID>/` (tdd, refactor, spike, review, incident), each with a `state.md` · Committed: yes
- Before changing an area, check what we already learned: `docs/solutions/` (frontmatter: module, tags, problem_type), `CONCEPTS.md`, `CODING_STANDARDS.md`.
- Learning capture: offer · Compound Engineering: disabled
- Default branch: main · PR tool: none
- Stack: java · Spring Boot: no

| Purpose | Command |
| --- | --- |
| Compile | `gradle --offline compileJava compileTestJava` |
| Scoped tests | `gradle --offline test --tests '<fully.qualified.TestClass>'` |
| All tests | `gradle --offline test --continue` |
| Quality gate | `gradle --offline qualityGate` |

Commit format: `<ID>: <todo id> — <outcome>`
