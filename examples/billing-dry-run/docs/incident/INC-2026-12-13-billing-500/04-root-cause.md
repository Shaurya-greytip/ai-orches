# Root cause: INC-2026-12-13-billing-500

trigger:      customers created after the v2.31.0 deploy (onboarding service, 214 since 18:00Z)
chain:        1. TierCache.warm fills a static map once at startup — TierCache.java:12–16
              2. BillingService.bill takes the tier from the cache, not from the directory it just read — BillingService.java:19–20
              3. tierOf throws for any id added after warm-up — TierCache.java:19–21 → HTTP 500 — evidence/01-billing-api.log
root cause:   a startup-only cache with no fallback or refresh on the billing path (TierCache.java:19–21)
contributing: BillingService already has the customer (with tier) from CustomerDirectory.get and ignores it; no alert on per-customer billing failures before the 5xx rate crossed 1%
not caught:   BillingServiceTest warms the cache after creating its only customer; no test bills a customer created after warm-up; no canary with new signups
fix:          use known.tier() from the directory (drop TierCache from the billing path) · regression test: bill a customer created after warm-up
elsewhere:    none (TierCache has one caller)
