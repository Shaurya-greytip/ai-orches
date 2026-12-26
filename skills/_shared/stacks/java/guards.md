# Turning a mistake into a check, in Java

Use the strongest one the build already runs, strongest first:

| Guard | Fits a lesson like | Where |
| --- | --- | --- |
| A test at the lowest layer | "coupon must apply after the tier discount" | the test class that owns the behavior |
| An ArchUnit rule | "controllers never call repositories", "no entity in a controller signature", "`..domain..` does not depend on Spring" | an existing `*ArchTest` class (needs `com.tngtech.archunit:archunit-junit5` already on the test classpath) |
| A compiler or static check already configured | unused results, fallthrough, nullness, banned APIs | Error Prone, Checkstyle, PMD, SpotBugs config the build runs |
| One written line | a judgment call no tool can check | `AGENTS.md`, under Judgment calls |

Adding a new tool, dependency or plugin is a suggestion for the team, never done on the way.

## ArchUnit examples

```java
@AnalyzeClasses(packages = "com.acme.billing")
class LayerArchTest {

    @ArchTest
    static final ArchRule controllersDoNotUseRepositories =
            noClasses().that().haveSimpleNameEndingWith("Controller")
                    .should().dependOnClassesThat().haveSimpleNameEndingWith("Repository")
                    .because("controllers call services: move this query into the service");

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

The `because(...)` text is what a developer reads when the rule fails: say what to do instead.

## Proving the guard

It must pass on today's code and fail on the real past mistake. `break_check.py` of `/prove` puts the mistake back in a temporary copy. For an ArchUnit rule, reintroduce one offending dependency or call; for a test, reintroduce the bug. Run only the guard's own test class (`--tests '*LayerArchTest'`) to keep it fast, then the full suite once.
