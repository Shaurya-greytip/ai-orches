# Quality tools in a Java build

Use the tools the build already has. Never add one, change its rules or lower a limit: suggest it instead.

| Tool | Finds | Gradle | Maven |
| --- | --- | --- | --- |
| Compiler | wrong types, unused results with `-Xlint` | `compileJava compileTestJava` | `test-compile` |
| Checkstyle | style, naming, imports | `checkstyleMain checkstyleTest` | `checkstyle:checkstyle` |
| PMD | empty catch, dead code, risky habits | `pmdMain` | `pmd:pmd` |
| SpotBugs | null use, wrong comparisons, leaks (reads compiled code) | `spotbugsMain` | `compile spotbugs:spotbugs` |
| JaCoCo | lines and branches no test runs | `test jacocoTestReport` | `verify`, or `test jacoco:report` |
| ArchUnit | broken layer rules | part of `test` | part of `test` |
| Sonar | all of it, on a server | `sonar` | `sonar:sonar` |

**When.** After each slice: compile, that slice's tests, Checkstyle, PMD. In `/prove`: everything, and the team's own gate (`check`, `verify` or the command in `AGENTS.md`).

```bash
./gradlew test jacocoTestReport checkstyleMain checkstyleTest pmdMain spotbugsMain --continue
./mvnw verify checkstyle:checkstyle pmd:pmd spotbugs:spotbugs jacoco:report --fail-at-end
```

Leave out the tasks this build does not have.

## Reading the results

- `quality_check.py` reads the XML reports. A tool that writes only HTML shows as "not run: no XML report found". Gradle: SpotBugs and JaCoCo need `xml.required = true`. That is a change to the build, so ask; for one run, an init script outside the repo can set it.
- "The report is older than …" after a run means the build thought nothing had changed: run that task with `--rerun`.
- The build's exit code is not enough: `ignoreFailures = true` and `failOnViolation=false` hide failures. Trust the reports.
- A tool that is wrong about a line: say why, and let the user decide on the narrowest suppression, with a reason beside it.

## Sonar is optional

Off unless `AGENTS.md` says `Sonar: on`. It never blocks a story. A scan **sends the code's results to a server**:

- The address is `localhost` or `127.0.0.1` → run it.
- Any other address, or none set (the default is then sonarcloud.io) → ask first, naming the address. A scan of a branch can overwrite what the team sees.
- The token comes from the environment (`SONAR_TOKEN`). Never print it, never put it on the command line or in a file, and never ask for it in the chat. Missing → the user sets it in their own terminal.
- Report the new-code result only. The quality gate is ready a little after the scan: `-Dsonar.qualitygate.wait=true` waits for it.
