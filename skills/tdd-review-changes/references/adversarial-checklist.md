# Hostile reviewer checklist (Pass 2)

## Correctness

- [ ] Incorrect transaction boundary
- [ ] Race condition / concurrent update
- [ ] Null handling
- [ ] Incorrect persistence (wrong cascade, missing flush, wrong column)
- [ ] Unexpected side effect
- [ ] Backward compatibility issue (API shape, DB schema, existing callers)

## Security

- [ ] Authorization bypass (missing check, wrong role, IDOR)
- [ ] Input trusted without validation
- [ ] Sensitive data in logs or responses

## Performance

- [ ] Duplicate query
- [ ] N+1 query
- [ ] Unbounded result set / missing pagination

## Design

- [ ] Unnecessary abstraction
- [ ] Code that ignores existing utilities or patterns found in recon
- [ ] Names that break the approved Names section, CONCEPTS.md or CODING_STANDARDS.md
- [ ] Dead code, leftover scaffolding (`UnsupportedOperationException` shells still reachable)

## Tests

- [ ] Weak test (asserts too little)
- [ ] Test passing for the wrong reason
- [ ] Over-mocked test that would not catch the real regression
- [ ] Locked TC whose test no longer matches its Given/When/Then
