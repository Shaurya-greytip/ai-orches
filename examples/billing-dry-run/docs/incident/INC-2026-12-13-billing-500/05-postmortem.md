# Postmortem: INC-2026-12-13-billing-500 — invoices failed for new customers

SEV2 · 2026-12-12T18:00Z → mitigated 2026-12-13T10:41Z → resolved 10:55Z · authors: on-call, dev

## Summary
A performance change cached customer tiers once at startup. Customers created after the deploy were not in the cache, so billing them failed with HTTP 500 for about 16 hours. Rolling back the change restored billing.

## Impact
214 new customers could not be invoiced; no data lost; invoices delayed.

## Root cause and trigger
See 04-root-cause.md: a startup-only cache on the billing path, triggered by normal signups.

## Contributing factors
- The billing path already had the tier from the directory and did not use it.
- The 5xx alert threshold (1%) hid a failure that hit only new customers.

## Detection and response
Time to detect: ~16 h · time to mitigate: 35 min after the alert.

## What went well / poorly / lucky
- Well: the revert was clean and prepared from the deployed commit.
- Poorly: no test or canary covered a customer created after startup.
- Lucky: signups were slow overnight.

## Action items
| Action | Type | Owner | Due | Ticket |
| --- | --- | --- | --- | --- |
| Bill from the directory's tier; remove TierCache from the billing path, with a regression test | prevent | Dev | 2026-12-18 | BILL-91 |
| Alert on billing failures per customer, not only the overall 5xx rate | detect | Asha | 2026-12-20 | OPS-207 |
| Canary step that signs up and bills a new customer | detect | Asha | 2027-01-10 | OPS-208 |
