# Java build and test runs

Run exactly the commands in the AGENTS.md table, from the brief's `repo:` (or `worktree:`). Always the wrapper (`./gradlew`, `./mvnw`) when the repo has one. The shapes below explain those rows; they never replace them.

| Purpose | Gradle | Maven |
| --- | --- | --- |
| Compile main and tests | `./gradlew compileJava compileTestJava` | `./mvnw -q test-compile` |
| One class | `./gradlew test --tests 'com.acme.billing.PricingServiceTest'` | `./mvnw test -Dtest='PricingServiceTest'` |
| One method | `--tests 'com.acme.billing.PricingServiceTest.appliesTierDiscount'` | `-Dtest='PricingServiceTest#appliesTierDiscount'` |
| One module | `./gradlew :billing:test` | `./mvnw -pl billing test` |
| All tests, keep going | `./gradlew test --continue` | `./mvnw test -Dsurefire.failIfNoSpecifiedTests=false` |
| Integration tests | `./gradlew integrationTest` (if the repo defines it) | `./mvnw verify` (Failsafe, `*IT.java`) |
| Mutation | `./gradlew pitest` | `./mvnw org.pitest:pitest-maven:mutationCoverage` |

Add `--offline` only if the repo's AGENTS.md says so. Never add `-x test`, `-DskipTests` or `--exclude-task` to make a gate pass.

## Reading the result

Do not paste build output into the RESULT. Read counts and failures from the reports:

- Gradle: `build/test-results/test/TEST-*.xml` (one file per class; `tests`, `failures`, `errors`, `skipped` attributes), HTML in `build/reports/tests/test/`.
- Maven: `target/surefire-reports/TEST-*.xml` and `*.txt`; Failsafe in `target/failsafe-reports/`.
- Multi-module: the same folders under each module.

For each failure take the test name, the first assertion or exception line and the first stack frame inside the repo's own package; that is enough.

## Structural vs behavioral (RED baseline, failure analysis)

| Structural (fix the scaffold, not RED yet) | Behavioral (real RED) |
| --- | --- |
| `cannot find symbol`, `incompatible types` at compile | `org.opentest4j.AssertionFailedError`, AssertJ `Expecting ...` |
| `NoSuchBeanDefinitionException`, `UnsatisfiedDependencyException`, `BeanCreationException` | `UnsupportedOperationException` thrown by a scaffold that names the TC |
| `Failed to load ApplicationContext` | wrong HTTP status or JSON field from MockMvc |
| `ClassNotFoundException`, `NoClassDefFoundError` (dependency or classpath) | a domain exception that the case expects not to be thrown |
| Testcontainers `Could not find a valid Docker environment` (environment: report BLOCKED) | wrong value, wrong row count, wrong state |

A context failure makes **every** test in that context fail with the same cause; report it once as structural, with the root `Caused by:` line.

## Flaky or environment-bound

- A test that fails, then passes unchanged on one rerun: report it as flaky with both outcomes. Never rerun until green.
- Order-dependent failures: run the class alone; if it passes alone, report the shared state (static field, database rows, cached context).
- Testcontainers needs Docker; when Docker is missing, report `BLOCKED: docker not available`, do not switch the test to H2.
- Time zone or locale failures: note the JVM default (`-Duser.timezone`) in the RESULT.

## Quality gate

Typical pieces: compile with `-Xlint:all -Werror`, Spotless or Checkstyle, SpotBugs or PMD, JaCoCo coverage rules, ArchUnit tests. Report which part failed and the first violation of each; never edit the gate's configuration to pass it.

## Benchmarks (spikes and refactor measure rows)

- JMH (`./gradlew jmh` with the `me.champeau.jmh` plugin, or a `jmh` Maven module) for anything under a few milliseconds. Report mode, score, error and units, with fork and warm-up counts.
- No JMH: run the operation in a loop after a warm-up of at least the same size, repeat five times, report median and spread. A single run is not a measurement.
- Same JDK, same machine, nothing else running for both sides of a comparison; record `java -version`.
