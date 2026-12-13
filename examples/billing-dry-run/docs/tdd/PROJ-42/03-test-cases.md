# Test Cases: PROJ-42
Status: LOCKED v1 (approvedTcCount = 9)

## Test strategy

Unit: the fee calculation and its validation (pure function on Invoice + paidOn).
Not tested: PricingService (unchanged), records' accessors.

## Entities

- LateFee (C = calculation, V = validation)

## API / JSON contract

No API in this repo.

## LateFee

```text
TC-LF-C-001

Scenario:        Paid on the due date
Given:           an invoice of 100.00 due 2026-12-31, STANDARD
When:            paid on 2026-12-31
Then:            no fee
Expected Result: fee 0.00, amount due 100.00
Test Type:       Boundary
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-004
```

```text
TC-LF-C-002

Scenario:        Paid one day late
Given:           invoice 100.00 due 2026-12-31, STANDARD
When:            paid on 2027-01-01
Then:            one started period
Expected Result: fee 2.00, amount due 102.00
Test Type:       Positive
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-001, BR-006
```

```text
TC-LF-C-003

Scenario:        Paid exactly 30 days late
Given:           invoice 100.00 due 2026-12-31
When:            paid on 2027-01-30
Then:            still one period
Expected Result: fee 2.00
Test Type:       Boundary
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-001, A1
```

```text
TC-LF-C-004

Scenario:        Paid 31 days late
Given:           invoice 100.00 due 2026-12-31
When:            paid on 2027-01-31
Then:            second period started
Expected Result: fee 4.00
Test Type:       Boundary
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-001
```

```text
TC-LF-C-005

Scenario:        Fee capped at 10%
Given:           invoice 100.00 due 2026-12-31
When:            paid 400 days late
Then:            cap applies
Expected Result: fee 10.00
Test Type:       Business Rule
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-002
```

```text
TC-LF-C-006

Scenario:        GOLD is exempt
Given:           invoice 100.00, GOLD
When:            paid 90 days late
Then:            no fee
Expected Result: fee 0.00
Test Type:       Business Rule
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-003
```

```text
TC-LF-C-007

Scenario:        Rounds half up to cents
Given:           invoice 100.25
When:            paid one day late
Then:            2% = 2.005
Expected Result: fee 2.01
Test Type:       Business Rule
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: BR-005
```

```text
TC-LF-V-001

Scenario:        Payment date missing
Given:           any invoice
When:            paidOn is null
Then:            rejected
Expected Result: IllegalArgumentException 'paidOn is required'
Test Type:       Error
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: VAL-001, ERR-001
```

```text
TC-LF-V-002

Scenario:        Payment before issue date
Given:           invoice issued 2026-12-01
When:            paid on 2026-11-30
Then:            rejected
Expected Result: IllegalArgumentException
Test Type:       Error
Layer:           Unit
Risk:            MEDIUM
Requirement IDs: VAL-002
```

## Coverage

| Requirement | Test cases |
| --- | --- |
| BR-001 | TC-LF-C-002, TC-LF-C-003, TC-LF-C-004 |
| BR-002 | TC-LF-C-005 |
| BR-003 | TC-LF-C-006 |
| BR-004 | TC-LF-C-001 |
| BR-005 | TC-LF-C-007 |
| BR-006 | TC-LF-C-002 |
| VAL-001 | TC-LF-V-001 |
| VAL-002 | TC-LF-V-002 |

Uncovered: none

## Totals

Total: 9 (LateFee 9; Unit 9)
