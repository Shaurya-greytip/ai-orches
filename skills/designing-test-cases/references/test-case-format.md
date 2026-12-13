# Test case format

## ID pattern

`TC-<PREFIX>-<ENTITY>-<NNN>`, for example `TC-ROT-C-001` (rotation, create, case 1).
Pick entity codes once and keep them. IDs are never reused or renumbered after the lock.

## Fields (all required)

```text
Test Case ID:
Scenario:
Given:
When:
Then:
Expected Result:
Test Type:      Positive | Negative | Boundary | Business Rule | Error | Security | Data Integrity | Regression
Layer:          Unit | Integration | API
Risk:           HIGH | MEDIUM | LOW
Requirement IDs:
```

## Example

```text
TC-ROT-C-001

Scenario:        Successfully create a shift rotation
Given:           A valid shift rotation request
When:            The create operation is invoked
Then:            The rotation is persisted
Expected Result: HTTP 201 and the created rotation ID
Test Type:       Positive
Layer:           API
Risk:            HIGH
Requirement IDs: BR-001, BR-002
```

## Layout of 03-test-cases.md

```markdown
# Test Cases: <TICKET>
Status: DRAFT | APPROVED | LOCKED v1 (approvedTcCount = N)

## Test strategy
...

## Entities
...

## API / JSON contract
...

## <Entity A>
### Happy path
### Validation / negative
### Boundary
### Business rule
### Error
### Security / authorization
### Data integrity
### Regression

## <Entity B>
...

## Coverage
| Requirement | Test cases |
| BR-001 | TC-ROT-C-001, TC-ROT-C-004 |
Uncovered: <list or "none">

## Totals
Total: N  (by entity, by layer)
```
