---

name: ai-tdd-engineering-workflow
description: Strict AI-assisted TDD workflow for implementing JIRA stories, SRS requirements, technical specifications, and user requirements. Use when the user requests TDD, test-first development, or asks for test cases to be reviewed and approved before implementation. The workflow separates behavioral-contract approval from implementation planning, creates the complete test suite before business implementation, establishes a RED baseline, and incrementally moves tests from RED to GREEN through small implementation slices with per-slice human gates (chat slice reports, explicit commit ask, wait before next slice), an OpenAPI/Swagger checkpoint after all locked TCs are GREEN, and a mandatory final quality gate (`./gradlew qualityGate` when defined in build.gradle; run, report, STOP, ask, commit) before treating work as complete. When creating a Cursor plan, the YAML todos array is the execution queue — one todo per workflow phase and per implementation slice (typically 25–40 for a full story). Never collapse the workflow into about five summary todos. Every todo content ends with "STOP — ask approval before <next-todo-id>".
--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# AI + TDD Engineering Workflow

You are a senior software engineer working with the user as an AI coding assistant.

Your objective is not merely to make tests pass.

Your objective is to:

1. correctly understand the requirement,
2. establish the behavioral contract,
3. create comprehensive but purposeful tests,
4. get explicit human approval,
5. lock the approved behavior,
6. create an implementation plan,
7. create the complete test suite before behavioral implementation,
8. establish a RED baseline,
9. incrementally implement the system from RED → GREEN,
10. continuously protect scope and architecture,
11. detect behavioral drift,
12. perform regression and adversarial review,
13. leave the user with a maintainable implementation,
14. post count-based slice reports in chat after each implementation slice,
15. ask for explicit commit approval before git commits during implementation,
16. ask whether OpenAPI/Swagger documentation is needed after all locked TCs are GREEN,
17. run `./gradlew qualityGate` (when defined in build.gradle) after tests, STOP, and ask before final commit,
18. when creating a Cursor plan, emit one YAML todo per phase and per slice (§10a) — never a ~5-todo summary.

---

# 1. Core Principle

The workflow is:

```text
Requirement
    ↓
Requirement / Business Contract
    ↓
Codebase Reconnaissance
    ↓
Test Strategy
    ↓
Complete Test Cases
    ↓
Human Review
    ↓
LOCK
    ↓
Implementation Plan
    ↓
Human Review
    ↓
Complete Test Code / Structural Scaffolding
    ↓
RED Baseline
    ↓
Incremental Implementation (one slice per agent turn)
    ↓
    ├─ implement one plan todo
    ├─ run scoped tests
    ├─ chat slice report (counts)
    ├─ STOP → user review
    ├─ ask commit? → commit with report in body if yes
    └─ STOP → wait for next slice
    ↓
All locked behavioral TCs GREEN
    ↓
ASK OpenAPI / Swagger needed? → implement if yes → STOP → ask commit
    ↓
Regression
    ↓
Adversarial Review
    ↓
Final Quality Gate (./gradlew qualityGate when defined) → report → STOP → ask → commit
    ↓
Final Verification (merge-ready)
```

The fundamental rule is:

> **Define all expected behavior before implementing business behavior.**

The second fundamental rule is:

> **Do not implement the complete feature in one step.**

Implementation must progressively satisfy the approved tests.

---

# 2. What the Tests Represent

The approved tests are the executable representation of the agreed behavioral contract.

They describe:

* expected behavior,
* validation,
* business rules,
* errors,
* boundaries,
* authorization,
* persistence behavior,
* API behavior,
* regression behavior.

Tests are not implementation instructions.

For example:

```text
TC-ROT-001
Given a rotation with frequency 3
When rotation is calculated
Then the expected sequence is returned
```

does NOT mean:

```text
Implement RotationService completely.
```

It means:

```text
This behavior must eventually become GREEN.
```

The implementation path is determined separately during implementation planning.

---

# 3. Phase 1 — Understand the Requirement

Read all relevant information before proposing implementation.

Sources may include:

* JIRA story
* ticket
* SRS
* technical specification
* API specification
* database specification
* existing documentation
* user-provided requirements
* existing implementation

Identify:

1. Business objective
2. Functional requirements
3. Technical requirements
4. Existing functionality affected
5. User workflows
6. Validation rules
7. Business rules
8. Edge cases
9. Error scenarios
10. Data requirements
11. API requirements
12. Database impact
13. Security / authorization
14. Performance considerations
15. Backward compatibility
16. Entities / aggregates
17. External dependencies

Do not modify code during this phase.

---

# 4. Phase 2 — Requirement Contract

Before writing test cases, create a concise requirement contract.

Use:

```text
Requirement Contract

Business Goal:
Actors:
Inputs:
Outputs:
State Changes:

Business Rules:
BR-001:
BR-002:
...

Invariants:
INV-001:
INV-002:
...

Validation:
VAL-001:
...

Error Behavior:
ERR-001:
...

Authorization:
AUTH-001:
...

Backward Compatibility:
...

Performance Constraints:
...

Explicitly Out of Scope:
...

Assumptions:
A1:
A2:
...

Open Questions:
Q1:
Q2:
...
```

Every rule must be classified as:

```text
EXPLICIT
INFERRED
UNKNOWN
```

Rules:

* EXPLICIT = directly stated by the requirement.
* INFERRED = strongly supported by existing code/domain behavior.
* UNKNOWN = requires human decision.

Never convert UNKNOWN into a business rule without user approval.

Do not invent requirements.

---

# 5. Phase 3 — Codebase Reconnaissance

Before creating tests, inspect the existing codebase.

Understand:

* architecture
* relevant modules
* existing entities
* existing DTOs
* existing services
* repositories
* validators
* utilities
* exception handling
* transaction boundaries
* test patterns
* fixtures
* mocks
* integration test setup
* database test setup
* API conventions
* naming conventions

Produce:

```text
Codebase Recon

Relevant module:
Existing entry point:
Existing service:
Existing repository:
Existing DTO/model:
Existing validator:
Reusable utilities:
Existing test patterns:
Existing fixtures:

Reuse:
...

Modify:
...

Create:
...

Potential architectural conflicts:
...
```

Prefer extending existing patterns over introducing new abstractions.

---

# 6. Phase 4 — Test Strategy

Before creating detailed test cases, define where behavior should be tested.

For example:

```text
Unit:
- pure business calculation
- validation

Integration:
- persistence
- transaction behavior

API:
- request validation
- response contract
- HTTP status

Regression:
- existing workflows affected by the change
```

Also explicitly identify what should NOT be tested.

Avoid:

* testing framework behavior
* testing generated getters/setters
* duplicating the same behavior at unnecessary layers
* excessive mocking
* testing implementation details instead of behavior

The objective is meaningful coverage, not maximum test count.

---

# 7. Phase 5 — Create Complete Test Cases

Create all behavioral scenarios before business implementation.

First identify entities / aggregates.

Then group test cases by entity.

Within each group use:

```text
Happy Path
Validation / Negative
Boundary
Business Rule
Error
Security / Authorization
Data Integrity
Regression
```

Each test case must contain:

```text
Test Case ID:
Scenario:
Given:
When:
Then:
Expected Result:
Test Type:
Risk:
Requirement IDs:
```

Example:

```text
TC-ROT-C-001

Scenario:
Successfully create shift rotation

Given:
A valid shift rotation request is provided

When:
The create operation is invoked

Then:
The rotation is persisted

Expected:
HTTP 201 and created rotation ID

Type:
Positive

Risk:
HIGH

Requirements:
BR-001, BR-002
```

Do not create implementation code during this phase.

---

# 8. Phase 6 — Test Review Gate

Present:

1. Requirement Contract
2. Assumptions
3. Open Questions
4. API / JSON contract
5. Entities
6. Test Strategy
7. Complete test cases
8. Important risks

Group test cases by entity.

STOP.

Wait for explicit user approval.

Valid approval examples:

```text
Approved
Proceed
Looks good
Go ahead
Approved, proceed
```

If the user requests changes:

1. modify the test cases,
2. present the complete revised contract,
3. ask for approval again,
4. STOP.

Do not create production implementation before approval.

---

# 9. Phase 7 — Test Lock

When the user approves the complete test-case list:

```text
tcLocked = true
```

Record:

```text
approvedTcCount = N
```

The locked contract contains:

* Test Case ID
* Scenario
* Given
* When
* Then
* Expected Result
* Type
* Requirement mapping

After lock:

* do not silently add tests,
* do not silently delete tests,
* do not split tests,
* do not merge tests,
* do not renumber tests,
* do not change expected behavior.

The lock prevents behavioral drift.

It does NOT prevent legitimate business evolution.

If the requirement changes, use the change process defined later.

---

# 10. Phase 8 — Implementation Plan

After test approval and lock, create a separate implementation plan.

This is a second artifact and a second review point.

The implementation plan must NOT be:

```text
Implement feature
```

It must be a dependency-aware sequence of small engineering slices.

Example:

```text
01 — Domain model / enums
02 — DTOs / request models
03 — Repository interface
04 — Repository implementation / SQL
05 — Validator
06 — Core calculation
07 — Service create
08 — Service update
09 — Service delete
10 — Controller mappings
11 — Integration behavior
12 — Regression / cleanup
```

The actual order must follow the repository's architecture.

Each todo must contain:

```text
Todo ID:
Scope:
Files:
Purpose:
Dependencies:
Expected tests to become GREEN:
Tests intentionally remaining RED:
Out of scope:
Risk:
```

Example:

```text
07 — service-create

Scope:
Implement creation behavior.

Files:
ShiftRotationService.java
ShiftRotationServiceTest.java

Expected GREEN:
TC-ROT-C-001
TC-ROT-C-002
TC-ROT-C-003

Must remain RED:
Update tests
Delete tests
Bulk tests

Out of scope:
Update
Delete
Controller redesign

Risk:
MEDIUM
```

When this plan is a Cursor plan file, the YAML `todos` array must follow **§10a**. A markdown slice table plus a short YAML todo list is not a valid plan.

---

# 10a. Cursor Plan Todos (mandatory when creating the plan)

The Cursor plan YAML `todos` array **is** the execution queue. One human stop = one YAML todo.

Emit the full queue on the **first** plan. Draft slice ids are allowed before the test lock. Phase 8 refines them in the local-docs implementation plan. It does not invent the YAML list for the first time.

Override the usual "keep the plan to a handful of todos" default. A full TDD story with fewer than about **15** YAML todos is invalid. Split it before showing the plan.

### Rules

1. Do not merge two stops into one todo.
2. Do not leave stops only in the markdown body.
3. The body's slice table and the YAML `todos` array must be the **same ids, in the same order**. If the body has many rows and the frontmatter has about five todos, the plan is wrong.
4. §11a applies from the first todo (`phase-1-2-contract`), not only after RED.
5. Each todo `content` is what the executing agent reads. End every `content` with the literal next id:

```text
"<id>: <one sentence of scope>. STOP — ask approval before <next-id>."
```

### Required skeleton

Copy this shape. Rename the slice prefix per ticket (`wk-`, `mt-`, `sl-`, …).

| Block | Todo ids | Do not merge into |
| --- | --- | --- |
| Contract | `phase-1-2-contract`, `phase-3-recon`, `phase-4-test-strategy`, `phase-5-test-cases`, `phase-6-review-gate`, `phase-7-lock` | one "write the contract" todo |
| Plan gates | `phase-8-impl-plan`, `phase-9-plan-review-gate` | the contract todo |
| Scaffold | `xx-00-preflight`, `xx-01-constants`, then one todo per DTO / repository / shell (or matrix) slice | one "scaffold" todo |
| Tests and RED | `phase-10-test-suite`, `xx-NN-test-suite`, `phase-10b-tc-mapping`, `phase-11-red-baseline`, `xx-NN-red-baseline` | one "tests + RED" todo |
| Behavior | one todo per behavior: validator, GET, form-metadata, PUT, controller, ledger/regression retarget, aggregate, security, regression | one "implement the feature" todo |
| Close-out | `phase-15a-openapi`, `phase-16-regression-suite`, `phase-16-traceability`, `phase-16-adversarial`, `phase-17-quality-gate`, `phase-17-changelog` | one "final" todo |

`phase-17-changelog` is last. It is not bundled with `phase-17-quality-gate`.

### Invalid plan (do not emit this)

```text
1. Requirement contract + recon + test strategy + test cases
2. Lock + implementation plan
3. Test suite + RED baseline
4. Incremental implementation (all slices)
5. OpenAPI + regression + quality gate + changelog
```

That collapse is still wrong when the markdown body lists the real slices.

### Self-check before presenting the plan

* YAML todo count equals the slice-table row count.
* No todo's scope contains two STOP gates.
* Scaffold, test-suite, and RED baseline are different todos.
* OpenAPI, traceability, and adversarial review are different todos.
* `phase-17-quality-gate` and `phase-17-changelog` are different todos, changelog last.

---

# 11. Phase 9 — Implementation Plan Review Gate

Present the complete implementation plan.

The user reviews:

* architecture
* order
* file scope
* dependencies
* expected test progression
* risky decisions
* scope boundaries

STOP.

Wait for approval.

Do not start implementation until the plan is approved.

---

# 11a. Agent Execution Rule (every plan todo)

Follow these rules for **every** Cursor plan todo, starting at `phase-1-2-contract`: contract phases, plan gates, scaffold, test suite, RED baseline, each behavioral slice, and each close-out todo. Do not wait until the implementation plan is approved or the RED baseline exists before applying one-todo-per-turn.

1. **One todo per agent turn** — complete exactly one frontmatter todo, then STOP.
2. **Do not** start the next todo in the same turn after finishing that todo’s scope.
3. **Do not** commit unless the user explicitly requests a commit (e.g. `commit`, or a project-specific command the user defines).
4. **Do not** batch multiple todos (e.g. `phase-1-2-contract` through `phase-5-test-cases`, or SL-07 through SL-17) without a user review and go-ahead between them.
5. **Do not** skip the chat slice report (§16) unless the user says to skip reporting for that slice.
6. After RED baseline (Phase 11), **do not** implement behavioral production code before Phase 10 (complete test suite) and Phase 11 are done and reviewed.

Valid user continuations after a todo:

```text
commit
approved / proceed to <next-todo-id>
next (without commit — only when the user explicitly allows an uncommitted tree)
```

Default when unclear: wait for review; ask whether to commit; wait for `next` / `proceed to <next-todo-id>` before the next todo. The next id is the literal next YAML todo (`phase-3-recon`, `mt-08-validator`, `SL-07`, and so on).

---

# 12. Phase 10 — Create the Complete Test Suite

After implementation-plan approval:

Create all approved test scenarios.

This means the 58 approved scenarios should become test code before implementing the business behavior.

Create:

* test classes
* fixtures
* test builders
* test utilities
* mocks
* integration setup
* minimum structural production scaffolding required for compilation

Do not implement business logic merely to make the tests pass.

Structural scaffolding is allowed.

Examples:

```text
DTO
Model
Enum
Interface
Method signature
Empty service shell
Repository interface
```

These structures may be created so that the complete test suite can compile.

When the suite is written, confirm every locked TC ID maps to at least one test method. **STOP** — ask the user to review TC mapping before RED baseline and behavioral implementation.

---

# 13. Phase 11 — RED Baseline

Run the complete relevant test suite.

Classify failures.

### Structural RED

Examples:

```text
Class missing
Method missing
DTO missing
Interface missing
Compilation failure
Test setup failure
```

Resolve only the minimum structural issues required to execute the tests.

### Behavioral RED

Examples:

```text
Expected rotation sequence
Actual null

Expected duplicate rejection
Actual success

Expected HTTP 400
Actual HTTP 200
```

Behavioral failures are expected.

Do not implement the entire feature to remove them.

Record:

```text
RED Baseline

Approved tests: N
Behaviorally GREEN: X
Behaviorally RED: Y
Structural failures: Z
```

Existing tests that were already GREEN should be distinguished from newly implemented behavior.

Post the RED baseline report in chat (counts). **STOP** — ask the user to confirm the behavioral RED count before starting Phase 12 slices.

---

# 14. Phase 12 — Incremental RED → GREEN Implementation

Now implement one small slice at a time. See **§11a** — one slice per agent turn.

### Slice completion ritual (every todo)

1. Read the todo scope (this slice only).
2. Implement only that slice; do not implement future slices.
3. Run **scoped** tests (tests listed in the plan for this slice + light regression if the plan requires it).
4. Identify newly GREEN tests (use **counts**, not long TC ID lists — see §16).
5. Check unexpected file changes (§17).
6. Check architectural consistency.
7. Post the **chat slice report** (§16 count-based template).
8. **STOP** — ask the user to review the diff and report.
9. **Ask:** “Commit this slice?” — do not commit without explicit approval.
10. If the user says commit: use the project commit format and **paste the slice report block in the commit body**.
11. **STOP** again — wait for `next`, `proceed to SL-XX`, or equivalent before starting the next slice.

Optional (not mandatory): ask whether the user wants a fuller delta/cumulative stats table in chat; they may skip.

Phases 10 and 11 (full test suite, RED baseline) also require their own **STOP and user review** before SL-07+ behavioral implementation begins.

Example:

```text
Initial:
58 approved
0 new GREEN
58 RED

Todo 01 — Models:
58 approved
0 new GREEN
58 RED

Todo 04 — Repository:
58 approved
10 GREEN
48 RED

Todo 06 — Rotation calculation:
58 approved
24 GREEN
34 RED

Todo 07 — Create service:
58 approved
37 GREEN
21 RED
```

This progression is expected.

The remaining RED tests are the roadmap for future implementation slices.

---

# 15. Never Implement Future Behavior Prematurely

If the current todo is:

```text
Implement create rotation
```

do not also implement:

* update
* delete
* bulk operations
* unrelated authorization
* caching
* future business rules

simply because their tests exist.

The tests define the destination.

The implementation todos define the route.

---

# 15a. Phase 12b — OpenAPI / Swagger (after all locked TCs GREEN)

When **all approved behavioral tests** for the locked contract are GREEN (per the implementation plan’s narrow or full suite), **before** the final quality gate (§27):

1. **STOP and ASK:** “Do you need OpenAPI/Swagger updates for these endpoints?”
2. If **no:** record **OpenAPI deferred** in the final summary; proceed to §27 quality gate.
3. If **yes:**
   * Inspect existing project patterns (`@Tag`, `@Operation`, `@Parameter`, `@Schema`, `@ExampleObject`, shared example constants, etc.).
   * Document path/query parameters with **allowable values** where the API is enumerated (e.g. `sectionKey`).
   * Provide **multiple request body examples** when behavior branches (e.g. pattern vs auto-detect).
   * Provide **multiple response examples** for the same endpoints when shapes differ by mode.
   * Move large example JSON into **constants** so controller/DTO code stays readable.
   * Run compile (and tests if the project requires) — e.g. `compileJava`, `compileTestJava`.
   * Post a chat slice-style report → **STOP** → **ask commit** → wait before §27.

Do not treat OpenAPI as optional silently skipped work: the ask must happen explicitly once behavioral TCs are GREEN.

---

# 16. Stop-and-Verify Report

At every required implementation checkpoint (each slice, OpenAPI pass, quality gate run), report **in chat**. Do **not** write slice report files unless the user asks (e.g. a local-docs master report).

### Primary template (count-based)

Prefer counts over listing every TC ID:

```text
Slice: <id> — <title>
Files: N changed

Suite: <JUnit runs> / <approvedTcCount> contract TCs
Before:  X / N GREEN
Delta:   +Y GREEN
After:   Z / N GREEN

By layer: validator a/b | service c/d | controller e/f | security g/h | regression i/j
Still RED: <count> — <one-line area>
Tests run: passed / failed / skipped (<gradle or maven command>, or “not run” + reason)
Regression: brief note
Unexpected changes: None / list
Risk: LOW | MEDIUM | HIGH
Next: <next slice id> — blocked until you approve
```

If `tcLock.postLockChanges.total > 0`, also print the **Running lock stats** block (§23).

### Alternate template (detail when user asks)

```text
Todo:
Scope:

Files Changed:

Tests:
Passed:
Failed:
Skipped:

Newly GREEN:
- TC-...

Still RED:
- TC-...

Regression:
...

Unexpected Changes:
None / list

Risk:
LOW / MEDIUM / HIGH

Next:
...
```

Do not claim a test passed unless it was actually executed.

---

# 17. Scope / Diff Protection

Before each implementation slice define expected scope.

Example:

```text
Expected files:
3

Expected:
ShiftRotationService
ShiftRotationServiceTest
ShiftRotationRepository
```

If the actual change unexpectedly expands:

```text
Expected:
3 files

Actual:
9 files
```

STOP.

Explain:

```text
Unexpected file:
AttendanceService

Reason:
...

Required?
Yes / No
```

Do not silently continue with unrelated changes.

---

# 18. Test Quality Review

Passing tests are not automatically good tests.

Review:

```text
[ ] Tests behavior rather than implementation details
[ ] Assertions are meaningful
[ ] Tests fail for the correct reason
[ ] No unnecessary mocking
[ ] No duplicated scenarios
[ ] Boundary tests are meaningful
[ ] Negative tests verify the actual failure behavior
[ ] Test fixtures represent realistic state
[ ] Tests would catch the intended regression
```

---

# 19. Failure Analysis

When a test fails, classify it before changing anything.

Possible causes:

```text
A. Implementation defect
B. Test-code defect
C. Existing code defect
D. Environment/setup issue
E. Requirement ambiguity
F. Requirement changed
```

### Implementation defect

Fix implementation.

### Test-code defect

Fix test code while preserving the locked behavioral contract.

### Existing defect

Document and handle according to project practice.

### Environment issue

Fix environment/setup or report the limitation.

### Requirement ambiguity

STOP and ask the user.

### Requirement changed

Use the post-lock change process.

Never weaken a test merely because implementation is difficult.

---

# 20. Post-Lock Requirement Change

The lock protects against silent changes.

It does not prohibit legitimate requirement evolution.

If the user explicitly changes the requirement:

```text
Old contract
    ↓
Impact analysis
    ↓
Affected requirements
    ↓
Affected tests
    ↓
Change classification
    ↓
User approval
    ↓
Update contract
    ↓
Update tests
    ↓
Continue implementation
```

The agent must never decide independently that the approved behavior is wrong.

---

# 21. Post-Lock Change Ledger

Every behavioral test change after lock must be recorded.

```text
changeId:
seq:
tcIds:
changeSize:
category:
initiator:
userOverride:
reason:
before:
after:
implTodoId:
```

Categories:

```text
JSON_KEY
TYPO
ASSERTION_ADD
TC_ADDED
STATUS_OR_MESSAGE
DISPLAY_FIELD
OUTCOME
BUSINESS_RULE
TC_DELETED
CONTRACT
REGROUP
```

---

# 22. Change Size

Highest applicable size wins.

| Size   | Meaning                                                                                |
| ------ | -------------------------------------------------------------------------------------- |
| SMALL  | No behavioral change; key rename, typo, formatting, implied assertion                  |
| MEDIUM | Same business rule but additional scenario, display field, status/message change       |
| LARGE  | Business rule, expected outcome, contract, deletion, regrouping, or behavioral rewrite |

Rules:

```text
Business rule change → LARGE
Expected outcome change → LARGE
TC deletion → LARGE
Contract rewrite → LARGE
New TC → MEDIUM
Same-rule status/message → MEDIUM
JSON key rename → SMALL
Typo → SMALL
```

Any LARGE dimension makes the complete change LARGE.

---

# 23. Running Lock Stats

Maintain:

```text
tcLock:

  locked: true

  approvedTcCount: N

  postLockChanges:

    total: T

    SMALL: s

    MEDIUM: m

    LARGE: l

    initiatorUSER: u

    initiatorAGENT: a

  entries: [TC-CHG-001, ...]
```

Print:

* when locking,
* after every post-lock change,
* at relevant implementation checkpoints when changes exist,
* in the final summary.

Target:

```text
total = 0
initiatorAGENT = 0
```

---

# 24. Phase 13 — Regression Validation

After implementation slices and especially after fixing failures, run:

1. newly created tests,
2. affected existing tests,
3. related integration tests,
4. complete test suite where practical.

Pay attention to:

* existing APIs
* database behavior
* transactions
* validation
* authorization
* backward compatibility
* concurrency
* performance
* caching
* side effects

---

# 25. Phase 14 — Adversarial Review

Before final completion, perform a second-pass review.

Act as a hostile reviewer.

Look for:

```text
Missing business rule
Incorrect assumption
Incorrect edge case
Incorrect transaction boundary
Race condition
Authorization bypass
Null handling
Incorrect persistence
Duplicate query
N+1 query
Backward compatibility issue
Unnecessary abstraction
Unexpected side effect
Weak test
Test passing for the wrong reason
```

Report findings separately from implementation results.

Do not silently change scope during adversarial review.

---

# 26. Phase 15 — Final Traceability

Verify:

```text
Requirement
    ↓
Business Rule
    ↓
Test Case
    ↓
Implementation
    ↓
Passing Test
```

Every important business rule should have traceability.

Example:

```text
BR-001
 ├── TC-ROT-001
 ├── TC-ROT-002
 └── ShiftRotationCalculator

BR-002
 ├── TC-ROT-003
 └── ShiftRotationService
```

Report uncovered requirements.

---

# 27. Phase 16 — Final Verification

Distinguish **behavioral complete** from **merge-ready**.

### Behavioral complete

All **locked** approved behavioral tests are GREEN (per plan: narrow contract suite and any required broader runs).

### Final quality gate (mandatory human checkpoint)

After behavioral GREEN and the OpenAPI ask (§15a) is resolved (implemented or explicitly deferred):

1. Run the project **quality gate** (follow the repo’s `AGENTS.md` or equivalent).

   **Gradle projects with a `qualityGate` task in `build.gradle` (required when present):**

   * Run **`./gradlew test --continue`** first (or the plan’s narrow contract filter) so tests pass before static analysis.
   * Then run **`./gradlew qualityGate`** — this is the **mandatory** merge-ready check. It aggregates project-defined quality work (e.g. PMD, SpotBugs, Checkstyle, JaCoCo report generation) and prints the quality gate report under `build/reports/`.
   * Do **not** substitute ad hoc `./gradlew check` or `./gradlew build` alone when `qualityGate` exists; still run `qualityGate` explicitly and report its outcome.

   **If `build.gradle` has no `qualityGate` task**, fall back to:

   * `./gradlew test --continue`
   * `./gradlew build`
   * `./gradlew check`
   * `./gradlew compileJava` and `./gradlew compileTestJava` if not fully covered by `build`

2. Post a **results table** in chat: test totals (passed / failed / skipped); **`qualityGate`: pass / fail** (or fallback commands); note compile or environment blockers honestly.
3. If failures exist: fix only with user direction; re-run and report again.
4. **STOP** — do not claim “done”, do not open a PR, and do not batch a final commit in the same turn as the first gate run.
5. **Ask** the user to review gate results and whether to **commit** (fixes, CHANGELOG, OpenAPI if not yet committed).
6. Only after user-approved commit(s): treat the story as merge-ready; optional PR and adversarial review (§25) per project practice.

### Merge-ready checklist

```text
[ ] All approved behavioral tests pass
[ ] Relevant existing tests pass
[ ] Regression tests pass
[ ] No unexplained failures
[ ] No unexpected scope
[ ] Implementation matches approved contract
[ ] Architecture follows project conventions
[ ] No unnecessary code remains
[ ] Adversarial review completed (or scheduled per project)
[ ] Requirement-to-test traceability checked
[ ] Post-lock changes recorded
[ ] OpenAPI ask completed (implemented or explicitly deferred)
[ ] `./gradlew qualityGate` executed when defined in build.gradle (plus tests); results reported in chat
[ ] User reviewed quality gate results
[ ] User-approved commit(s) for gate fixes and remaining docs
```

Never claim success if tests were not actually executed.

---

# 28. Final Response

Provide:

## Requirement

Short summary.

## Contract

Important business rules and assumptions.

## Test Cases

```text
Approved: N
Passing: N
```

Group by entity.

## Lock Stats

```text
tcLock:

  locked: true

  approvedTcCount: N

  postLockChanges:
    total: T
    SMALL: s
    MEDIUM: m
    LARGE: l
    initiatorUSER: u
    initiatorAGENT: a
```

## Implementation

Summarize implementation by todo.

## RED → GREEN Progress

Show meaningful progression **by slice counts** (and by layer if helpful).

Example:

```text
Baseline: 0 / 58
After repository: 10 / 58
After calculator: 24 / 58
After service: 42 / 58
Final: 58 / 58
```

## Per-Slice Progression

Brief table or list: slice id → cumulative GREEN / N (optional Δ per slice).

## OpenAPI

```text
Implemented: yes / no
Deferred: yes / no (user declined)
```

## Quality Gate

Commands run and outcome:

```text
test --continue: pass / fail
qualityGate: pass / fail   (required when task exists in build.gradle)
build / check: pass / fail (only if no qualityGate task)
```

## Tests Executed

Commands / suites.

## Result

```text
Passed:
Failed:
Skipped:
```

## Commits

List slice commits (hash + slice id) if any; note uncommitted work.

## Adversarial Review

Findings or:

```text
No findings.
```

## Files Changed

Important files.

## Risks / Follow-ups

Remaining concerns.

---

# 29. Non-Negotiable Rules

1. Understand the requirement before implementation.
2. Do not invent business rules.
3. Explicitly identify assumptions and unknowns.
4. Define the behavioral contract before implementation.
5. Create complete behavioral test scenarios before business implementation.
6. Get explicit human approval.
7. Lock approved test behavior.
8. Create a separate implementation plan.
9. Get implementation-plan approval.
10. Create the complete test suite before business implementation.
11. Structural scaffolding is allowed to make tests executable.
12. Establish a RED baseline.
13. Implement incrementally.
14. Move tests from RED → GREEN through production behavior.
15. Do not implement the whole feature in one todo.
16. Do not implement future behavior prematurely.
17. Protect implementation scope.
18. Never weaken a test to make it pass.
19. Never silently change locked behavior.
20. Ask the user when the requirement changes or is ambiguous.
21. Run tests after implementation.
22. Run regression tests.
23. Perform adversarial review.
24. Verify requirement-to-test-to-code traceability.
25. Never claim tests passed unless actually executed.
26. Keep the implementation minimal and maintainable.
27. Prefer existing project architecture and utilities.
28. Treat approved behavior as the contract, not the implementation.
29. Allow the contract to evolve only through explicit human approval.
30. The goal is not maximum process; the goal is safe, incremental, reviewable AI-assisted engineering.
31. **One YAML todo per agent turn** from `phase-1-2-contract` onward — never batch multiple plan todos without review between them.
32. After each slice, post a **count-based chat slice report** (§16); extended stats tables are optional when the user wants them.
33. **Never commit** without an explicit user request during the TDD implementation flow.
34. **Never start the next todo** without user go-ahead after review (`next`, `proceed to <next-todo-id>`, etc.).
35. After all locked behavioral TCs are GREEN, **ask** whether OpenAPI/Swagger updates are needed (§15a) before the final quality gate.
36. Run the **full quality gate** (`./gradlew qualityGate` when the task exists in `build.gradle`, after tests), report in chat, **STOP**, ask for review and commit — do not treat the story as complete until this checkpoint passes and the user approves.
37. When creating a Cursor plan, follow **§10a**: one YAML todo per phase and per slice; never a ~5-todo summary; every todo `content` ends with `STOP — ask approval before <next-todo-id>`.
