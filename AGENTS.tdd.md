## TDD workflow

<!-- Read by the tdd-* skills and subagents. Keep it short: AGENTS.md is in every chat. /tdd-setup-repo fills the <TODO> lines. -->

- Before changing an area, check what we already learned: `docs/solutions/` (frontmatter: module, tags, problem_type), `CONCEPTS.md`, `CODING_STANDARDS.md`.
- Ticket folder: `docs/tdd/<TICKET>/` · Learning capture: offer <TODO: offer | auto | end-of-ticket>
- Compound Engineering: disabled <TODO: or enabled>

| Purpose | Command |
| --- | --- |
| Compile | `./gradlew compileJava compileTestJava` |
| Scoped tests | `./gradlew test --tests '<fully.qualified.TestClass>'` |
| All tests | `./gradlew test --continue` |
| Quality gate | `./gradlew qualityGate` <TODO: or `./gradlew build check` if there is no qualityGate task> |
| Mutation | <TODO: `./gradlew pitest`, or delete this row> |

Commit format: <TODO: e.g. `PROJ-123: <todo id> — <outcome>`>
