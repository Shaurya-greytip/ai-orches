# Java and Spring review checklist

Use after the flow's own review passes (correctness against the contract, tests, scope). Report only what applies to the diff, each finding with `file:line`, why it matters and the smallest fix. **Spring Boot** sections only when AGENTS.md says `Spring Boot: yes`.

## Correctness

- `equals`/`hashCode` on a type used in a `Set` or as a map key; on JPA entities based on the id with a null-safe fallback, never on all fields or lazy associations.
- `BigDecimal` compared with `equals` (scale-sensitive) instead of `compareTo`; created from a `double`; division without a `RoundingMode`.
- Time: `LocalDateTime.now()` or `new Date()` without a `Clock`; `LocalDateTime` stored where an `Instant` (a moment) was meant; time zone assumed from the server.
- `Optional.get()` without a check; `Optional` as a field or parameter; `null` returned for a collection.
- Integer overflow in sums or ids (`int` where `long` is needed); `==` on boxed `Integer`/`Long` or strings.
- Exceptions swallowed (`catch (Exception e) {}`), logged and rethrown twice, or wrapped without the cause.
- Streams: side effects inside `map`, `Collectors.toMap` without a merge function on keys that can repeat, `parallelStream` on shared state.
- Shared mutable state in singletons (fields on a `@Service`), non-thread-safe types (`SimpleDateFormat`, `HashMap`) shared across requests.
- Resources not closed (`InputStream`, `Connection`): `try`-with-resources.

## Spring Boot

- `@Transactional` on a private method, on a method called from the same class, or on a controller; a write path with no transaction; a long transaction that calls a remote service.
- `LazyInitializationException` waiting to happen: lazy association read outside the transaction; `spring.jpa.open-in-view` relied on.
- N+1 queries: a loop over entities touching a lazy association; a collection fetched per row. Unbounded `findAll()` on a table that grows.
- Entities returned from controllers or accepted as request bodies (over-posting, lazy-loading at serialization).
- `@Valid` missing on a request body or nested object; validation done only on the client.
- New exception with no `@RestControllerAdvice` mapping (turns into a 500); internal messages or stack traces in the error body.
- Field injection or a circular dependency; a new bean that `@Primary` silently replaces.
- `@Value` strings with no default for a new property; a property missing from one profile's YAML; a secret committed in `application*.yml`.
- Migration edited after it was applied; a non-null column added without a default to a filled table; an index missing on a new foreign key or lookup column.
- Outbound HTTP without timeouts; retries on a non-idempotent call; a `RestTemplate` created per call.
- `@Async` or `@Scheduled` exceptions lost; `@Cacheable` keys that ignore an argument; cache without eviction on writes.
- `@EventListener` that should be `@TransactionalEventListener(phase = AFTER_COMMIT)`.

## Security

- Endpoint without the authorization the others in its controller have (`@PreAuthorize`, security config matchers); an id from the path used without checking ownership.
- SQL or JPQL built by string concatenation; `nativeQuery` with user input not bound as a parameter.
- Actuator endpoints beyond `health` and `info` exposed without auth; `management.endpoints.web.exposure.include=*`.
- Personal data, tokens or full request bodies in logs; `toString()` of an entity or DTO that holds secrets.
- Deserialization of untrusted input into polymorphic types (`@JsonTypeInfo` with class names).
- CORS `allowedOrigins("*")` with credentials; CSRF disabled for a browser-facing app without reason.

## Tests in the diff

- Assertions that cannot fail (`assertNotNull` on a value just created, `verify` only).
- Mocks of the class under test or of value objects; `@SpringBootTest` where a slice or unit test would prove the same.
- `Thread.sleep`, real time, random data, or reliance on test order.
- H2 standing in for vendor-specific SQL that production runs on another database.
- A test changed in the same diff as the code it guards, making it weaker.

## How serious

Use the labels your flow's return format asks for (PR review: `blocking` or `non-blocking`). Blocking in this stack: a wrong result, data loss, a security hole, a broken or edited migration, a write path outside a transaction, an unmapped exception that turns into a 500, N+1 or a missing timeout on a hot path. Everything else is non-blocking.
