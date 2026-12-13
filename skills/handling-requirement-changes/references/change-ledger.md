# 04-lock-ledger.md format

## Header

```text
Lock: LOCKED v1
Locked on: <date>
Approved by: <user>
approvedTcCount: N
```

## Locked test cases

The locked list is `03-test-cases.md` (status `LOCKED vN`); it is not copied here.

## Ledger entry

Every behavioral change after the lock gets one entry:

```yaml
changeId: TC-CHG-001
seq: 1
tcIds: [TC-ROT-C-003]
changeSize: SMALL | MEDIUM | LARGE
category: JSON_KEY | TYPO | ASSERTION_ADD | TC_ADDED | STATUS_OR_MESSAGE | DISPLAY_FIELD | OUTCOME | BUSINESS_RULE | TC_DELETED | CONTRACT | REGROUP
initiator: USER | AGENT
userOverride: true | false
reason: <why>
before: <old Given/When/Then or value>
after: <new Given/When/Then or value>
implTodoId: <todo in progress when the change happened>
```

## Change size (highest applicable wins)

| Size | Meaning |
| --- | --- |
| SMALL | No behavioral change: key rename, typo, formatting, implied assertion |
| MEDIUM | Same business rule, but an additional scenario, display field, or status/message change |
| LARGE | Business rule, expected outcome, contract, deletion, regrouping, or behavioral rewrite |

```text
Business rule change    → LARGE
Expected outcome change → LARGE
TC deletion             → LARGE
Contract rewrite        → LARGE
New TC                  → MEDIUM
Same-rule status/message → MEDIUM
JSON key rename         → SMALL
Typo                    → SMALL
```

Any LARGE dimension makes the whole change LARGE.

## Running lock stats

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
