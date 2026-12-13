## AI orchestrator

<!-- Read by the ai-orchestrator skills and orch-* subagents. Keep it short: AGENTS.md is in every chat. /orch-setup-repo fills the <TODO> lines. -->

- Flows: TDD story or bug (`/tdd-run-ticket`, `/tdd-fix-bug`), refactor (`/refactor-code`), spike (`/spike-explore`), PR review (`/review-pr`), incident (`/incident-respond`). Lost: `/orch-help`.
- Work folders: `docs/<flow>/<ID>/` (tdd, refactor, spike, review, incident), each with a `state.md` · Committed: <TODO: yes | no | per flow, e.g. `tdd, refactor, spike: yes · review, incident: no` (no → local-docs/<flow>/, gitignored)>
- Before changing an area, check what we already learned: `docs/solutions/` (frontmatter: module, tags, problem_type), `CONCEPTS.md`, `CODING_STANDARDS.md`.
- Learning capture: offer <TODO: offer | auto | end-of-ticket> · Compound Engineering: disabled <TODO: or enabled>
- Default branch: <TODO: main> · PR tool: <TODO: gh | none>

| Purpose | Command |
| --- | --- |
| Compile | <TODO: e.g. `./gradlew compileJava compileTestJava`> |
| Scoped tests | <TODO: e.g. `./gradlew test --tests '<fully.qualified.TestClass>'`> |
| All tests | <TODO: e.g. `./gradlew test --continue`> |
| Quality gate | <TODO: e.g. `./gradlew qualityGate`, or `./gradlew build check` if there is none> |
| Mutation | <TODO: `./gradlew pitest`, or delete this row> |
| Benchmark | <TODO: e.g. `./gradlew jmh`, or delete this row (spike and refactor use it when present)> |

Commit format: <TODO: e.g. `PROJ-123: <todo id> — <outcome>`>
