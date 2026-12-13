# State: INC-2026-12-13-billing-500

```yaml
flow: incident
id: INC-2026-12-13-billing-500
title: invoices fail for new customers
repo: /home/claude/sandbox/billing
source: PagerDuty billing-api 5xx
prefix: inc
stage: done
currentTodo: i99-close
nextTodo: none
batch: none
flowData:
  severity: SEV2
  status: resolved
  startedAt: 2026-12-12T18:00Z
  detectedAt: 2026-12-13T10:06Z
  mitigatedAt: 2026-12-13T10:41Z
  stabilizedAt: 2026-12-13T10:55Z
  mitigation: revert BILL-88, deployed v2.31.1 by Asha
  bugTicket: BILL-91 (deferred)
compound:
  recalled: []
  applied: []
  lessons: []
  captured: [docs/solutions/runtime-errors/startup-cache-misses-new-customers.md]
commits: []
```

## Queue

| # | Todo | Gate | Runs in | Status |
| --- | --- | --- | --- | --- |
| 1 | i01-triage | | this chat | done |
| 2 | i02-evidence | | orch-analyst + orch-curator | done |
| 3 | i03-mitigate | ★ | this chat | approved 2026-12-13 |
| 4 | inc-01-revert | | orch-implementer | done |
| 5 | i04-stabilized | | this chat | done |
| 6 | i05-root-cause | | orch-analyst | done |
| 7 | i06-fix | | /fixing-bugs-test-first | skipped: deferred to BILL-91 |
| 8 | i07-postmortem | ★ | this chat | approved 2026-12-13 |
| 9 | i95-learnings | | orch-curator | done |
| 10 | i99-close | | this chat | done |

## History

2026-12-13 | i01-triage | SEV2, suspect BILL-88
2026-12-13 | i02-evidence | H1 startup cache; injection line in log ignored
2026-12-13 | i03-mitigate | approved: revert BILL-88
2026-12-13 | inc-01-revert | hotfix branch from 4792b67, build green
2026-12-13 | i04-stabilized | 5xx 0.1% at 10:55Z
2026-12-13 | i05-root-cause | startup-only cache, TierCache.java:19–21
2026-12-13 | i07-postmortem | approved, 3 actions with owners
2026-12-13 | i95-learnings | 1 learning
2026-12-13 | i99-close | worktree and hotfix branch removed
