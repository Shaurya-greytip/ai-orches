# Java testing

JUnit 5 (`org.junit.jupiter`), AssertJ for assertions, Mockito for collaborators. Follow the repo's existing tests first: if it uses JUnit 4 or Hamcrest, match it and say so in the RESULT.

## Choosing the layer

Pick the cheapest layer that can prove the test case. The `Layer:` field of a test case maps like this:

| Layer | Use for | Spring Boot annotation | Starts |
| --- | --- | --- | --- |
| Unit | business rules, calculations, mapping, validation logic | none (plain JUnit + Mockito) | nothing |
| API | status codes, JSON shape, request validation, error bodies | `@WebMvcTest(OrderController.class)` + `MockMvc` | web layer only |
| Integration (persistence) | queries, constraints, mappings, migrations | `@DataJpaTest` (+ Testcontainers for the real database) | JPA layer only |
| Integration (full) | wiring across layers, transactions, security, messaging | `@SpringBootTest` (+ Testcontainers) | whole context |

Rules: a business rule is tested at Unit, not through MockMvc. Use `@SpringBootTest` only when the case is about wiring. Prefer Testcontainers over H2 when the SQL is vendor-specific. Plain Java repos (no Spring Boot) have only Unit and Integration.

## How a test looks

```java
@DisplayName("TC-ORD-C-001 create order returns 201 with id")
@Test
void createOrder_returns201WithId() throws Exception {
    // Given
    given(orderService.placeOrder(any())).willReturn(new OrderResponse(42L, OrderStatus.PENDING));

    // When
    var response = mockMvc.perform(post("/orders")
            .contentType(APPLICATION_JSON)
            .content("""
                {"customerId": 7, "lines": [{"sku": "A-1", "quantity": 2}]}
                """));

    // Then
    response.andExpect(status().isCreated())
            .andExpect(jsonPath("$.id").value(42));
}
```

- **TC ID in `@DisplayName`**, method name `<behavior>_<condition>` (or as the naming rule says). The p10 mapping reads the TC ID from `@DisplayName`, so every locked test case has exactly one.
- Given / When / Then comments, one behavior per test, one reason to fail.
- AssertJ: `assertThat(order.total()).isEqualByComparingTo("19.90")` for `BigDecimal` (never `isEqualTo` with scale differences); `assertThatThrownBy(...).isInstanceOf(OrderNotFoundException.class).hasMessageContaining("42")`.
- Many inputs, one rule → `@ParameterizedTest` with `@CsvSource` or `@MethodSource`; the TC ID goes in the `name` attribute.
- Group by entity or behavior with `@Nested` classes when the repo already does.
- Mock only what the class under test calls across a boundary (repositories, clients, clocks). Never mock the class under test or value objects. `@MockitoBean` (Boot 3.4+) or `@MockBean` (older) in slice tests.

## RED for the right reason

A test written before the code must fail on **behavior**, not on compilation, by the time the RED baseline (p11) is approved.

1. Scaffold first: create the class, record or method the tests need, with the real signature, a body of `throw new UnsupportedOperationException("TC-ORD-C-001 not implemented");`, and the endpoint mapped but returning `501`. The suite then compiles.
2. Each test then fails with an assertion error or that exception, which names the case. A compile error, a missing bean (`NoSuchBeanDefinitionException`) or a context that will not start is **structural**, not RED; fix the scaffold.
3. Never make a test pass by weakening its assertion, adding `@Disabled`, or catching the exception.

## Making it GREEN

The slice writes the least code that turns its tests GREEN, in the layer its tests target. Do not touch tests owned by other slices. If a locked test seems wrong, stop with `NEEDS_DECISION`; never edit it.

## Test data

- A builder or `Object Mother` per aggregate in `src/test/java/.../fixtures` (`anOrder().withStatus(PAID).build()`), only once the same setup appears three times. Records with a few fields can be built inline.
- Fixed, meaningful values (`customerId = 7`), not random ones. Money as `new BigDecimal("19.90")`, never from a `double`.
- Database tests: each test arranges its own rows; no reliance on test order. `@Sql` scripts or repository saves, cleaned by the test transaction rollback in `@DataJpaTest`.

## Time, randomness and async

- Code that reads the time takes a `java.time.Clock` (a bean in Spring); tests pass `Clock.fixed(Instant.parse("2026-01-31T10:00:00Z"), ZoneOffset.UTC)`. Never `LocalDate.now()` without a clock in code under test.
- Random ids or tokens come from an injectable supplier.
- Async work (`@Async`, `CompletableFuture`, listeners, schedulers): wait with Awaitility `await().atMost(Duration.ofSeconds(5)).untilAsserted(...)`. Never `Thread.sleep`.

## Bug regression tests (b1)

Name it after the bug: `@DisplayName("BUG-17 coupon is applied before tier discount")`. Put it in the test class that already owns the behavior, at the lowest layer that reproduces it. It must fail with the reported symptom (the wrong value, status or exception) before the fix.

## Characterization tests (refactoring safety net)

Pin what the code does **today**, including odd results, at the boundary that will stay stable during the refactor (public methods of the class or the HTTP endpoint). Assert on whole outputs (`usingRecursiveComparison()` for object graphs, JSON for responses). Name them `characterizes_<behavior>`; never "fix" a pinned oddity inside a refactor.

## Spikes

Experiments live in the throwaway worktree, in `src/test/java/spike/` or a scratch module, written as tests so they run with the normal build. Measure with JMH (see build-and-run.md) or with repeated runs and a warm-up, never with a single `System.nanoTime()` pair.
