# RF-pricing-split: tier discounts and coupons out of PricingService.price

## Why
Adding a tier or a coupon means editing one 50-line method with nested branches; BUG-17 came from exactly that shape.

## Target
src/main/java/com/acme/billing/PricingService.java

## End state
PricingService.price reads as: line totals → tier discount → coupon → floor at zero → tax → due date; the tier rate and term live on Tier, coupons in a CouponPolicy.

## Invariants (must not change)
- Public API: PricingService.price(...) signature and Invoice fields
- Errors: IllegalArgumentException for an empty item list and for an unknown coupon (message "unknown coupon <code>")
- Totals: every total and due date the current code produces, to the cent
- Performance: none

## Non-goals
- New tiers or coupons, BillingService, TierCache

## Done when
- price() has no tier or coupon branches; the net is GREEN; equivalence review finds nothing
