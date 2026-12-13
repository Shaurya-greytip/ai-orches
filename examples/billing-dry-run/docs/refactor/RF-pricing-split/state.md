# State: RF-pricing-split

```yaml
flow: refactor
id: RF-pricing-split
title: Split PricingService into tier discounts and coupon policies
repo: /home/claude/sandbox/billing
source: chat
prefix: prc

stage: done
currentTodo: r99-close
nextTodo: none

lastRun:
  todo: none
  agent: none
  agentId: none

batch: none

flowData:
  target: src/main/java/com/acme/billing/PricingService.java
  invariants: see 01-goal.md
  netTests: 14
  netGreen: 14
  caught: 8/8
  steps: 4/4
  behaviorChanges: 0
  baselineBenchmark: none

compound:
  recalled: [docs/solutions/logic-errors/coupon-applies-after-tier-discount.md]
  applied: [docs/solutions/logic-errors/coupon-applies-after-tier-discount.md]
  lessons: []
  captured: []

commits: []
```

## Queue

| # | Todo | Gate | Runs in | Status |
| --- | --- | --- | --- | --- |
| 1 | r01-goal | ★ | this chat | approved 2026-12-13 |
| 2 | r02-recon | | orch-analyst + orch-curator | done |
| 3 | r03-baseline | | orch-verifier | done |
| 4 | r04-safety-net | | orch-implementer | done |
| 5 | r05-net-gate | ★ | this chat | approved 2026-12-13 |
| 6 | r06-plan | ★ | this chat | approved 2026-12-13 |
| 7 | prc-01-move-tier-rules-to-tier | | orch-implementer | done |
| 8 | prc-02-extract-coupon-policy | | orch-implementer | done |
| 9 | prc-03-extract-line-total | | orch-implementer | done |
| 10 | prc-04-remove-standard-branch | | orch-implementer | done |
| 11 | r90-equivalence | | orch-analyst | done |
| 12 | r91-verify | ★ | orch-verifier | approved 2026-12-13 |
| 13 | r95-learnings | | orch-curator | done |
| 14 | r99-close | | this chat | done |

## Artifacts

| File | Written at | Status |
| --- | --- | --- |

## History

2026-12-13 | r01-goal | goal written, waiting for approval
2026-12-13 | r01-goal | approved
2026-12-13 | r02-recon | 8 uncovered behaviors; 1 learning recalled
2026-12-13 | r03-baseline | 6/6 green
2026-12-13 | r04-safety-net | 8 pinned, caught 8/8 | net 14/14
2026-12-13 | r05-net-gate | approved
2026-12-13 | r06-plan | approved, 3 steps
2026-12-13 | prc-01-move-tier-rules-to-tier | net 14/14
2026-12-13 | prc-02-extract-coupon-policy | net 14/14
2026-12-13 | prc-03-extract-line-total | net 14/14
2026-12-13 | r90-equivalence | equivalent; 1 LOW → prc-04
2026-12-13 | prc-04-remove-standard-branch | net 14/14
2026-12-13 | r90-equivalence | equivalent, no findings
2026-12-13 | r91-verify | 23 passed, gate pass
2026-12-13 | r95-learnings | no lessons
2026-12-13 | r99-close | tests kept
