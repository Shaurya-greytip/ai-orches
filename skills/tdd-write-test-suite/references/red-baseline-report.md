# RED baseline report (post in chat)

```text
RED Baseline: <TICKET>

Approved TCs (locked):    N
Test methods written:     M   (mapping: 06-tc-mapping.md)

Behaviorally GREEN:       X   (already satisfied by existing code; list them)
Behaviorally RED:         Y   (expected)
Structural failures:      Z   (must be 0 before slices start)

Pre-existing failures (not ours, from preflight): P

By layer: unit a/b | integration c/d | API e/f | regression g/h
Command: <exact command run>
Next: <first behavior slice id> — blocked until you confirm the RED count
```

Rules:

- Do not claim a number you did not get from an actual run in this turn.
- Behaviorally GREEN TCs at baseline are worth a second look: either existing code already does it (fine, note it), or the test passes for the wrong reason (fix the test, not the code).
