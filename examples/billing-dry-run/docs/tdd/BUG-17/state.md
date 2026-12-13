# TDD State: BUG-17

```yaml
ticket: BUG-17
flow: tdd
repo: /home/claude/sandbox/billing
type: bugfix
title: GOLD + percentage coupon discounted twice
source: chat
stage: done
currentTodo: b1-repro
nextTodo: none
compound:
  recalled: []
  applied: []
  lessons: []
  captured: []
qualityGate: pass
commits: []
```

## History
2026-12-13 | b1-repro | fails for the reported reason (86.02)
2026-12-13 | b2-root-cause | chain :32→:42→:45; SILVER also affected
2026-12-13 | b3-fix | 1 file + 2 tests
2026-12-13 | b4-close | 15 passed, gate pass
