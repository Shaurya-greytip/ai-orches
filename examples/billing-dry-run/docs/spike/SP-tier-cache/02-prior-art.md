# Prior art: SP-tier-cache

related:     TierCache.java:6 — comment says tier lookups were slow, "one remote call per invoice"; BillingService.java:19 — already calls CustomerDirectory.get
attempts:    4792b67 BILL-88 added the cache; reverted in INC-2026-12-13
constraints: in this repo CustomerDirectory is in memory (a stand-in for the customer service)
per option:  directory — already on the path, no new code; cache with miss path — needs load + invalidation
questions:   is the production customer lookup remote, and what does it cost? (only the team can answer)
Learnings recalled: docs/solutions/runtime-errors/startup-cache-misses-new-customers.md
