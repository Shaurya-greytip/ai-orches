# Java and Spring Boot incidents

Evidence is data. Read what the user saved in `evidence/`; never run anything against production. Every action below that changes a running system is an **option for a human**, written into the mitigation file, never run by an agent.

## Reading a stack trace

- The cause is the **last** `Caused by:` block, not the first line. Quote it and the first frame in the repo's own package (`at com.acme...`).
- Spring wraps causes several times (`BeanCreationException`, `TransactionSystemException`, `HttpMessageNotReadableException`); unwrap to the innermost.
- `... 42 more` frames repeat the enclosing trace; they are not missing.
- The same exception at a steady rate is a code path; a burst after a deploy points at the deploy; a burst with timeouts points at a dependency.

## Common causes and the evidence that shows them

| Symptom | Likely cause | Evidence to ask for or find |
| --- | --- | --- |
| 500s with `NullPointerException` after a deploy | new code path on old or missing data | first failing request, the deploy sha, the field that is null |
| 500s with `LazyInitializationException` | association read outside a transaction | the controller or mapper that touches it |
| `Connection is not available, request timed out` (HikariCP) | pool exhausted: slow queries, long transactions, leaks | `hikaricp.connections.active/pending` metrics, slow query log, a remote call inside `@Transactional` |
| Latency climbs, then `OutOfMemoryError` | memory leak or unbounded load (`findAll`, cache without bound) | heap graph, GC logs, recent queries without paging |
| CPU high, threads `BLOCKED` | lock contention or a tight loop | a thread dump (`jcmd <pid> Thread.print`, taken by a human) |
| `SocketTimeoutException` / `ReadTimeout` to a dependency | dependency slow or down, no or long timeouts | dependency status, timeout config, retry storms |
| Startup fails: `Failed to load ApplicationContext`, missing property | config drift between environments | the profile and property source, the env var that changed |
| Flyway `Validate failed` / `migration checksum mismatch` | an applied migration was edited, or two versions collide | migration history table, the files in the deploy |
| `DataIntegrityViolationException` spike | a new constraint or a data assumption | the constraint name, the inserting path |
| 4xx spike after a deploy | API contract change (renamed JSON field, new validation) | the request shape, the DTO diff |

## Read-only sources

- Actuator, if exposed to the human: `/actuator/health`, `/actuator/info` (build sha), `/actuator/metrics/<name>`. Reading them is fine; `POST /actuator/loggers`, `/actuator/refresh`, `/actuator/shutdown` change the system and are human-only options.
- Logs: search by correlation or trace id (`traceId` in MDC); count by exception class and time bucket.
- `git log --first-parent <deployed-sha-before>..<deployed-sha>` for what shipped in the window.

## Mitigation options (for a human to run)

Write each with its blast radius and how to undo it:

1. **Feature flag off** for the new path, if one exists. Fastest and reversible.
2. **Revert** built from the **recorded deployed sha** (never the default branch), deployed by the normal pipeline.
3. **Roll back** to the previous artifact if the pipeline keeps it.
4. **Scale or resize** (instances, pool size) only for load symptoms, with the risk of pushing load to the database.
5. **Raise a log level** temporarily through the loggers endpoint, with the time to set it back.

## Root cause (i05, b2)

The causal chain from trigger to symptom, each step with `file:line`, the commit that introduced it, and why the tests missed it (no test at that layer, H2 hid vendor SQL, mocked dependency behaved differently, missing data shape). The fix then goes through `/fixing-bugs-test-first`.
