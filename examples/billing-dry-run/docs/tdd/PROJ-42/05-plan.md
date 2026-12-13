# Plan: PROJ-42

| # | Todo id | Kind | Scope (one line) | Expected GREEN | Cumulative GREEN |
| --- | --- | --- | --- | --- | --- |
| 1 | p01-contract | phase | Requirement contract | – | – |
| 2 | p02-recon | phase | Codebase scan | – | – |
| 3 | p03-test-strategy | phase | Test strategy | – | – |
| 4 | p04-test-cases | phase | Draft test cases | – | – |
| 5 | p05-tc-review-gate | phase | Test-case review gate | – | – |
| 6 | p06-tc-lock | phase | Lock test cases | – | – |
| 7 | p07-impl-plan | phase | Slice plan | – | – |
| 8 | p08-plan-review-gate | phase | Plan review gate | – | – |
| 9 | lf-00-preflight | scaffold | Build and suite before any change | 0 | – |
| 10 | lf-01-calculator-shell | scaffold | LateFeeCalculator + LateFee record, methods throw | 0 | – |
| 11 | p09-test-suite | tests | Tests for all 9 locked TCs | 0 | – |
| 12 | p10-tc-mapping | tests | 06-tc-mapping.md | 0 | – |
| 13 | p11-red-baseline | tests | RED baseline | 0 | – |
| 14 | lf-02-validation | behavior | Reject missing or early payment dates | 2 | 2 / 9 |
| 15 | lf-03-fee-periods | behavior | 2% per started 30-day period, cap, rounding | 5 | 7 / 9 |
| 16 | lf-04-gold-exemption | behavior | GOLD pays no fee | 2 | 9 / 9 |
| 17 | p12-openapi | close-out | OpenAPI question | – | – |
| 18 | p13-regression | close-out | Regression | – | – |
| 19 | p14-traceability | close-out | Traceability | – | – |
| 20 | p15-adversarial | close-out | Hostile review | – | – |
| 21 | p16-learnings | close-out | Learnings | – | – |
| 22 | p17-quality-gate | close-out | Quality gate | – | – |
| 23 | p18-changelog | close-out | Changelog and final summary | – | – |

## Slice detail

```text
Todo ID:       lf-01-calculator-shell
Scope:         Structure only.
Files:         LateFeeCalculator.java, LateFee.java
Purpose:       Names exist so tests compile.
Dependencies:  lf-00-preflight
Expected GREEN:
               none
Intentionally still RED:
               all TC-LF
Out of scope:  any calculation
Expected file count: 2
Known traps:   none
Risk:          LOW
```

```text
Todo ID:       lf-02-validation
Scope:         Validate paidOn.
Files:         LateFeeCalculator.java
Purpose:       Reject a missing payment date or one before the issue date.
Dependencies:  p11-red-baseline
Expected GREEN:
               TC-LF-V-001, TC-LF-V-002
Intentionally still RED:
               TC-LF-C-001..007
Out of scope:  fee math
Expected file count: 1
Known traps:   none
Risk:          LOW
```

```text
Todo ID:       lf-03-fee-periods
Scope:         Fee per started 30-day period, cap, rounding.
Files:         LateFeeCalculator.java
Purpose:       BR-001, BR-002, BR-004, BR-005, BR-006.
Dependencies:  lf-02-validation
Expected GREEN:
               TC-LF-C-001, TC-LF-C-002, TC-LF-C-003, TC-LF-C-004, TC-LF-C-005
Intentionally still RED:
               TC-LF-C-006, TC-LF-C-007
Out of scope:  tier exemption
Expected file count: 1
Known traps:   none
Risk:          MEDIUM
```

```text
Todo ID:       lf-04-gold-exemption
Scope:         GOLD exemption; rounding case.
Files:         LateFeeCalculator.java
Purpose:       BR-003, BR-005.
Dependencies:  lf-03-fee-periods
Expected GREEN:
               TC-LF-C-006, TC-LF-C-007
Intentionally still RED:
               none
Out of scope:  persisting fees
Expected file count: 1
Known traps:   none
Risk:          LOW
```

## Names section

| Kind | Name | Purpose | CONCEPTS.md term |
| --- | --- | --- | --- |
| Class | LateFeeCalculator | computes the fee | Late fee (proposed) |
| Record | LateFee(BigDecimal fee, BigDecimal amountDue) | result | Late fee |
| Method | LateFeeCalculator.lateFee(Invoice invoice, LocalDate paidOn) | entry point | |

## Coverage check

```text
Locked TCs: 9
Assigned to a behavior slice: 9
Unassigned: none
```

```yaml
todos:
  - id: p01-contract
    content: "p01-contract: Requirement contract. STOP — ask approval before p02-recon."
    status: pending
  - id: p02-recon
    content: "p02-recon: Codebase scan. STOP — ask approval before p03-test-strategy."
    status: pending
  - id: p03-test-strategy
    content: "p03-test-strategy: Test strategy. STOP — ask approval before p04-test-cases."
    status: pending
  - id: p04-test-cases
    content: "p04-test-cases: Draft test cases. STOP — ask approval before p05-tc-review-gate."
    status: pending
  - id: p05-tc-review-gate
    content: "p05-tc-review-gate: Test-case review gate. STOP — ask approval before p06-tc-lock."
    status: pending
  - id: p06-tc-lock
    content: "p06-tc-lock: Lock test cases. STOP — ask approval before p07-impl-plan."
    status: pending
  - id: p07-impl-plan
    content: "p07-impl-plan: Slice plan. STOP — ask approval before p08-plan-review-gate."
    status: pending
  - id: p08-plan-review-gate
    content: "p08-plan-review-gate: Plan review gate. STOP — ask approval before lf-00-preflight."
    status: pending
  - id: lf-00-preflight
    content: "lf-00-preflight: Build and suite before any change. STOP — ask approval before lf-01-calculator-shell."
    status: pending
  - id: lf-01-calculator-shell
    content: "lf-01-calculator-shell: LateFeeCalculator + LateFee record, methods throw. STOP — ask approval before p09-test-suite."
    status: pending
  - id: p09-test-suite
    content: "p09-test-suite: Tests for all 9 locked TCs. STOP — ask approval before p10-tc-mapping."
    status: pending
  - id: p10-tc-mapping
    content: "p10-tc-mapping: 06-tc-mapping.md. STOP — ask approval before p11-red-baseline."
    status: pending
  - id: p11-red-baseline
    content: "p11-red-baseline: RED baseline. STOP — ask approval before lf-02-validation."
    status: pending
  - id: lf-02-validation
    content: "lf-02-validation: Reject missing or early payment dates. STOP — ask approval before lf-03-fee-periods."
    status: pending
  - id: lf-03-fee-periods
    content: "lf-03-fee-periods: 2% per started 30-day period, cap, rounding. STOP — ask approval before lf-04-gold-exemption."
    status: pending
  - id: lf-04-gold-exemption
    content: "lf-04-gold-exemption: GOLD pays no fee. STOP — ask approval before p12-openapi."
    status: pending
  - id: p12-openapi
    content: "p12-openapi: OpenAPI question. STOP — ask approval before p13-regression."
    status: pending
  - id: p13-regression
    content: "p13-regression: Regression. STOP — ask approval before p14-traceability."
    status: pending
  - id: p14-traceability
    content: "p14-traceability: Traceability. STOP — ask approval before p15-adversarial."
    status: pending
  - id: p15-adversarial
    content: "p15-adversarial: Hostile review. STOP — ask approval before p16-learnings."
    status: pending
  - id: p16-learnings
    content: "p16-learnings: Learnings. STOP — ask approval before p17-quality-gate."
    status: pending
  - id: p17-quality-gate
    content: "p17-quality-gate: Quality gate. STOP — ask approval before p18-changelog."
    status: pending
  - id: p18-changelog
    content: "p18-changelog: Changelog and final summary. STOP — story complete after approval."
    status: pending
```
