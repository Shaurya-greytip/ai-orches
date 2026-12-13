# We believed GOLD needed special coupon handling; every tier should get tier discount first, then the coupon

ticket: BUG-17
todo: b2-root-cause
kind: defect
verified: yes — PricingServiceTest.bug17_goldWithPercentageCouponGetsTierDiscountOnce and bug17_silverWithPercentageCouponKeepsTierDiscount

## We believed
GOLD's percentage coupon had to start from the discounted price and re-apply the tier rate; other tiers start from the subtotal.

## What actually happens
`PricingService.price` applies the tier discount, then the coupon; the branch on tier in the PCT path double-counted GOLD and dropped SILVER's discount.

## What did not work
Nothing tried; the analyst traced it in one pass.

## What fixed it
`src/main/java/com/acme/billing/PricingService.java` PCT branch: apply to `discounted` for every tier.

## Where it could bite again
Any new coupon type or tier added to `PricingService.price`; any second pricing path.
