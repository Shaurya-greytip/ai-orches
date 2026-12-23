# Java guards (turning a lesson into a check)

A capture prefers the strongest guard the build already runs. In this stack, strongest first:

| Guard | Fits a lesson like | Where |
| --- | --- | --- |
| A test at the lowest layer | "coupon must apply after the tier discount" | the test class that owns the behavior |
| An ArchUnit rule | "controllers never call repositories", "no entity in a controller signature", "`..domain..` does not depend on Spring" | an existing `*ArchTest` class (needs `com.tngtech.archunit:archunit-junit5` already on the test classpath) |
| A compiler or static check already configured | unused results, fallthrough, nullness, banned APIs | Error Prone, Checkstyle, PMD, SpotBugs config the build runs |
| A naming-rule row | "we call it `Invoice`, not `Bill`" | `.cursor/rules/naming-conventions.mdc` |
| A `CODING_STANDARDS.md` rule | a judgment call a tool cannot check | `CODING_STANDARDS.md` |
| A `docs/solutions/` note | a cause that needs explanation | `docs/solutions/<category>/` |

Adding a new tool, dependency or plugin is a proposal for the team, never part of a capture.

## ArchUnit examples

```java
@AnalyzeClasses(packages = "com.acme.billing")
class LayerArchTest {

    @ArchTest
    static final ArchRule controllersDoNotUseRepositories =
            noClasses().that().haveSimpleNameEndingWith("Controller")
                    .should().dependOnClassesThat().haveSimpleNameEndingWith("Repository")
                    .because("controllers call services; see docs/solutions/... ");

    @ArchTest
    static final ArchRule noFieldInjection =
            noFields().should().beAnnotatedWith(Autowired.class)
                    .because("constructor injection keeps beans testable");

    @ArchTest
    static final ArchRule pricingUsesClock =
            noClasses().that().resideInAPackage("..pricing..")
                    .should().callMethod(LocalDate.class, "now")
                    .because("BUG-17: pricing must use the injected Clock");
}
```

The `because(...)` text is what a developer reads when the rule fails: say what to do instead and link the learning.

## Proving the guard

As the curator's capture steps say: it must pass on the current code and fail on the defect's shape in a scratch worktree. For an ArchUnit rule, reintroduce one offending dependency or call; for a test, reintroduce the bug. Run only the guard's own test class (`--tests '*LayerArchTest'`) to keep it fast, then the full suite once.
