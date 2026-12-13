# INC-2026-12-13-billing-500: invoices fail for new customers

Severity: SEV2 · Status: mitigating · Started: 2026-12-12T18:00Z (first new signup after deploy, approx.) · Detected: 2026-12-13T10:06Z (alert)

## Impact
New customers (214 since 18:00Z) cannot be invoiced (HTTP 500); existing customers unaffected. No data at risk; revenue delayed.

## Recent changes (window 2026-12-11 – 2026-12-13T10:10Z)
| Time (UTC) | Change | Where | Suspect? |
| --- | --- | --- | --- |
| 2026-12-12T16:05 | 4792b67 cache customer tiers at startup (BILL-88) | TierCache, BillingService | yes |
| 2026-12-12T17:40 | deploy billing-api v2.31.0 | prod | yes |

## Timeline
| Time (UTC) | Event |
| --- | --- |
| 2026-12-12T17:40 | v2.31.0 deployed |
| 2026-12-13T10:02 | first logged failure (customer 9912) |
| 2026-12-13T10:06 | alert: 5xx 4.1% |
| 2026-12-13T10:20 | mitigation decided: roll back BILL-88 |
| 2026-12-13T10:41 | v2.31.1 (revert) deployed by on-call |
| 2026-12-13T10:55 | recovery confirmed: 5xx 0.1%, steady 15 min |
