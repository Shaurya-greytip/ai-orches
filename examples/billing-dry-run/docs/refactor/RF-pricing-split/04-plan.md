# Plan: RF-pricing-split

### prc-01-move-tier-rules-to-tier
Refactoring: Move Function
What:        tier discount rate and payment term move from PricingService.price to Tier
Files:       Tier.java, PricingService.java (expected count: 2)
Keeps GREEN because: same rates and days, read from the enum
Commit:      RF-pricing-split: prc-01 — tier rules on Tier

### prc-02-extract-coupon-policy
Refactoring: Extract Class
What:        coupon branch moves to CouponPolicy.apply(amount, code)
Files:       CouponPolicy.java, PricingService.java (expected count: 2)
Keeps GREEN because: same order (after tier), same messages and exceptions
Commit:      RF-pricing-split: prc-02 — CouponPolicy

### prc-03-extract-line-total
Refactoring: Extract Function
What:        line total with the bulk rule becomes lineTotal(LineItem)
Files:       PricingService.java (expected count: 1)
Keeps GREEN because: same arithmetic
Commit:      RF-pricing-split: prc-03 — lineTotal
