# Stack pack: Java (Spring Boot 3)

For repos whose AGENTS.md says `Stack: java`. Java 17+ (records, sealed types, switch patterns, text blocks), Gradle or Maven through the wrapper, JUnit 5 with AssertJ and Mockito. Sections headed **Spring Boot** apply only when AGENTS.md says `Spring Boot: yes`; a plain Java repo skips them.

**Read this file, then only the files your row names.** The commands themselves always come from AGENTS.md.

## Which file for which todo

| Subagent | Todos | Read |
| --- | --- | --- |
| orch-analyst | `p02-recon`, `r02-recon`, `v02-recon` | [code-design.md](code-design.md) (where things live, what to note) |
| orch-implementer | `p04-test-cases` | [testing.md](testing.md) § Choosing the layer |
| orch-implementer | scaffold todos, `p09-test-suite`, `b1-repro`, `r04-safety-net` | [testing.md](testing.md) |
| orch-implementer | slices (`<px>-NN-<behavior>`), `b3-fix` | [code-design.md](code-design.md), [testing.md](testing.md) § Making it GREEN |
| orch-implementer | `p12-openapi` | [api-docs.md](api-docs.md) |
| orch-implementer | refactoring steps | [refactoring.md](refactoring.md) |
| orch-implementer | spike experiments | [testing.md](testing.md) § Spikes, [build-and-run.md](build-and-run.md) § Benchmarks |
| orch-implementer | `<prefix>-NN-revert` | [incident.md](incident.md) § Mitigation |
| orch-verifier | every run (`p11`, `p13`, `p17`, `b4`, `r03`, `r91`, `v03`, measure rows) | [build-and-run.md](build-and-run.md) |
| orch-analyst | `p15-adversarial`, `v04-review`, `r90-equivalence` | [review-checklist.md](review-checklist.md) (`r90`: also [refactoring.md](refactoring.md) § Equivalence) |
| orch-analyst | `b2-root-cause`, `i02-evidence`, `i05-root-cause` | [incident.md](incident.md) |
| orch-analyst | `s02-prior-art` | [code-design.md](code-design.md) § Where things live |
| orch-curator | capture, refresh | [guards.md](guards.md) |

A todo not in the table needs no pack file.

## Files

| File | Answers |
| --- | --- |
| [testing.md](testing.md) | which test layer, how a test looks, RED for the right reason, test data, time, async |
| [build-and-run.md](build-and-run.md) | reading Gradle and Maven output, structural vs behavioral failures, flaky tests, benchmarks |
| [code-design.md](code-design.md) | package layout, layers, DTOs, validation, errors, transactions, configuration |
| [review-checklist.md](review-checklist.md) | Java and Spring pitfalls a reviewer must check |
| [refactoring.md](refactoring.md) | safe refactoring steps in Java, Spring wiring traps, equivalence checks |
| [incident.md](incident.md) | JVM and Spring evidence, common production causes, mitigation options |
| [api-docs.md](api-docs.md) | springdoc-openapi, error bodies, keeping the spec true |
| [guards.md](guards.md) | turning a lesson into a test, ArchUnit rule or static check |
