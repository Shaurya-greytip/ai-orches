# Java refactoring

One named refactoring per step; it compiles and every test passes after each. No behavior change, no test edits except moving a test with the code it tests. Without an IDE, do the steps by hand in this order and let the compiler find every caller.

## Steps that are safe by hand

| Refactoring | How, in order |
| --- | --- |
| Extract method | copy the lines into a new `private` method, pass what they read, return what later lines use; replace the lines with the call |
| Extract class | new class with the moved fields and methods; old class holds it as a `private final` field (a constructor-injected bean in Spring) and delegates; then move callers one at a time |
| Introduce parameter object | a `record` for the parameters that travel together; new overload taking the record; move callers; delete the old signature |
| Move method | copy to the target class, make the old one delegate, move callers, delete the old one |
| Replace conditional with polymorphism | `sealed interface` + one `record`/class per branch + `switch` pattern or an interface method; keep the old method delegating until every caller moved |
| Rename | rename the declaration, fix every compile error; strings and reflection (JPA queries, `@Value`, JSON names, Spring bean names) are not found by the compiler: `grep` for the old name |
| Inline | only when the method has one implementation and is not a Spring proxy boundary |

Do not combine a move with a change of logic. Do not change a public API (controller paths, JSON names, published library classes) inside a refactor.

## Spring wiring traps

- Splitting a bean: the new class needs `@Service`/`@Component` (or a `@Bean` method) and constructor injection; check component-scan packages if it moves package.
- Two beans of one type after an extract → `NoUniqueBeanDefinitionException`; use a distinct type, not `@Primary`.
- Moving a method out of a bean can move it out of its `@Transactional`, `@Cacheable`, `@Async` or security proxy; a self-call never goes through the proxy. Check the annotations travel with the behavior.
- Circular dependency after an extract → the design is wrong; extract the shared part instead of adding `@Lazy`.
- Renaming an entity field changes the column unless `@Column(name = ...)` pins it; renaming a repository method changes the derived query.
- Records replacing classes change JSON (accessor names) and JPA (records cannot be entities).

## Is it still the same?

Check that the diff changes structure only:

- Same public signatures, HTTP paths, status codes, JSON field names, exception types and messages callers depend on.
- Same transaction boundaries, proxies (transaction, cache, async, security) on the same calls, same bean count per type.
- Same queries: no new lazy loading in a loop, no fetch type change, no changed derived-query name.
- Same evaluation order where it matters (side effects, short-circuit `&&`, exception order), same rounding and scale.
- Same `equals`/`hashCode`/`compareTo` semantics for types used in collections.
- Logging and metrics names unchanged unless the goal said otherwise.

## Boundaries after the refactor

If the goal was a new module or layer boundary, propose an ArchUnit rule (see guards.md) so the next change cannot undo it.
