# Java API documentation (Spring Boot)

The OpenAPI document must describe what the code does, generated from the code where possible. Plain Java repos without HTTP skip this file.

## With springdoc-openapi (preferred)

The doctor reports it when the build has `springdoc-openapi-starter-webmvc-ui` (or `-webflux-ui`). The spec is generated at `/v3/api-docs`; the todo adds what generation cannot infer:

```java
@Operation(summary = "Create an order", description = "Places a pending order for an existing customer.")
@ApiResponse(responseCode = "201", description = "Order created")
@ApiResponse(responseCode = "404", description = "Customer not found",
        content = @Content(schema = @Schema(implementation = ProblemDetail.class)))
@PostMapping("/orders")
ResponseEntity<OrderResponse> createOrder(@Valid @RequestBody CreateOrderRequest request) { ... }
```

```java
public record CreateOrderRequest(
        @Schema(description = "Customer placing the order", example = "7") @NotNull Long customerId,
        @Schema(description = "At least one line") @NotEmpty List<@Valid OrderLineRequest> lines) {}
```

- Every status the contract (`01-contract.md`) lists gets an `@ApiResponse`, including the error ones, with the `ProblemDetail` (or the repo's error record) as the body.
- Examples come from the locked test cases, so the docs and the tests agree.
- Bean Validation annotations already appear in the schema; do not repeat them in prose.
- Hide internal endpoints with `@Hidden`, not by leaving them undocumented.

## Checking it

- A test that loads `/v3/api-docs` (MockMvc or `@SpringBootTest`) and asserts the new paths and status codes exist, when the repo already has such a test, extended for the ticket.
- If the repo commits the spec (`openapi.yaml`), regenerate it with the repo's task and include the diff; never hand-edit a generated file.

## Without springdoc

A committed `openapi.yaml` is edited by hand to match the contract: path, parameters, request and response schemas, every status. Say in the RESULT that nothing checks it against the code, and suggest springdoc as a follow-up, not inside this ticket.

## Error bodies

One shape for every error, as the `@RestControllerAdvice` produces it (`ProblemDetail`: `type`, `title`, `status`, `detail`, `instance`, plus fields the repo adds such as `errors` for validation). Document it once as a component and reference it.
