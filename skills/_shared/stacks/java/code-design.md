# Java code design

Follow the repo first: its package layout, naming rule (`.cursor/rules/naming-conventions.mdc`), `CODING_STANDARDS.md` and the neighbouring classes win over this file. This file says what good looks like when the repo has no opinion, and what recon must note.

## Where things live

| Kind | Usually | Recon notes |
| --- | --- | --- |
| HTTP entry | `*Controller` with `@RestController` | base path, request and response types, `@Valid`, which service it calls |
| Use case / business rules | `*Service` (`@Service`) or a domain class | public methods, transactions, which repositories and clients it calls |
| Persistence | `*Repository` (Spring Data) + `@Entity` | custom queries (`@Query`, derived names), fetch types, constraints, migrations (Flyway `db/migration/V*.sql`, Liquibase changelogs) |
| Request / response | records `<Action><Entity>Request`, `<Entity>Response` | Bean Validation annotations, JSON names |
| Errors | `<Entity><Problem>Exception` + one `@RestControllerAdvice` | status per exception, body shape (`ProblemDetail` or custom) |
| Configuration | `@ConfigurationProperties` records, `application.yml` per profile | properties the change needs, defaults, profiles |
| Outbound calls | `RestClient`, `WebClient`, Feign, messaging templates | timeouts, retries, error mapping |
| Tests | mirror the main package under `src/test/java` | layers in use, fixtures, base classes, Testcontainers setup |

Recon also notes: the Spring Boot and Java versions (build file), modules, and any ArchUnit rules (they define the allowed dependencies).

## Layers

Controller → service → repository, dependencies pointing inward only. Controllers hold no business rules: they map the request, call one service method, map the response. Services never return entities to controllers; they return records. Repositories hold no business rules.

## Classes

- **Constructor injection only**, fields `private final`; no `@Autowired` on fields. One constructor needs no annotation.
- Records for DTOs, value objects and configuration; validation annotations on record components.
- Money in `BigDecimal` with an explicit scale and `RoundingMode`; never `double`. Time in `Instant` (or `LocalDate` for dates) from an injected `Clock`.
- `Optional` only as a return type; never a field or parameter. Return empty collections, not `null`.
- Sealed interfaces plus `switch` patterns for closed sets of variants instead of type checks.
- Small classes with one reason to change; a class growing past ~300 lines is a slice-plan signal, not something to fix mid-slice.

## Spring Boot

- **Validation:** `@Valid @RequestBody` on the controller parameter, constraints on the record; business validation in the service, throwing a domain exception.
- **Errors:** one `@RestControllerAdvice` maps domain exceptions to statuses and a `ProblemDetail` body; controllers do not catch. A new exception gets its mapping in the same slice.
- **Transactions:** `@Transactional` on public service methods that write; `@Transactional(readOnly = true)` for reads that load lazy associations. Never on controllers or private methods (proxies ignore them), never relied on for a call to a method of the same class.
- **Persistence:** avoid N+1 with `@EntityGraph` or a fetch join; paginate any query that can grow (`Pageable`); schema changes only through a new migration file, never by editing an applied one.
- **Configuration:** `@ConfigurationProperties` records with `@Validated`, not scattered `@Value`. Secrets come from the environment, never from committed YAML.
- **Outbound calls:** explicit connect and read timeouts; map remote errors to domain exceptions at the client boundary.
- **Events and async:** `@TransactionalEventListener(phase = AFTER_COMMIT)` when the listener must see committed data; `@Async` methods return `CompletableFuture` and log their failures.

## Smallest change (slices and bug fixes)

Write the least code the slice's tests need, in the layer those tests target. No speculative interfaces, no new abstraction for one implementation, no renames outside scope. A fix changes the line that is wrong, plus the test that proves it.
