# BUG-17: GOLD customer with a percentage coupon is under-billed

## Report
Expected: GOLD, one item 100.00, coupon PCT10 → 100 × 0.90 (tier) × 0.90 (coupon) × 1.18 (tax) = 95.58.
Actual: 86.02. Trigger: any GOLD invoice with a PCTnn coupon. Reported by finance (chat).
docs/solutions: no matching note (store empty).

## Reproduction
`PricingServiceTest.bug17_goldWithPercentageCouponGetsTierDiscountOnce` fails: expected 95.58, was 86.02 (the reported reason).

## Root cause
1. GOLD tier discount applied: `PricingService.java:32` (discounted = subtotal × 0.90)
2. PCT coupon starts from `base`, which for GOLD is the already discounted amount: `PricingService.java:42–43`
3. GOLD multiplied by 0.90 a second time: `PricingService.java:44–45` → 100 × 0.9 × 0.9 × 0.9 × 1.18 = 86.02
Elsewhere: for non-GOLD tiers `base` is `subtotal` (`:42`), so SILVER loses its 5% tier discount with a PCT coupon.
Why tests missed it: no test combines a tier with a coupon.
Decision (user): fix now, both tiers: tier discount first, then the coupon, for every tier.

## Fix
`PricingService.java`: the PCT coupon applies to the tier-discounted amount for every tier; the second GOLD multiply is removed. Regression tests for GOLD and SILVER.

## Regression
Full suite 15 passed, 0 failed; qualityGate pass.
